"""Checkpoint one coordinator decision. Only the host can start or stop workers."""
import json
import re
import sys
from pathlib import PurePosixPath
from uuid import uuid4

from dispatch import observe, prepare
from store import fingerprint, runs, transaction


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
            not any(c in path for c in "\x00\n\r\\"), "expected relative path")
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


def start(s, spec, d):
    limit = d.get("limit", 5)
    require(type(limit) is int and limit >= 0, "expected a nonnegative correction limit")
    target = d.get("target")
    if target is not None:
        require(isinstance(target, dict) and set(target) == {"repo", "base", "branch"},
                "expected a repository, base and branch")
        for key in target:
            field(target, key, r"[A-Za-z0-9][A-Za-z0-9_./-]{0,180}")
        require(target["base"] != target["branch"], "need a separate publication branch")
    s.update(spec=spec, inputs={spec: fingerprint(spec)}, candidate=None, target=target,
             remaining=limit, events=[], receipts={}, ready=False, finding=None, methods=[],
             owner=uuid4().hex)
    for early in d.get("early", []):
        phase = early["phase"]
        require(phase in ("investigate", "define", "challenge"), "invalid early phase")
        result = select(s, early["selection"], phase, early["selection"]["worker"])
        if "requested" in early:
            observe(result["selection"], early)
    schedule(s, "review")


def select(s, choice, phase, task_id):
    result = prepare(choice)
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


def task(s, d, status):
    item = next((t for t in s["queue"] if t["id"] == d["task"]), None)
    require(item and item["status"] == status, "assignment not " + status)
    return item


def claim(s, d):
    t = task(s, d, "queued")
    phase = s["phase"]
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
    # Historical helper callers may lack settings. Never infer their choices.
    dispatch = {}
    if "selection" in d:
        result = select(s, d["selection"], phase, t["id"])
        if "hold" in result:
            t.update(status="blocked", reason=result["hold"])
            event(s, "blocked", task=t["id"], reason=t["reason"])
            advance(s)
            return {}
        dispatch["spawn_agent"] = result["spawn_agent"]
    if s["correction"] and not s["charged"]:
        require(s["remaining"] > 0, "correction limit reached")
        s["remaining"] -= 1
        s["charged"] = True
    t["status"] = "running"
    event(s, "claimed", phase=phase, task=t["id"], paths=t["paths"])
    return dispatch


def pin(s, path):
    s["inputs"][local_path(path)] = fingerprint(path)


def record(s, t, d):
    phase = s["phase"]
    outcome = d["outcome"]
    require(outcome in OUTCOMES[phase], "wrong outcome for phase")
    result = {"outcome": outcome}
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
    if phase in ("implement", "verify", "deliver", "commit"):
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
        commit = field(d, "commit", r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
        if phase != "commit":
            require(commit == s["receipts"]["commit"], "different commit")
        s["receipts"][phase] = commit
        result["commit"] = commit
        if phase == "audit":
            require("base_tip" in d and "branch_tip" in d, "missing destination evidence")
            oid = r"[0-9a-f]{%d}" % len(commit)
            base = field(d, "base_tip", oid)
            branch = field(d, "branch_tip", oid + "|absent")
            s["receipts"].update(base_tip=base, branch_tip=branch)
            result.update(base_tip=base, branch_tip=branch)
        if phase == "pr":
            url = field(d, "url", r"https://[a-zA-Z0-9.:-]+/[A-Za-z0-9_./-]+")
            s["receipts"]["url"] = result["url"] = url
    t.update(result, status="done")
    event(s, "completed", phase=phase, task=t["id"], **result)


def posix_parent(path):
    return str(PurePosixPath(path).parent)


def advance(s, *, resumed_candidate=None):
    phase = s["phase"]
    results = s["queue"]
    if s["pause"]:
        stop(s, s["pause"])
        return
    if any(t["status"] in ("queued", "running") for t in results):
        return
    if any(t["status"] != "done" for t in results):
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
    for t in s["queue"]:
        proof = d.get("resolved", {}).get(t["id"])
        if not proof:
            continue
        status = t["status"]
        if status == "unknown" and isinstance(proof, dict):
            record(s, t, proof)
        else:
            required = {"denied": ("restriction-removed",),
                        "unknown": ("never-dispatched", "reconciled-safe"),
                        "blocked": ("resolved",)}
            require(proof in required.get(status, ()), "insufficient resolution")
            t.update(status="queued")
        t.pop("reason", None)
        event(s, "resolved", task=t["id"], basis="receipt" if isinstance(proof, dict) else proof)
    s["pause"] = None
    if d.get("change"):
        require(not s["receipts"], "cannot change a publication in flight")
        s.update(pending_change=True, ready=False)

    # Preserve a requested revision until outstanding effects have been reconciled.
    restricted = any(t["status"] in ("denied", "unknown", "blocked") for t in s["queue"])
    current = field(d, "candidate", HEX) if s["candidate"] or d.get("candidate") else None
    changed = current != s["candidate"]
    if changed:
        require(not s["receipts"], "reconcile publication before changing candidates")
    if restricted:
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
                remaining=s["remaining"], ready=s["ready"], candidate=s["candidate"],
                target=s["target"], receipts=s["receipts"], queue=s["queue"])


def check_inputs(s):
    for path, previous in s["inputs"].items():
        require(fingerprint(path) == previous, "stale inputs: hold for review")


def execute(spec, action, d):
    require(re.fullmatch(r"bdd/features/[a-z0-9]+(?:-[a-z0-9]+)*/spec\.md", spec),
            "use the exact project-relative feature spec")
    feature = posix_parent(spec)
    creating = action == "start"
    run_id = d.get("run")
    if creating:
        run_id = run_id or uuid4().hex
    elif not run_id:
        choices = runs(feature)
        if len(choices) != 1:
            return {"select_run": choices}
        run_id = choices[0]
    dispatch = {}
    with transaction(feature, run_id, create=creating) as s:
        if creating:
            start(s, spec, d)
        else:
            require(s["spec"] == spec, "wrong agreement")
            if action == "status":
                return dict(view(s, run_id), selections=s.get("selections", []))
            if action == "resume" and s["owner"] and "takeover" not in d:
                return {"run": run_id, "active": True, "phase": s["phase"]}
            if action != "resume":
                require(s["owner"] and s["owner"] == d.get("owner"), "not active coordinator")
            if action == "resume":
                # Reconcile a confirmed maintenance write before checking its new digest.
                # Any mismatch rolls back the entire transaction, including ownership.
                resume(s, d)
                check_inputs(s)
            elif action == "split":
                require(not s["pause"], "dispatch suspended")
                split(s, d["parts"])
            elif action == "claim":
                check_inputs(s)
                dispatch = claim(s, d)
            elif action == "observe":
                item = task(s, d, "running")
                latest = next((r for r in reversed(s.get("selections", []))
                               if r["task"] == item["id"]), None)
                require(latest and latest["worker"] == d["worker"], "wrong worker")
                observe(latest, d)
                dispatch["mismatch"] = latest["mismatch"]
            elif action == "finish":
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
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        detail = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(json.dumps({"hold": detail}), file=sys.stderr)
        sys.exit(2)
