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


CODES = {"missing", "wrong-type", "multiple-links", "inaccessible",
         "changed-identity", "checker-error", "indeterminate"}


class GuardError(ValueError):
    """First observation only. The caller supplies a public-safe relative input."""
    def __init__(self, code, role, scope, path):
        self.code = code
        self.guard = dict(code=code, role=role, scope=scope, input=path)
        super().__init__(code)


class _Predicate(ValueError):
    pass


@contextmanager
def _diagnose(source, role, scope):
    try:
        yield
    except GuardError:
        raise
    except Exception as exc:
        if source is None:
            raise
        if isinstance(exc, _Predicate):
            code = str(exc)
        elif isinstance(exc, FileNotFoundError):
            code = "missing"
        elif isinstance(exc, NotADirectoryError):
            code = "wrong-type"
        elif isinstance(exc, PermissionError):
            code = "inaccessible"
        elif isinstance(exc, (AssertionError, OSError)):
            code = "indeterminate"
        else:
            code = "checker-error"
        raise GuardError(code, role, scope, source) from None


def _entry(parent, name, directory=False, write=False, *, source=None, scope=None):
    """Check an immediate child without ever following its target."""
    with _diagnose(source, "parent", str(Path(scope).parent) if scope else "."):
        matches = [p for p in os.listdir(parent) if p.casefold() == name.casefold()]
    if matches and matches != [name]:
        raise _Predicate("indeterminate")
    try:
        info = os.lstat(name, dir_fd=parent)
    except FileNotFoundError:
        return None
    if not matches:
        raise _Predicate("indeterminate")
    mode = info.st_mode
    if not (stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)):
        raise _Predicate("wrong-type")
    if not directory and info.st_nlink != 1:
        raise _Predicate("multiple-links" if info.st_nlink > 1 else "indeterminate")
    access = os.R_OK | (os.X_OK if directory else 0) | (os.W_OK if write else 0)
    if not mode & 0o444 or (write and not mode & 0o222) or not os.access(
            name, access, dir_fd=parent, follow_symlinks=False):
        raise PermissionError(name)
    return info


@contextmanager
def _directory(parts, *, parent=None, create=False, source=None):
    with _diagnose(source, "parent", "."):
        fd = os.open(".", os.O_RDONLY | os.O_DIRECTORY) if parent is None else os.dup(parent)
    try:
        for index, name in enumerate(parts):
            scope = "/".join(parts[:index + 1])
            with _diagnose(source, "parent", scope):
                info = _entry(fd, name, directory=True, source=source, scope=scope)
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
                try:
                    if info is not None and not os.path.samestat(info, os.fstat(child)):
                        raise _Predicate("changed-identity")
                except BaseException:
                    os.close(child)
                    raise
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _file(parent, name, *, source=None):
    info = _entry(parent, name, source=source, scope=source)
    if info is None:
        raise FileNotFoundError(name)
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    try:
        current = os.fstat(fd)
        if not os.path.samestat(info, current):
            raise _Predicate("changed-identity")
        if current.st_nlink != 1:
            raise _Predicate("multiple-links" if current.st_nlink > 1 else "indeterminate")
        handle = os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise
    with handle:
        yield handle


@contextmanager
def _input(path):
    *folders, name = _parts(path)
    source = os.fspath(path)
    with _directory(folders, source=source) as parent, _diagnose(source, "leaf", source):
        with _file(parent, name, source=source) as handle:
            yield handle


def read_input(path):
    with _input(path) as handle:
        return handle.read()


def fingerprint(path):
    digest = sha256()
    with _input(path) as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_path(path):
    with _input(path):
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


def _checkpoints(folder, exclude):
    """Read authoritative siblings using the caller's feature lock."""
    name = None
    try:
        if _entry(folder, "runs", directory=True) is None:
            return
        with _directory(["runs"], parent=folder) as root:
            for entry in sorted(os.listdir(root)):
                if entry == exclude:
                    continue
                name = None
                name = _slug(entry)
                with _directory([name], parent=root) as run, _file(run, "state.json") as src:
                    state = json.load(src)
                yield name, state, None
    except PermissionError:
        yield name, None, "inaccessible"
    except (OSError, ValueError, RecursionError):
        yield name, None, "unsafe or incomplete checkpoint"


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
def transaction(feature, run_id, create=False, *, admit=None):
    """Commit successful mutations under one lock. Never trust the projections."""
    _slug(run_id)
    with _locked(feature) as folder:
        if admit:
            admit(_checkpoints(folder, None if create else run_id))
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
