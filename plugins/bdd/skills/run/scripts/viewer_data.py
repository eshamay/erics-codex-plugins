"""Read-only feature discovery and display projection of one committed checkpoint."""
from contextlib import contextmanager
from dataclasses import dataclass, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat

from run import HEX, ID, OUTCOMES, PUBLICATION, REPORTS, finished, local_path, uncertain_inputs
import store


class ViewerError(Exception):
    def __init__(self, message, denied=False):
        self.denied = denied
        super().__init__(message)


@dataclass(frozen=True)
class Selection:
    root: Path
    feature: Path | None
    features: tuple[Path, ...]
    notice: str = ""


@dataclass(frozen=True)
class Run:
    id: str
    status: str


@dataclass(frozen=True)
class Document:
    path: Path
    run_id: str | None
    digest: str | None = None
    recorded: bool = False


@dataclass(frozen=True)
class Row:
    key: str
    label: str
    state: str = ""
    children: tuple["Row", ...] = ()
    document: Document | None = None


@dataclass(frozen=True)
class Snapshot:
    status: str
    phase: str
    attention: str
    rows: tuple[Row, ...]
    focus: str
    revision: int = 0
    notice: str = ""


def literal(name):
    return "".join(ch if ch.isprintable() else "?" for ch in str(name))


def label(root, feature):
    app = feature.parents[2]
    if app == root or not app.is_relative_to(root):
        return literal(feature.name)
    return literal(f"{app.relative_to(root)} / {feature.name}")


def _feature(path):
    return path.is_absolute() and ".." not in path.parts and path.parts[-3:-1] == ("bdd", "features")


def _scope(path):
    return sha256(os.fsencode(str(path).casefold())).hexdigest()


