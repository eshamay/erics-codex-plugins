"""Optional Rex boundary. No runner imports, shell strings or project writes."""
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import sys
import time


class ViewerError(Exception):
    """Safe explanation for the calling UI."""


@dataclass(frozen=True)
class Anchor:
    session: str
    window: str
    block: str


def _require(ok, message="Work pane unavailable. Check the session and block IDs."):
    if not ok:
        raise ViewerError(message)


def _command(args, deadline):
    remaining = deadline - time.monotonic()
    _require(remaining > 0, "Viewer launch timed out. Check the layout.")
    try:
        return subprocess.run(args, check=True, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              timeout=remaining, text=True).stdout
    except (OSError, ValueError, subprocess.SubprocessError):
        raise ViewerError("Launch unconfirmed. Check Rex and the pane layout.") from None


def _rex(deadline, *args, raw=False):
    binary = shutil.which("rex")
    _require(binary, "Rex is unavailable.")
    out = _command([binary, "--autostart=false", *args,
                    *([] if raw else ["--json"])], deadline)
    return out if raw else json.loads(out)


def _anchor(session, block, window, deadline):
    _require(isinstance(block, str) and block and not block.startswith("-"),
             "Specify --session and --block with the full IDs.")
    lookup = session or block  # A full block ID locates its containing session.
    _require(isinstance(lookup, str) and not lookup.startswith("-"))
    details = _rex(deadline, "session", "inspect", lookup)
    actual = details["session_id"]
    _require(session is None or session == actual)
    if window is None:
        window = _rex(deadline, "block", "inspect", "-s", actual, block)["block"]["window_id"]
    _require(window and any(w["window_id"] == window for w in details["windows"]))
    return Anchor(actual, window, block)


def _members(anchor, deadline):
    panes = _rex(deadline, "block", "ls", "-s", anchor.session, "-w", anchor.window,
                 "-q", "--short=false", raw=True).splitlines()
    _require(anchor.block in panes)
    return panes


def _split(anchor, cwd, command, deadline, *, reading=False, focus=False):
    _members(anchor, deadline)  # Recheck after setup. Constrain the mutation too.
    out = _rex(deadline, "split", "-s", anchor.session, "-w", anchor.window,
               "-b", anchor.block, "--split=below" if reading else "--split=right",
               "--ratio", "50" if focus else "30", "--focus=" + str(focus).lower(),
               "--shell=none", "-c", str(cwd), "--json", "--", *command, raw=True)
    try:
        created = json.loads(out)["block_ids"][0]
        _require(created and created != anchor.block, "Check the split in Rex.")
        return created
    except (ValueError, KeyError, TypeError, IndexError):
        raise ViewerError("Split unconfirmed. Check the layout.") from None


def _endpoint(block, create=False):
    # Only the viewer creates a socket. Keep discovery outside the project.
    folder = Path("/tmp") / f"bdd-view-{os.getuid()}"
    if create:
        folder.mkdir(mode=0o700, exist_ok=True)
    meta = folder.lstat()
    if not stat.S_ISDIR(meta.st_mode) or meta.st_uid != os.getuid() or meta.st_mode & 0o077:
        raise ViewerError("Viewer directory unavailable.")
    return folder / sha256(block.encode()).hexdigest()[:32]


def _identity(feature, run):
    return sha256(os.fsencode(feature) + b"\0" + run.encode()).hexdigest()


class Listener:
    """Answer follow requests on the UI thread against the current selection."""
    def __init__(self, anchor):
        self.server = None
        block = os.environ.get("REX_BLOCK")
        if not anchor or not block or block == anchor.block:
            return
        try:
            self.path = _endpoint(block, create=True)
            server = socket.socket(socket.AF_UNIX)
            try:
                server.bind(str(self.path))
                server.listen()
                server.setblocking(False)
            except OSError:
                server.close()
                raise
            self.server = server
            self.anchor = anchor
        except (OSError, ViewerError):
            # Browsing still works without the optional local follow channel.
            pass

    def poll(self, feature, run):
        if not self.server:
            return None
        try:
            client, _ = self.server.accept()
            with client:
                client.settimeout(0.03)
                with client.makefile("rb") as stream:
                    session, window, work, launch, identity = json.loads(stream.readline(16384))
                match = (feature and run and session == self.anchor.session
                         and window == self.anchor.window and Path(launch).is_absolute()
                         and identity == _identity(feature, run))
                client.sendall(b"Y" if match else b"N")
                if match:
                    return Path(launch), Anchor(session, window, work)
        except (OSError, ValueError, TypeError):
            pass
        return None

    def close(self):
        if self.server:
            self.server.close()
            self.server = None
            try:
                self.path.unlink(missing_ok=True)
            except OSError:
                pass  # Disconnected endpoints cannot accept a follow request.


