"""Checkpoint one coordinator decision. Only the host can start or stop workers."""
from copy import deepcopy
from functools import partial
import json
import re
import sys
from pathlib import Path, PurePosixPath
from uuid import uuid4

from dispatch import fields, matches, observe, prepare, settings, validate_pins
from store import CODES, GuardError, fingerprint, runs, transaction


REPORTS = {"review": "reviews", "implement": "implementation", "verify": "verification",
           "deliver": "delivery", "maintain": "changes"}
PUBLICATION = ("commit", "audit", "push", "pr")
OUTCOMES = {
    "review": {"clear"}, "implement": {"built"}, "verify": {"pass", "gap", "defect"},
    "deliver": {"ready", "gap", "defect"}, "maintain": {"applied"},
    "commit": {"committed"}, "audit": {"checked"}, "push": {"pushed"}, "pr": {"opened"}
}
HEX = r"[0-9a-f]{64}"
ID = r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,95}"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def field(data, key, pattern=ID):
    value = data[key]
    require(isinstance(value, str) and re.fullmatch(pattern, value), "invalid " + key)
    return value


def local_path(path):
    require(isinstance(path, str) and 0 < len(path) <= 320 and
            not path.startswith("/") and not set(path.split("/")) & {"", ".", ".."} and
            path.isprintable() and "\\" not in path, "expected relative path")
    return path


def event(s, kind, **values):
    s["events"].append({"event": kind, **values})


def schedule(s, phase, correction=False):
    s["wave"] = s.get("wave", 0) + 1
    s["phase"] = phase
    s["queue"] = [{"id": str(s["wave"]), "status": "queued", "paths": []}]
    s["correction"] = correction
    s["charged"] = False
    s["pause"] = None
    event(s, "scheduled", phase=phase, wave=s["wave"], after=s["wave"] - 1)


def stop(s, reason):
    s["pause"] = reason
    if not any(t["status"] == "running" for t in s["queue"]):
        s["owner"] = None
        event(s, "stopped", reason=reason)


def validate_target(target):
    if target is not None:
        require(isinstance(target, dict) and set(target) == {"repo", "base", "branch"},
                "expected a repository, base and branch")
        for key in target:
            field(target, key, r"[A-Za-z0-9][A-Za-z0-9_./-]{0,180}")
        require(target["base"] != target["branch"], "need a separate publication branch")


def start(s, spec, d):
    limit = d.get("limit", 5)
    require(type(limit) is int and limit >= 0, "expected a nonnegative correction limit")
    target = d.get("target")
    validate_target(target)
    s.update(spec=spec, inputs={spec: fingerprint(spec)}, candidate=None, target=target,
             remaining=limit, events=[], receipts={}, ready=False, finding=None, methods=[],
             owner=uuid4().hex, pins=validate_pins(d.get("pins", {})))
    if "coordination" in d:
        coordinate(s, d["coordination"])
    for early in d.get("early", []):
        phase = early["phase"]
        require(phase in ("investigate", "define", "challenge"), "invalid early phase")
        result = select(s, early["selection"], phase, early["selection"]["worker"])
        if "requested" in early:
            observe(result["selection"], early)
    schedule(s, "review")


def coordinate(s, receipt):
    choice = receipt["selection"]
    result = select(s, choice, "run", choice["worker"])
    require("hold" not in result, "required coordinator setting")
    record = result["selection"]
    if record["context"] == "fixed":
        require("requested" not in receipt, "no switch request for fixed coordination")
        confirmed = settings(receipt.get("confirmed", {}))
        inherited = fields(receipt.get("inherited", []))
        require(inherited == record["inherit"] and
                all(record["preferred"][k] in (None, confirmed[k])
                    for k in inherited if k in confirmed), "coordinator settings mismatch")
        record.update(confirmed=confirmed, inherited=inherited)
    else:
        observe(record, receipt)
        require(matches(record), "coordinator settings mismatch")