class Reader:
    """Keep filesystem denials for the session and input holds until corrected."""
    def __init__(self):
        self.excluded = set()
        self._holds = {}

    def _guard(self, path, checkpoint=False):
        if not path.is_absolute() or ".." in path.parts:
            raise ViewerError("Invalid location")
        if self.excluded or self._holds:
            keys = {_scope(p) for p in (path, *path.parents)}
            if self.excluded & keys:
                raise ViewerError("Access denied", denied=True)
            if not checkpoint and any(keys & scopes for scopes in tuple(self._holds.values())):
                raise ViewerError("Restricted location", denied=True)

    @contextmanager
    def _folder(self, path, checkpoint=False):
        self._guard(path, checkpoint)
        try:
            fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
            try:
                with store._directory(path.parts[1:], parent=fd, source=str(path)) as parent:
                    yield parent
            finally:
                os.close(fd)
        except store.GuardError as exc:
            if exc.code == "inaccessible":
                self.excluded.add(_scope(Path("/") / exc.guard["scope"]))
                raise ViewerError("Access denied", denied=True) from None
            raise ViewerError("Location unavailable") from None
        except PermissionError:
            self.excluded.add(_scope(path))
            raise ViewerError("Access denied", denied=True) from None
        except (ValueError, OSError):
            raise ViewerError("Location unavailable") from None

    def _read(self, path, checkpoint=False):
        self._guard(path, checkpoint)
        with self._folder(path.parent, checkpoint) as parent:
            with store._diagnose(str(path), "leaf", str(path)):
                with store._file(parent, path.name, source=str(path)) as handle:
                    return handle.read()

    def _walk(self, root, documents=False):
        found = []
        partial = False
        pending = [root]
        while pending:
            path = pending.pop()
            try:
                with self._folder(path) as parent:
                    if not documents and _feature(path):
                        found.append(path)
                    for name in os.listdir(parent):
                        child = path / name
                        if _feature(path) and name == "runs":
                            continue
                        try:
                            self._guard(child)
                            info = os.lstat(name, dir_fd=parent)
                            if stat.S_ISDIR(info.st_mode):
                                pending.append(child)
                            elif (documents and name.endswith(".md") and stat.S_ISREG(info.st_mode)
                                  and info.st_nlink == 1):
                                found.append(child)
                        except PermissionError:
                            self.excluded.add(_scope(child))
                            partial = True
                        except (ViewerError, OSError):
                            partial = True
            except ViewerError:
                if path == root:
                    raise
                partial = True
        return tuple(sorted(found)), partial

    def resolve(self, root, target=None):
        if not root.is_absolute() or ".." in root.parts:
            raise ViewerError("Invalid search root")
        if target is None:
            features, partial = self._walk(root)
            notice = "Partial list • inaccessible locations" if partial else ""
            return Selection(root, None, features, notice or ("" if features else "No features found"))
        target = os.fspath(target)
        bare = "/" not in target and target not in (".", "..")
        if bare:
            result = self.resolve(root)
            matches = tuple(f for f in result.features if f.name == target)
            if matches:
                selected = matches[0] if len(matches) == 1 and not result.notice else None
                return Selection(root, selected, matches, result.notice)
        path = Path(os.path.normpath(root / target))
        feature = path.parent if path.name == "spec.md" else path
        if _feature(feature) and not bare:
            if path != feature:
                self.runs(feature)  # Consult the selected feature's input holds first.
                self._guard(path)
            with self._folder(feature) as parent:
                if path != feature and store._entry(parent, path.name) is None:
                    raise ViewerError("Agreement unavailable")
            scope = root if feature.is_relative_to(root) else feature.parents[2]
            return Selection(scope, feature, (feature,))
        try:
            return self.resolve(path)
        except ViewerError as exc:
            if exc.denied or not bare:
                raise
            raise ViewerError("Unknown feature or directory") from None

    def _state(self, feature, run_id):
        if not _feature(feature):
            raise ViewerError("Invalid feature")
        try:
            store._slug(run_id)
            state = json.loads(self._read(feature / "runs" / run_id / "state.json", checkpoint=True))
            app = feature.parents[2]
            if (state["spec"] != str((feature / "spec.md").relative_to(app))
                    or state["phase"] not in OUTCOMES or type(state["wave"]) is not int
                    or not isinstance(state["queue"], list) or not state["queue"]
                    or not isinstance(state["events"], list)
                    or any(not isinstance(t.get("id"), str) or not re.fullmatch(ID, t["id"])
                           for t in state["queue"])
                    or len({t["id"] for t in state["queue"]}) != len(state["queue"])):
                raise ValueError
            scopes = [guard["scope"] for guard in state.get("guards", [])]
            for task in state["queue"]:
                if task["status"] in ("denied", "unknown", "blocked"):
                    scopes.extend(task.get("paths") or ["."])
                    if task.get("paths"):
                        scopes.extend(uncertain_inputs(state, task))
            if scopes:
                self._holds[feature, run_id] = {
                    _scope(app if p == "." else app / local_path(p)) for p in scopes
                }
            else:
                self._holds.pop((feature, run_id), None)
            return state
        except (KeyError, TypeError, ValueError, AttributeError, RecursionError):
            raise ViewerError("Checkpoint unavailable") from None

    def _checkpoints(self, feature):
        """Refresh feature-wide holds before any document access, even for exact runs."""
        if not _feature(feature):
            raise ViewerError("Invalid feature")
        with self._folder(feature, checkpoint=True) as parent:
            if "runs" not in os.listdir(parent):
                return
        with self._folder(feature / "runs", checkpoint=True) as parent:
            names = sorted(os.listdir(parent))
        for name in names:
            try:
                store._slug(name)
            except ValueError:
                raise ViewerError("Invalid checkpoint location") from None
            try:
                state = self._state(feature, name)
            except ViewerError as exc:
                # A broken sibling leaves its restrictions unknown. Keep exact-run
                # status available but withhold documents until it can be checked.
                self._holds.setdefault((feature, name), set()).add(_scope(feature))
                yield name, None, exc
            else:
                yield name, state, None

    def runs(self, feature):
        runs = []
        for name, state, error in self._checkpoints(feature):
            status = _status(state) if error is None else ("Denied" if error.denied else "Unavailable")
            runs.append(Run(name, status))
        return tuple(runs)

    def _selected_state(self, feature, run_id):
        selected = None
        for name, state, error in self._checkpoints(feature):
            if name == run_id:
                if error:
                    raise error
                selected = state
        if selected is None:
            raise ViewerError("Checkpoint unavailable")
        return selected

    def snapshot(self, feature, run_id=None):
        if not _feature(feature):
            raise ViewerError("Invalid feature")
        if run_id is None:
            view = Snapshot("Expected", "Review", "", tuple(
                Row(p, p.title(), "expected") for p in ROADMAP), "review")
            if self.runs(feature):
                return replace(view, notice="Run available · r to choose")
            self._read(feature / "spec.md")
            reports = set()
        else:
            state = self._selected_state(feature, run_id)
            try:
                view, reports = _project(feature, run_id, state)
            except (KeyError, TypeError, ValueError, AttributeError, RecursionError):
                raise ViewerError("Checkpoint unavailable") from None
        try:
            paths, partial = self._walk(feature, documents=True)
        except ViewerError:
            paths, partial = (), True
        docs = tuple(Row("doc:" + str(path), literal(path.relative_to(feature)),
                         document=Document(path, run_id)) for path in paths if path not in reports)
        documents = Row("documents", "Feature documents", children=docs)
        return replace(view, rows=(*view.rows, documents),
                       notice="Some documents unavailable" if partial else "")

    def check(self, feature, run_id, document):
        path = document.path
        if (document.run_id != run_id or not _feature(feature) or not path.is_relative_to(feature)
                or path.suffix != ".md" or path.relative_to(feature).parts[0] == "runs"):
            raise ViewerError("Invalid document")
        if run_id is not None:
            self._selected_state(feature, run_id)
        elif self.runs(feature):
            raise ViewerError("Run available · r to choose")
        current = sha256(self._read(path)).hexdigest()
        warning = ""
        if document.recorded:
            if not document.digest:
                warning = "Unverified report"
            elif current != document.digest:
                warning = "Changed report"
        return path, warning


