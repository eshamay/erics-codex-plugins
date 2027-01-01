"""Local run checkpoints. state.json is authoritative, other views are disposable."""
from contextlib import contextmanager
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
from uuid import uuid4


def _slug(name):
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("expected a kebab-case identifier")
    return name


def _parts(path):
    text = os.fspath(path)
    parts = text.split("/")
    if "\\" in text or any(p in ("", ".", "..") for p in parts):
        raise ValueError("expected a literal project-relative path")
    return parts


def _entry(parent, name, directory=False, write=False):
    """Check an immediate child without ever following its target."""
    matches = [p for p in os.listdir(parent) if p.casefold() == name.casefold()]
    if matches and matches != [name]:
        raise ValueError(f"case collision at {name}")
    try:
        info = os.lstat(name, dir_fd=parent)
    except FileNotFoundError:
        return None
    if not matches:
        raise ValueError(f"path alias at {name}")
    mode = info.st_mode
    if directory:
        if not stat.S_ISDIR(mode):
            raise ValueError(f"expected directory at {name}")
    elif not stat.S_ISREG(mode) or info.st_nlink != 1:
        raise ValueError(f"expected regular single-link file at {name}")
    access = os.R_OK | (os.X_OK if directory else 0) | (os.W_OK if write else 0)
    if not mode & 0o444 or (write and not mode & 0o222) or not os.access(name, access, dir_fd=parent):
        raise PermissionError(name)
    return info


@contextmanager
def _directory(parts, *, parent=None, create=False):
    fd = os.open(".", os.O_RDONLY | os.O_DIRECTORY) if parent is None else os.dup(parent)
    try:
        for index, name in enumerate(parts):
            info = _entry(fd, name, directory=True)
            if create and index == len(parts) - 1 and info is not None:
                raise FileExistsError(name)
            if info is None:
                if not create:
                    raise FileNotFoundError(name)
                if not os.fstat(fd).st_mode & 0o222 or not os.access(".", os.W_OK, dir_fd=fd):
                    raise PermissionError(name)
                os.mkdir(name, 0o700, dir_fd=fd)
                os.fsync(fd)
            child = os.open(name, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _file(parent, name):
    info = _entry(parent, name)
    if info is None:
        raise FileNotFoundError(name)
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, "rb") as handle:
        current = os.fstat(fd)
        if not os.path.samestat(info, current) or current.st_nlink != 1:
            raise ValueError(f"file changed while opening {name}")
        yield handle


def fingerprint(path):
    *folders, name = _parts(path)
    digest = sha256()
    with _directory(folders) as parent, _file(parent, name) as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_path(path):
    *folders, name = _parts(path)
    with _directory(folders) as parent, _file(parent, name):
        return Path(path)


@contextmanager
def _locked(feature):
    parts = _parts(feature)
    if len(parts) != 3 or parts[:2] != ["bdd", "features"]:
        raise ValueError("expected bdd/features/<slug>")
    _slug(parts[2])
    # Lock the stable feature directory, never a file replaced during commit.
    with _directory(parts) as folder:
        fcntl.flock(folder, fcntl.LOCK_EX)
        yield folder


def runs(feature):
    with _locked(feature) as folder:
        if _entry(folder, "runs", directory=True) is None:
            return []
        with _directory(["runs"], parent=folder) as root:
            ids = []
            for name in sorted(os.listdir(root)):
                with _directory([_slug(name)], parent=root) as run:
                    if _entry(run, "state.json") is None:
                        raise ValueError(f"incomplete checkpoint at {name}")
                    ids.append(name)
            return ids


def _json(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"


def _replace(folder, name, content):
    temp = ".tmp-" + uuid4().hex
    fd = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(fd)
        _entry(folder, name, write=True)
        os.replace(temp, name, src_dir_fd=folder, dst_dir_fd=folder)
    except BaseException:
        os.unlink(temp, dir_fd=folder)
        raise


@contextmanager
def transaction(feature, run_id, create=False):
    """Commit successful mutations under one lock. Never trust the projections."""
    _slug(run_id)
    with _locked(feature) as folder:
        location = ["runs", run_id]
        if create:
            if _entry(folder, "runs", directory=True):
                with _directory(["runs"], parent=folder) as root:
                    if _entry(root, run_id, directory=True):
                        raise FileExistsError(run_id)
            state, previous = {}, None
        else:
            with _directory(location, parent=folder) as run, _file(run, "state.json") as src:
                state = json.load(src)
            if not isinstance(state, dict):
                raise ValueError("invalid checkpoint")
            previous = _json(state)
        yield state
        current = _json(state)
        if current == previous:
            return
        views = {
            "queue.json": _json(state.get("queue", [])),
            "events.jsonl": "".join(map(_json, state.get("events", []))),
            "state.json": current,
        }
        with _directory(location, parent=folder, create=create) as run:
            if not os.fstat(run).st_mode & 0o222 or not os.access(".", os.W_OK, dir_fd=run):
                raise PermissionError(run_id)
            if not create:
                with _file(run, "state.json") as src:
                    if _json(json.load(src)) != previous:
                        raise ValueError("checkpoint changed during transaction")
            for name in views:
                _entry(run, name, write=True)
            # A crash may leave stale projections. Only the last rename commits.
            for name, content in views.items():
                _replace(run, name, content)
            os.fsync(run)