def select(s, choice, phase, task_id):
    result = prepare(choice, phase, s.get("pins", {}))
    record = result["selection"]
    history = s.setdefault("selections", [])
    require(all(r["worker"] != record["worker"] for r in history), "worker name reused")
    record.update(phase=phase, task=task_id)
    history.append(record)
    return result


def split(s, parts):
    require(s["phase"] in ("implement", "verify") and len(s["queue"]) == 1
            and s["queue"][0]["status"] == "queued", "cannot partition started work")
    require(isinstance(parts, list) and 2 <= len(parts) <= 64, "expected 2-64 assignments")
    queue = []
    for i, paths in enumerate(parts, 1):
        require(isinstance(paths, list) and paths, "each assignment needs a scope")
        queue.append({"id": f"{s['wave']}.{i}", "paths": [local_path(p) for p in paths],
                      "status": "queued"})
    s["queue"] = queue
    event(s, "partitioned", tasks=[t["id"] for t in queue])


def overlaps(left, right):
    def paths(task):
        return [PurePosixPath(p.casefold()) for p in task["paths"]]
    return any(a.is_relative_to(b) or b.is_relative_to(a) for a in paths(left) for b in paths(right))


def guard_failure(s, guard, status, task_id=None):
    """Only retain the observed predicate and the affected relative paths."""
    path = local_path(guard["input"])
    scope = "." if guard["scope"] == "." else local_path(guard["scope"])
    role, code = guard["role"], guard["code"]
    require(code in CODES and role in ("parent", "leaf", "unknown"), "invalid guard")
    require((scope == path and role != "parent") or
            (PurePosixPath(scope) in PurePosixPath(path).parents and role != "leaf"),
            "invalid guard scope")
    failure = str(len(s["events"]))
    entry = dict(failure=failure, code=code, role=role, scope=scope, input=path,
                 status=status, task=task_id)
    s.setdefault("guards", []).append(entry)
    event(s, "guard-failed", **entry)


def uncertain_inputs(s, item):
    """Without a worker observation any parent on a pinned path could be restricted."""
    if item["status"] not in ("denied", "unknown") or any(
            g["task"] == item["id"] for g in s.get("guards", [])):
        return []
    # A lost reply cannot identify the failing component. Keep independent
    # branches and non-file task scopes (e.g. separate trace requests) usable.
    pinned = {path.partition("/")[0].casefold() for path in s["inputs"]}
    return [path.partition("/")[0] for path in item["paths"]
            if path.partition("/")[0].casefold() in pinned]


def held(s, paths):
    """Compare scopes in memory before any probe, including implicit input pins."""
    scopes = [g["scope"] for g in s.get("guards", [])]
    for t in s["queue"]:
        if t["status"] in ("denied", "unknown", "blocked"):
            scopes.extend(t["paths"] or ["."])
            scopes.extend(uncertain_inputs(s, t))
    return overlaps({"paths": paths or ["."]}, {"paths": scopes})


def eligible(s, item):
    # The agreement is common to all tasks. Split paths include all other dependencies.
    return not held(s, [s["spec"], *(item["paths"] or ["."])])


def reconcile_guards(s, d):
    pending = []
    for g in list(s.get("guards", [])):
        proof = d.get("validation", {}).get(g["failure"])
        if proof is None:
            continue
        basis = {"denied": "restriction-removed", "unknown": "reconciled-safe",
                 "blocked": "authorized-recheck"}[g["status"]]
        require(isinstance(proof, dict) and proof.get("basis") == basis,
                "insufficient guard resolution")
        evidence = field(proof, "evidence")
        if g["task"]:
            item = task(s, g, g["status"])
            if "effect" not in item:
                item.update(status="queued")
                item.pop("reason", None)
        s["guards"].remove(g)
        event(s, "validation-authorized", failure=g["failure"], basis=basis, evidence=evidence)
        pending.append(g)
    return pending


def task(s, d, status):
    item = next((t for t in s["queue"] if t["id"] == d["task"]), None)
    require(item and item["status"] == status, "assignment not " + status)
    return item