ROADMAP = ("review", "implement", "verify", "deliver")
RESTRICTED = ("blocked", "denied", "unknown", "interrupted")


def _status(state):
    try:
        if finished(state):
            return "Locally ready" if state["target"] is None else "Delivered"
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, StopIteration):
        return "Unavailable"
    if state.get("guards") or any(t["status"] in RESTRICTED or "dispatch_hold" in t
                                  for t in state["queue"]):
        return "Restricted"
    if state.get("pause"):
        return "Paused"
    if any(t["status"] == "running" for t in state["queue"]):
        return "Running"
    return "Waiting"


def _history(state):
    """Collect attempts by occurrence. A new schedule replaces the entire queue."""
    waves = []
    tasks = {}
    for event in state["events"]:
        kind = event["event"]
        if kind == "scheduled":
            if type(event["wave"]) is not int or event["phase"] not in OUTCOMES:
                raise ValueError
            tasks = {}
            waves.append((event["phase"], event["wave"], event.get("after"), tasks))
            continue
        if not waves:
            continue
        if kind == "partitioned":
            tasks.update((task, [{"status": "queued"}]) for task in event["tasks"])
            continue
        task = event.get("task")
        if not task:
            continue
        if event.get("phase", waves[-1][0]) != waves[-1][0]:
            continue
        attempts = tasks.setdefault(task, [{"status": "unknown"}])
        current = attempts[-1]
        if kind == "completed":
            current.update(event, status="done")
        elif kind == "claimed":
            current.update(status="running")
        elif kind in RESTRICTED:
            current.update(status=kind)
        elif kind == "guard-failed":
            current.update(status=event.get("status"))
        elif kind == "superseded":
            current["old"] = True
            tasks[event["replacement"]] = [{"status": "queued"}]
        elif kind == "resolved" and current["status"] in RESTRICTED:
            current["old"] = True
            attempts.append({"status": "queued"})

    if not waves:
        waves.append((state["phase"], state["wave"], None, tasks))
    if waves[-1][:2] != (state["phase"], state["wave"]):
        raise ValueError
    for task in state["queue"]:
        current = tasks.setdefault(task["id"], [{}])[-1]
        interrupted = current.get("status") == "interrupted" and task["status"] == "unknown"
        current.update(task)
        if interrupted:
            current["status"] = "interrupted"
    return waves


