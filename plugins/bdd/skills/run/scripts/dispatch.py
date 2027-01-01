"""Format a coordinator's fixed choice for the host. No policy or worker calls here."""
import re


FIELDS = ("model", "reasoning_effort")


def settings(data):
    if not isinstance(data, dict) or data.keys() - set(FIELDS):
        raise ValueError("expected settings only")
    for value in data.values():
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", value):
            raise ValueError("invalid setting identifier")
    return dict(data)


def prepare(choice):
    """Only consider options checked and approved for this assignment, in supplied order."""
    worker = choice["worker"]
    if not isinstance(worker, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", worker):
        raise ValueError("expected synthetic worker name")
    preferred = settings(choice["preferred"])
    exact = choice.get("exact", [])
    if (len(preferred) != 2 or not isinstance(exact, list)
            or any(key not in FIELDS for key in exact)):
        raise ValueError("expected both preferences and valid required fields")
    reason = choice["reason"]
    fallback = choice.get("fallback", "unavailable")
    if reason not in ("bounded", "routine", "complex", "conflict", "visual", "impact", "user"):
        raise ValueError("invalid assignment reason")
    if fallback not in ("unavailable", "unsupported", "no-override-authority"):
        raise ValueError("invalid fallback reason")
    available = [settings(option) for option in choice["available"]]
    if preferred in available:
        planned = preferred
    elif exact:
        planned = next((option for option in available
                        if all(option.get(k) == preferred[k] for k in exact)), None)
    else:
        planned = next((option for option in available if len(option) == 2), {})
    record = dict(worker=worker, preferred=preferred, planned=planned, exact=exact,
                  reason=reason, escalated=choice.get("escalated") is True,
                  requested=None, confirmed={})
    if planned is None:
        return {"selection": record, "hold": "required-setting"}
    if planned != preferred:
        record["fallback"] = fallback
    return {"selection": record,
            "spawn_agent": dict(task_name=worker, fork_turns="none", **planned)}


def matches(record):
    requested = record["requested"]
    return requested is not None and requested == record["planned"] and all(
        key not in requested or requested[key] == value
        for key, value in record["confirmed"].items())


def observe(record, receipt):
    """Preserve the actual request separately from plans and independent confirmations."""
    if record["planned"] is None:
        raise ValueError("assignment held")
    requested = settings(receipt["requested"])
    confirmed = settings(receipt.get("confirmed", {}))
    if record["requested"] is not None:
        if requested != record["requested"] or confirmed.keys() & record["confirmed"].keys():
            raise ValueError("cannot replace an observation")
        confirmed.update(record["confirmed"])
    record.update(requested=requested, confirmed=confirmed)
    record["mismatch"] = not matches(record)