def claim(s, d):
    t = task(s, d, "queued")
    phase = s["phase"]
    require("effect" not in t, "cannot replay an observed publication effect")
    require(not s["pause"], "dispatch suspended")
    for other in s["queue"]:
        if other["status"] in ("running", "denied", "unknown", "blocked") and overlaps(t, other):
            require(phase == "verify" and other["status"] == "running", "scope unavailable")
    if phase in ("implement", "maintain"):
        require(d.get("authorized") == phase, "settle scope and authorize edits first")
    if phase in PUBLICATION:
        require(s["ready"] and s["target"] and d.get("target") == s["target"] and
                d.get("authorized") == phase, "publication needs fresh exact authority")
        require(field(d, "candidate", HEX) == s["candidate"], "candidate changed")
        if phase == "push":
            require(s["receipts"].get("audit") == s["receipts"]["commit"] and
                    s["receipts"].get("base_tip") and s["receipts"].get("branch_tip"),
                    "missing destination audit")
    # Keep unselected historical callers compatible without allowing a pin bypass.
    require("selection" in d or not s.get("pins"), "caller settings require selection")
    dispatch = {}
    t.pop("worker", None)
    t.pop("dispatch_hold", None)
    if "selection" in d:
        result = select(s, d["selection"], phase, t["id"])
        if "hold" in result:
            t.update(status="blocked", reason=result["hold"])
            event(s, "blocked", task=t["id"], reason=t["reason"])
            advance(s)
            return {}
        t["worker"] = result["selection"]["worker"]
        dispatch["spawn_agent"] = result["spawn_agent"]
    if s["correction"] and not s["charged"]:
        require(s["remaining"] > 0, "correction limit reached")
        s["remaining"] -= 1
        s["charged"] = True
    t["status"] = "running"
    event(s, "claimed", phase=phase, task=t["id"], paths=t["paths"])
    return dispatch


def pin(s, path):
    path = local_path(path)
    require(not held(s, [path]), "input held")
    s["inputs"][path] = fingerprint(path)


def attempt(s, t):
    worker = t.get("worker")
    if worker is None:
        return None  # Unselected or historical claim, never borrow a prior selection.
    selection = next((r for r in s["selections"] if r["worker"] == worker), None)
    require(selection and selection["task"] == t["id"] and selection["phase"] == s["phase"]
            and selection["planned"] is not None, "invalid attempt " + worker)
    return selection


def observe_attempt(s, t, receipt):
    selection = attempt(s, t)
    require(selection and selection["worker"] == receipt["worker"], "wrong worker")
    observe(selection, receipt)
    return selection["mismatch"]