def _task_state(phase, task):
    status = task["status"]
    if "dispatch_hold" in task:
        return "blocked"
    if status == "done":
        result = task.get("outcome")
        if result == "gap":
            return "evidence gap"
        if result == "defect":
            return "defect"
        if result in OUTCOMES[phase]:
            return "done " + result
    return status if status in (*RESTRICTED, "queued", "running") else "unknown"


def _summary(states):
    running = states.count("running")
    issues = sum(item in (*RESTRICTED, "evidence gap", "defect") for item in states)
    if running or issues:
        count = f"{issues} issue" + ("s" if issues != 1 else "")
        if running:
            return f"{running} running" + (f" {count}" if issues else "")
        return states[0] if len(states) == 1 else count
    if "queued" in states:
        return "queued"
    return states[0] if states else "unknown"


def _occurrence(feature, run_id, phase, wave, after, tasks, reports):
    key = f"{phase}:{wave}"
    rows, states = [], []
    for name, attempts in tasks.items():
        if not re.fullmatch(ID, name):
            raise ValueError
        for index, task in enumerate(attempts):
            item = f"{key}:{name}:{index}"
            status = _task_state(phase, task)
            if task.get("old"):
                status = "superseded " + status
            else:
                states.append(status)
            children = ()
            if task["status"] == "done" and "report" in task and phase in REPORTS:
                path = feature.parents[2] / local_path(task["report"])
                if path.parent == feature / REPORTS[phase] and path.suffix == ".md":
                    digest = task.get("digest")
                    if not isinstance(digest, str) or not re.fullmatch(HEX, digest):
                        digest = None
                    doc = Document(path, run_id, digest, recorded=True)
                    reports.add(path)
                    children = (Row(item + ":report", literal(path.relative_to(feature)),
                                    "report", document=doc),)
            rows.append(Row(item, name, status, children))
    title = f"Wave {wave}"
    if type(after) is int and after > 0:
        title += f" after {after}"
    return Row(key, title, _summary(states), tuple(rows))


def _project(feature, run_id, state):
    phase = state["phase"]
    rows = []
    reports = set()
    for i, record in enumerate(state.get("selections", [])):
        early = record.get("phase")
        if early in ("investigate", "define", "challenge"):
            rows.append(Row(f"early:{i}", early.title(), "attempt"))
    groups = {}
    for wave in _history(state):
        groups.setdefault(wave[0], []).append(_occurrence(feature, run_id, *wave, reports))
    focus = phase
    for name in (*ROADMAP, "maintain", *PUBLICATION):
        occurrences = groups.get(name, [])
        if not occurrences and name not in ROADMAP:
            continue
        title = "PR" if name == "pr" else name.title()
        if not occurrences:
            rows.append(Row(name, title, "expected"))
            continue
        latest = occurrences[-1]
        if name == phase:
            current = title
            attention = latest.state
        if len(occurrences) == 1:
            rows.append(Row(name, title, latest.state, latest.children))
        else:
            history = tuple(replace(w, state="previous " + w.state) for w in occurrences[:-1])
            rows.append(Row(name, title, latest.state, (*history, latest)))
            if name == phase:
                focus = latest.key
    for i, guard in enumerate(state.get("guards", [])):
        status = guard.get("status")
        rows.append(Row(f"hold:{i}", "Restriction", status if status in RESTRICTED else "blocked"))
    return Snapshot(_status(state), current, attention, tuple(rows), focus,
                    len(state["events"])), reports
