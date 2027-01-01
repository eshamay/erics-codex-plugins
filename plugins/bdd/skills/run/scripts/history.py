"""Read-only local check of previously reviewed outgoing commits and paths."""
import argparse
import os
import re
import subprocess


def git(*args, discard=False):
    # Only local objects, without replacement history or inherited repository overrides.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_NO_REPLACE_OBJECTS="1", GIT_GRAFT_FILE=os.devnull,
               GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(["git", *args], env=env, check=True,
                          stdout=subprocess.DEVNULL if discard else subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout


def audit(base, head, approved, paths):
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("incomplete repository")
    size = {b"sha1": 40, b"sha256": 64}.get(git("rev-parse", "--show-object-format").strip())
    for oid in (base, head):
        if len(oid) != size or not re.fullmatch("[0-9a-f]+", oid):
            raise ValueError("expected full commit IDs")
        if git("cat-file", "-t", oid).strip() != b"commit":
            raise ValueError("expected commits")

    span = base + ".." + head
    commits = git("rev-list", span).decode("ascii").splitlines()
    if not commits or set(commits) != set(approved):
        raise ValueError("outgoing commits differ from those reviewed")

    allowed = {os.fsencode(name) for name in paths}
    for commit in commits:
        changes = git("diff-tree", "--root", "-m", "-r", "--no-commit-id", "--name-only",
                      "--no-renames", "--ignore-submodules=none", "-z", commit)
        for name in changes.split(b"\0"):
            if name and (name not in allowed or
                         re.match(br"(?:.*/)?bdd/features/[^/]+/runs/", name, re.I)):
                raise ValueError("outgoing path outside scope")

    # Tree diffs alone can succeed even when an intermediate blob is unreadable.
    objects = git("rev-list", "--objects", "--no-object-names", span).splitlines()
    for oid in objects:
        git("cat-file", "-p", oid.decode("ascii"), discard=True)
    return len(commits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("--approved", action="append", required=True)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    try:
        count = audit(args.base, args.head, args.approved, args.paths)
    except (OSError, subprocess.CalledProcessError):
        print("hold: history unavailable, check access before proceeding")
        return 1
    except ValueError as error:
        print("hold:", error)
        return 1
    print("checked", count, "outgoing commit(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