def publication_result(s, d):
    phase = s["phase"]
    commit = field(d, "commit", r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
    require(d.get("target", s["target"]) == s["target"], "different publication target")
    result = dict(commit=commit)
    if phase == "commit":
        result["candidate"] = field(d, "candidate", HEX)
    elif phase == "audit":
        require("base_tip" in d and "branch_tip" in d, "missing destination evidence")
        oid = r"[0-9a-f]{%d}" % len(commit)
        result.update(base_tip=field(d, "base_tip", oid),
                      branch_tip=field(d, "branch_tip", oid + "|absent"))
    elif phase == "pr":
        result["url"] = field(d, "url", r"https://[a-zA-Z0-9.:-]+/[A-Za-z0-9_./-]+")
    return result


def record(s, t, d):
    phase = s["phase"]
    outcome = d["outcome"]
    require(outcome in OUTCOMES[phase], "wrong outcome for phase")
    result = {"outcome": outcome}
    selection = attempt(s, t)
    require(d.get("worker", t.get("worker")) == t.get("worker"), "wrong worker")
    if phase in PUBLICATION:
        result.update(publication_result(s, d))
        require(t.get("effect", result) == result, "different publication effect")
    conflict = phase in ("push", "pr") and result["commit"] != s["receipts"]["commit"]
    if selection:
        if selection.get("mismatch") is not False or not matches(selection):
            reason = "missing" if selection["requested"] is None else "mismatch"
            t["dispatch_hold"] = reason
            event(s, "dispatch-held", phase=phase, task=t["id"], worker=t["worker"], reason=reason)
        else:
            t.pop("dispatch_hold", None)
        if (conflict or "dispatch_hold" in t) and phase in ("commit", "push", "pr"):
            # Persist a checked effect without granting a receipt for the next phase.
            if "effect" not in t:
                save_effect(s, t, result)
            t.update(status="unknown", reason="different-commit" if conflict else "dispatch-held")
        if conflict or "dispatch_hold" in t:
            return False
    if phase in REPORTS:
        report = local_path(d["report"])
        folder = str(PurePosixPath(s["spec"]).parent / REPORTS[phase])
        require(posix_parent(report) == folder and report.endswith(".md"), "wrong report directory")
        require(report not in s["inputs"], "expected a fresh report")
        pin(s, report)
        result.update(report=report, digest=s["inputs"][report])
    if phase == "maintain":
        # A confirmed revision supersedes the old agreement, even after a lost reply.
        pin(s, s["spec"])
    if phase in ("review", "maintain"):
        for path in d.get("inputs", []):
            pin(s, path)
    if phase in ("implement", "verify", "deliver"):
        result["candidate"] = field(d, "candidate", HEX)
        if phase == "verify" and s["candidate"] is None:
            s["candidate"] = result["candidate"]
        if phase in ("verify", "deliver"):
            require(result["candidate"] == s["candidate"], "stale evidence")
    if outcome == "defect":
        result.update(finding=field(d, "finding"), progress=d.get("progress") is True)
    if outcome == "gap":
        result["method"] = field(d, "method")
    if phase in PUBLICATION:
        if phase != "commit":
            require(result["commit"] == s["receipts"]["commit"], "different commit")
        s["receipts"][phase] = result["commit"]
        for key in ("base_tip", "branch_tip", "url"):
            if key in result:
                s["receipts"][key] = result[key]
    t.update(result, status="done")
    if phase == "pr":
        t["target"] = s["target"]
    event(s, "completed", phase=phase, task=t["id"], **result)
    return True


def posix_parent(path):
    return str(PurePosixPath(path).parent)


def advance(s, *, resumed_candidate=None):
    phase = s["phase"]
    results = s["queue"]
    if s["pause"]:
        stop(s, s["pause"])
        return
    if any(t["status"] == "running" or (t["status"] == "queued" and eligible(s, t))
           for t in results):
        return
    if s.get("guards") or any(t["status"] != "done" for t in results):
        stop(s, "blocked")
        return
    defect = next((t for t in results if t["outcome"] == "defect"), None)
    gap = next((t for t in results if t["outcome"] == "gap"), None)
    if defect:
        if s["finding"] == defect["finding"] and not defect["progress"]:
            stop(s, "stalled")
        elif s["remaining"] == 0:
            stop(s, "limit")
        elif s["receipts"]:
            stop(s, "changed-after-commit")
        else:
            s["finding"] = defect["finding"]
            schedule(s, "implement", correction=True)
    elif gap:
        if gap["method"] in s["methods"]:
            stop(s, "no-new-evidence")
        else:
            s["methods"].append(gap["method"])
            schedule(s, "verify")
    elif phase == "maintain":
        schedule(s, "review")
    elif phase == "review":
        schedule(s, "implement")
    elif phase == "implement":
        # A worker may have finished during a pause, before the current snapshot was taken.
        built = results[0]["candidate"] if len(results) == 1 else None
        s["candidate"] = resumed_candidate or built
        s["methods"] = []
        schedule(s, "verify")
    elif phase == "verify":
        schedule(s, "deliver")
    elif phase == "deliver":
        s["ready"] = True
        if s["target"]:
            schedule(s, "audit" if "commit" in s["receipts"] else "commit")
        else:
            stop(s, "locally-ready")
    elif phase == "commit" and results[0]["candidate"] != s["candidate"]:
        s.update(candidate=results[0]["candidate"], ready=False, methods=[])
        schedule(s, "verify")
    elif phase == "pr":
        stop(s, "delivered")
    else:
        schedule(s, PUBLICATION[PUBLICATION.index(phase) + 1])


def complete(s, d):
    t = task(s, d, "running")
    if d["outcome"] in ("denied", "blocked", "unknown"):
        t.update(status=d["outcome"], reason=field(d, "reason"))
        if "guard" in d:
            guard_failure(s, d["guard"], t["status"], t["id"])
        else:
            event(s, t["status"], task=t["id"], reason=t["reason"])
    else:
        record(s, t, d)
    advance(s)


def refresh_verification(s, current):
    """Keep unresolved claims intact. Only completed checks need fresh task IDs."""
    s.update(candidate=current, ready=False, methods=[])
    for index, item in enumerate(s["queue"]):
        if item["status"] == "done" and item["candidate"] != current:
            replacement = uuid4().hex
            event(s, "superseded", task=item["id"], replacement=replacement, candidate=current)
            s["queue"][index] = {"id": replacement, "paths": item["paths"], "status": "queued"}


def resume(s, d):
    """The host reconciles workers and receipts before requesting a takeover."""
    if s["owner"]:
        require(d.get("takeover") == s["owner"] and d.get("inactive") is True,
                "active coordinator")
        for t in s["queue"]:
            if t["status"] == "running":
                t.update(status="unknown", reason="interrupted")
                event(s, "interrupted", task=t["id"])
    s["owner"] = uuid4().hex
    event(s, "resumed")
    observations = d.get("observations", {})
    require(isinstance(observations, dict), "expected observations by task")
    for task_id, receipt in observations.items():
        item = task(s, {"task": task_id}, "unknown")
        observe_attempt(s, item, receipt)
    pending = reconcile_guards(s, d)
    uncertain = {}
    for t in s["queue"]:
        proof = d.get("resolved", {}).get(t["id"])
        if not proof:
            continue
        require(not any(g["task"] == t["id"] for g in s.get("guards", [])),
                "guard evidence required")
        status = t["status"]
        scopes = uncertain_inputs(s, t)
        if scopes:
            uncertain[t["id"]] = scopes
            if status == "unknown" and not isinstance(proof, dict):
                require(t["id"] in d.get("evidence", {}), "reconciliation evidence required")
                event(s, "validation-authorized", task=t["id"], basis=proof,
                      evidence=field(d["evidence"], t["id"]))
        if status == "unknown" and isinstance(proof, dict):
            t.update(status="running")
            require(eligible(s, t), "scope unavailable")
            if not record(s, t, proof):
                t["status"] = "unknown"
                uncertain.pop(t["id"], None)
                continue
        else:
            require("effect" not in t, "cannot requeue an observed publication effect")
            required = {"denied": ("restriction-removed",),
                        "unknown": ("never-dispatched", "reconciled-safe"),
                        "blocked": ("resolved",)}
            require(proof in required.get(status, ()), "insufficient resolution")
            if status == "denied":
                require(t["id"] in d.get("evidence", {}), "denial evidence required")
                event(s, "restriction-lifted", task=t["id"], evidence=field(d["evidence"], t["id"]))
            t.update(status="queued")
        t.pop("reason", None)
        event(s, "resolved", task=t["id"], basis="receipt" if isinstance(proof, dict) else proof)
    # Reconcile an approved maintenance write before comparing its new digest.
    # A stale digest rolls back the entire transition, including resolutions.
    for g in pending:
        require(not held(s, [g["input"]]), "input still held")
    for scopes in uncertain.values():
        require(not held(s, scopes), "input still held")
    check_inputs(s)
    for task_id in uncertain:
        event(s, "resolved", task=task_id, basis="fresh-validation")
    for g in pending:
        if g["input"] not in s["inputs"]:
            fingerprint(g["input"])
        event(s, "resolved", task=g["task"], failure=g["failure"], basis="fresh-validation")
    s["pause"] = None
    publication = s["receipts"] or any("effect" in t for t in s["queue"])
    if d.get("change"):
        require(not publication, "cannot change a publication in flight")
        s.update(pending_change=True, ready=False)

    # Preserve a requested revision until outstanding effects have been reconciled.
    restricted = any(t["status"] in ("denied", "unknown", "blocked") for t in s["queue"])
    current = field(d, "candidate", HEX) if s["candidate"] or d.get("candidate") else None
    changed = current != s["candidate"]
    if changed:
        require(not publication, "reconcile publication before changing candidates")
    if restricted or s.get("guards"):
        if changed and s["phase"] == "verify":
            refresh_verification(s, current)
        advance(s)
        return

    if s.pop("pending_change", False):
        s.update(ready=False, candidate=None, methods=[], finding=None)
        schedule(s, "maintain")
    elif changed and s["phase"] in ("verify", "deliver", "commit"):
        s.update(candidate=current, ready=False, methods=[])
        schedule(s, "verify")
    elif d.get("new_evidence"):
        require(s["phase"] in ("verify", "deliver") and not s["ready"], "no evidence gap")
        method = field(d, "new_evidence")
        require(method not in s["methods"], "need a new method or changed prerequisite")
        s["methods"].append(method)
        schedule(s, "verify")
    elif all(t["status"] == "done" for t in s["queue"]):
        advance(s, resumed_candidate=current)


def view(s, run_id):
    return dict(run=run_id, phase=s["phase"], active=bool(s["owner"]), hold=s["pause"],
                remaining=s["remaining"], ready=s["ready"] and not s.get("guards"), candidate=s["candidate"],
                target=s["target"], receipts=s["receipts"], queue=s["queue"],
                guards=s.get("guards", []))


def recorded_status(s, run_id, current):
    result = view(s, run_id)
    comparison = "unchecked"
    if current is not None and s["candidate"] is not None:
        comparison = "matching" if current == s["candidate"] else "changed"
    # Completion order survives queue replacement. Review has no candidate.
    keys = ("phase", "task", "report", "digest", "candidate")
    reports = [{key: e[key] for key in keys if key in e}
               for e in s["events"] if e["event"] == "completed" and "report" in e]
    return dict(result, selections=s.get("selections", []), pins=s.get("pins", {}),
                comparison=comparison,
                recorded=dict(ready=result["ready"], candidate=result["candidate"]),
                reports=reports)


def check_inputs(s):
    for path, previous in s["inputs"].items():
        if not held(s, [path]):
            require(fingerprint(path) == previous, "stale inputs: hold for review")


class Conflict(Exception):
    def __init__(self, result):
        self.result = result


def finished(s):
    """Require positive final evidence. A pause reason is caller controlled."""
    if (s["owner"] is not None or s["ready"] is not True or s.get("pending_change")
            or s.get("guards", []) != [] or not isinstance(s["queue"], list)
            or len(s["queue"]) != 1):
        return False
    t, = s["queue"]
    if (t["status"] != "done" or "dispatch_hold" in t or "reason" in t or
            ("worker" in t and (not t["worker"] or not matches(attempt(s, t))))):
        return False
    candidate = field(s, "candidate", HEX)
    field(s["inputs"], s["spec"], HEX)
    receipts = s["receipts"]
    if s["target"] is None:
        return (s["phase"] == "deliver" and t["outcome"] == "ready" and
                t["candidate"] == candidate and receipts == {} and "effect" not in t
                and field(s["inputs"], t["report"], HEX) == t["digest"])
    if s["phase"] != "pr" or t["outcome"] != "opened":
        return False
    validate_target(s["target"])
    commit = field(receipts, "commit", r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
    oid = r"[0-9a-f]{%d}" % len(commit)
    field(receipts, "base_tip", oid)
    field(receipts, "branch_tip", oid + "|absent")
    result = dict(outcome="opened", **publication_result(s, t))
    # Use authoritative completions, never the events.jsonl projection.
    # A changed commit can require a second delivery for the new candidate.
    completed = {e["phase"]: e for e in s["events"] if e["event"] == "completed"}
    delivery = completed["deliver"]
    for phase in PUBLICATION:
        record = completed[phase]
        if (record["outcome"] not in OUTCOMES[phase] or record["commit"] != commit
                or receipts[phase] != commit or record.get("target", s["target"]) != s["target"]):
            return False
    return (delivery["outcome"] == "ready" and delivery["candidate"] == candidate
            and completed["commit"]["candidate"] == candidate
            and completed["audit"]["base_tip"] == receipts["base_tip"]
            and completed["audit"]["branch_tip"] == receipts["branch_tip"]
            and completed["pr"]["task"] == t["id"] and completed["pr"]["url"] == receipts["url"]
            and t["commit"] == commit and t["url"] == receipts["url"]
            and t.get("effect", result) == result)


def admit(spec, checkpoints):
    blockers = {}
    recovery = None
    for name, s, error in checkpoints:
        if error:
            blockers[name or "runs/"] = error
            break
        try:
            if s["spec"] != spec:
                blockers[name] = "different agreement"
            elif not finished(s):
                reason = "active" if s["owner"] else "unfinished"
                if (s["owner"] is None and not s.get("guards") and s["queue"]
                        and all(t["status"] == "queued" and "effect" not in t for t in s["queue"])
                        and s["phase"] in OUTCOMES and spec in s["inputs"]):
                    recovery = name
                blockers[name] = reason
        except (KeyError, TypeError, ValueError, AttributeError):
            blockers[name] = "inconsistent checkpoint"
    if blockers:
        result = dict(hold="feature conflict", blockers=blockers)
        if len(blockers) == 1 and recovery:
            result["resume"] = f'$bdd:run resume "{spec}" run ID {recovery}'
        raise Conflict(result)


def reconcile(s, d):
    """Journal a confirmed write only. Acceptance still requires ordinary admission."""
    phase = s["phase"]
    require(phase in ("commit", "push", "pr") and s["target"] and
            d.get("target") == s["target"], "expected exact publication target")
    validate_target(s["target"])
    if s["owner"] and d.get("owner") != s["owner"]:
        require(d.get("takeover") == s["owner"] and d.get("inactive") is True,
                "active coordinator")
    require(len(s["queue"]) == 1, "ambiguous publication attempt")
    t, = s["queue"]
    require(t["id"] == d["task"] and t["status"] in ("running", "unknown"),
            "no outstanding attempt")
    require(d.get("worker") == t.get("worker"), "wrong worker")
    require(d["outcome"] in OUTCOMES[phase], "wrong outcome for phase")
    result = dict(outcome=d["outcome"], **publication_result(s, d))
    require(t.get("effect", result) == result, "different publication effect")
    if "effect" not in t:
        save_effect(s, t, result)
        t.update(status="unknown", reason="effect-observed")
        stop(s, "blocked")


def save_effect(s, t, result):
    t["effect"] = result
    event(s, "effect-observed", phase=s["phase"], task=t["id"], worker=t.get("worker"),
          target=s["target"], **result)


def execute(spec, action, d):
    require(re.fullmatch(r"bdd/features/[a-z0-9]+(?:-[a-z0-9]+)*/spec\.md", spec),
            "use the exact project-relative feature spec")
    feature = posix_parent(spec)
    run_id = d.get("run")
    if action == "status" and "candidate" in d:
        field(d, "candidate", HEX)
    if action == "start":
        run_id = run_id or uuid4().hex
    elif not run_id:
        choices = runs(feature)
        if len(choices) != 1:
            return {"select_run": choices}
        run_id = choices[0]
    try:
        result = transition(feature, spec, action, d, run_id)
    except Conflict as exc:
        return exc.result

    # The transaction has closed. Only the coordinator supplies the invocation
    # context, including null for an unknown origin on explicit resume.
    if (action == "start" or (action == "resume" and "viewer" in d)) and (
            "queue" in result and "failed_action" not in result):
        try:
            if not d.get("viewer") or not Path(__file__).with_name("viewer_rex.py").is_file():
                raise ValueError("viewer unavailable")
            from viewer_rex import automatic
            automatic(d["viewer"], Path.cwd() / feature, result["run"])
        except Exception:
            # No optional integration failure may turn a commit into a failed reply.
            result["viewer_notice"] = "Viewer unavailable or launch unconfirmed. Check the Rex layout."
    return result


def transition(feature, spec, action, d, run_id):
    creating = action == "start"
    dispatch = {}
    admission = None
    if action in ("start", "claim", "split", "resume") or (
            action == "finish" and d.get("outcome") not in ("blocked", "denied", "unknown")):
        admission = partial(admit, spec)
    with transaction(feature, run_id, create=creating, admit=admission) as s:
        if creating:
            start(s, spec, d)
        else:
            require(s["spec"] == spec, "wrong agreement")
            if action == "status":
                return recorded_status(s, run_id, d.get("candidate"))
            if action == "reconcile":
                reconcile(s, d)
                return view(s, run_id)
            if action == "resume" and s["owner"] and "takeover" not in d:
                return {"run": run_id, "active": True, "phase": s["phase"]}
            if action != "resume":
                require(s["owner"] and s["owner"] == d.get("owner"), "not active coordinator")
            before = deepcopy(s)
            try:
                if action == "resume":
                    resume(s, d)
                    if "pins" in d:
                        s["pins"] = validate_pins(d["pins"])
                    if "coordination" in d:
                        coordinate(s, d["coordination"])
                elif action == "split":
                    require(not s["pause"], "dispatch suspended")
                    split(s, d["parts"])
                elif action == "claim":
                    require(eligible(s, task(s, d, "queued")), "scope unavailable")
                    check_inputs(s)
                    dispatch = claim(s, d)
                elif action == "observe":
                    item = task(s, d, "running")
                    dispatch["mismatch"] = observe_attempt(s, item, d)
                elif action == "finish":
                    if d.get("outcome") not in ("blocked", "denied", "unknown"):
                        require(eligible(s, task(s, d, "running")), "scope unavailable")
                    if d.get("outcome") in ("clear", "ready", "pass", "opened"):
                        check_inputs(s)
                    complete(s, d)
                elif action == "pause":
                    stop(s, field(d, "reason"))
                elif action == "hold":
                    require(not any(t["status"] == "running" for t in s["queue"]), "workers active")
                    stop(s, "blocked")
                else:
                    raise ValueError("unknown action")
            except GuardError as exc:
                # Commit the new restriction alone, never a partial claim, result or takeover.
                s.clear()
                s.update(before)
                status = {"inaccessible": "denied", "indeterminate": "unknown"}.get(
                    exc.code, "blocked")
                guard_failure(s, exc.guard, status)
                dispatch["failed_action"] = action
                advance(s)
        result = dict(view(s, run_id), **dispatch)
        if s["owner"]:
            result["owner"] = s["owner"]
        return result


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "prepare":
        print(json.dumps(prepare(json.loads(sys.argv[2]))))
        return
    if len(sys.argv) not in (3, 4):
        raise ValueError("usage: run.py SPEC ACTION [JSON]")
    data = json.loads(sys.argv[3]) if len(sys.argv) == 4 else {}
    require(isinstance(data, dict), "expected a JSON object")
    print(json.dumps(execute(sys.argv[1], sys.argv[2], data), separators=(",", ":")))


if __name__ == "__main__":
    try:
        main()
    except GuardError as exc:
        print(json.dumps({"hold": "guard", "guard": exc.guard}), file=sys.stderr)
        sys.exit(2)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        detail = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(json.dumps({"hold": detail}), file=sys.stderr)
        sys.exit(2)