def _reuse(anchor, feature, run, launch, deadline):
    request = [anchor.session, anchor.window, anchor.block, str(launch), _identity(feature, run)]
    for block in _members(anchor, deadline):
        if block == anchor.block:
            continue
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(max(0.001, min(0.4, deadline - time.monotonic())))
            try:
                client.connect(str(_endpoint(block)))
            except (FileNotFoundError, ConnectionRefusedError):
                continue
            client.sendall((json.dumps(request) + "\n").encode())
            accepted = client.recv(1)
            if accepted == b"N":
                continue
            _require(accepted == b"Y" and block in _members(anchor, deadline))
            _rex(deadline, "focus", "-s", anchor.session, "-w", anchor.window, block, raw=True)
            return True
    return False


def _open(anchor, launch, target, run, deadline, *, follow=False, partial=None):
    python = os.environ.get("BDD_VIEW_PYTHON", sys.executable) if follow else sys.executable
    script = Path(__file__).absolute().with_name("bdd-view")
    _require(Path(python).is_absolute() and script.is_file()
             and script.with_name("viewer_ui.py").is_file(), "Viewer unavailable.")
    if follow:
        # Never import optional UI dependencies into the coordinator.
        probe = "import sys\nsys.path.insert(0, sys.argv[1])\nimport viewer_ui"
        _command([python, "-B", "-I", "-c", probe, str(script.parent)], deadline)
    cmd = [python, "-B", str(script), "--inside", anchor.window,
           "--launch", str(launch), "--session", anchor.session, "--block", anchor.block]
    if run is not None:
        cmd.extend(["--run", run])
    if follow:
        cmd.append("--follow")
    if partial:
        cmd.extend(["--partial", json.dumps(partial)])
    if target is not None:
        cmd.extend(["--", str(target)])
    return _split(anchor, launch, cmd, deadline, focus=follow)


def automatic(context, feature, run):
    """Invoked once after commit. A background coordinator needs a known origin."""
    deadline = time.monotonic() + 1.5
    _require(context["session"] and context["window"])
    launch = Path(context.get("launch", Path.cwd()))
    _require(launch.is_absolute())
    anchor = _anchor(context["session"], context["block"], context["window"], deadline)
    if not _reuse(anchor, feature, run, launch, deadline):
        _open(anchor, launch, feature, run, deadline, follow=True)


def manual(launch, target, run, session, block, partial=None):
    deadline = time.monotonic() + 2
    if session is None and block is None and sys.stdin.isatty():
        block = os.environ.get("REX_BLOCK")
    else:
        _require(session and block, "Specify --session and --block with the full IDs.")
    try:
        anchor = _anchor(session, block, None, deadline)
        return _open(anchor, launch, target, run, deadline, partial=partial)
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        raise ViewerError("Rex target unavailable. Check the layout.") from None


def reader(anchor, app, document):
    """Open only the literal file just checked and confirmed by the viewer."""
    _require(anchor, "Reader needs a work pane.")
    executable = shutil.which("rexidian")
    _require(executable, "Rexidian is unavailable.")
    app, document = Path(app), Path(document)
    _require(app.is_absolute() and document.is_relative_to(app) and ".." not in document.parts
             and document.suffix.lower() == ".md", "Invalid document.")
    return _split(anchor, app, [os.path.abspath(executable), str(document)],
                  time.monotonic() + 2, reading=True, focus=True)
