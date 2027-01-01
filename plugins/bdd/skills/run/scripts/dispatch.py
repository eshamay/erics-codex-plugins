"""Plan one BDD assignment and compare observations. Only the host can execute it."""
import re


FIELDS = ("model", "reasoning_effort")
# The shared starting table. Assignment-specific judgments take priority.
LUNA, SOL, ASTRA, TERRA = "gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra", "gpt-6.1-terra"
STARTING = {
    "investigate": (LUNA, "high"), "support": (LUNA, "high"),
    "define": (SOL, "medium"), "implement": (SOL, "medium"),
    "deliver": (SOL, "medium"), "commit": (SOL, "medium"),
    "challenge": (ASTRA, "medium"), "review": (ASTRA, "medium"), "audit": (ASTRA, "medium"),
    "run": (SOL, "high"), "integrate": (SOL, "high"),
    "maintain": (SOL, "high"), "verify": (SOL, "high"),
    "push": (SOL, "low"), "pr": (SOL, "low"),
}
SPECIAL = {
    "bounded": (LUNA, "high"), "visual": (TERRA, "medium"),
    "complex": (ASTRA, "high"), "conflict": (ASTRA, "high"), "impact": (ASTRA, "high"),
}


def fields(names):
    if not isinstance(names, list) or any(k not in FIELDS for k in names):
        raise ValueError("invalid setting fields")
    return [k for k in FIELDS if k in names]


def validate_pins(pins):
    """Only original caller fields explicitly requested for this scope. Null means hidden."""
    if not isinstance(pins, dict) or pins.keys() - STARTING.keys() - {"all"}:
        raise ValueError("invalid caller scope")
    checked = {}
    for scope, values in pins.items():
        if not isinstance(values, dict) or values.keys() - set(FIELDS):
            raise ValueError("invalid caller fields")
        settings({k: v for k, v in values.items() if v is not None})
        if values:
            checked[scope] = dict(values)
    return checked


def applicable(pins, phase):
    active = {k: v for k, v in pins.items() if k in ("all", phase)}
    combined = dict(active.get("all", {}))
    for field, value in active.get(phase, {}).items():
        if field in combined and combined[field] != value:
            raise ValueError("conflicting caller instructions")
        combined[field] = value
    return active, combined


def settings(data):
    if not isinstance(data, dict) or data.keys() - set(FIELDS):
        raise ValueError("expected settings only")
    for value in data.values():
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", value):
            raise ValueError("invalid setting identifier")
    return dict(data)


def prepare(choice, phase=None, pins=None):
    """Accept only fresh host capabilities for this action. Never infer pins from the caller."""
    worker = choice["worker"]
    if not isinstance(worker, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", worker):
        raise ValueError("expected synthetic worker name")
    context = choice.get("context", "worker")
    if phase is not None:
        if ((phase != "run" and context != "worker") or "selected" in choice
                or choice.get("pins", pins) != pins or choice.get("phase", phase) != phase):
            raise ValueError("use the run's phase and caller instruction")
    else:
        phase = choice.get("phase")
        pins = choice.get("pins", {})
    if context not in ("worker", "stage", "fixed") or (phase == "run" and context == "worker"):
        raise ValueError("invalid execution context")
    if "selected" in choice:
        if phase not in STARTING or choice["selected"] != {"worker": worker, "phase": phase}:
            raise ValueError("wrong selected assignment")
        return {"execute": phase}

    reason = choice.get("reason", "routine")
    fallback = choice.get("fallback", "unavailable")
    if reason not in (*SPECIAL, "routine", "user"):
        raise ValueError("invalid assignment reason")
    if fallback not in ("unavailable", "unsupported", "no-override-authority"):
        raise ValueError("invalid fallback reason")
    if phase is None:  # Older formatter clients supply the complete preference.
        recommended = settings(choice["preferred"])
    else:
        recommended = dict(zip(FIELDS, SPECIAL.get(reason, STARTING[phase])))
    named = settings(choice.get("preferred", {}))
    preferred = {**recommended, **named}
    if len(preferred) != 2:
        raise ValueError("expected both settings")
    active, kept = applicable(validate_pins(pins), phase)
    if any(k in named and named[k] != v for k, v in kept.items()):
        raise ValueError("conflicting explicit settings")
    preferred.update(kept)
    exact = fields(fields(choice.get("exact", [])) + list(kept))
    guaranteed = fields(choice.get("guaranteed", []))
    if not set(guaranteed) <= kept.keys():
        raise ValueError("guarantee must cover original caller pins")
    available = [settings(option) for option in choice["available"]]
    if context == "fixed" or fallback == "no-override-authority":
        available = []
    if context == "fixed":
        fallback = "fixed"

    # A guaranteed omission binds only its own field. A hidden value cannot be guessed.
    def binds(option, key):
        return option[key] == preferred[key] if key in option else key in guaranteed

    options = [option for option in [*available, {}]
               if all(binds(option, k) for k in exact)]
    planned = next((o for o in options if all(binds(o, k) for k in FIELDS)), None)
    if planned is None:
        planned = next((o for o in options if len(o) == 2), None)
    if planned is None and options:
        planned = options[0] if exact else {}
    record = dict(worker=worker, context=context, recommended=recommended, preferred=preferred,
                  pins=active, planned=planned, exact=exact, reason=reason,
                  escalated=choice.get("escalated") is True, requested=None, confirmed={})
    if planned is None:
        return {"selection": record, "hold": "required-setting"}
    record["inherit"] = [k for k in guaranteed if k not in planned]
    if context == "fixed" or not all(binds(planned, k) for k in FIELDS):
        record["fallback"] = fallback
    if context != "worker":
        return {"selection": record, context: planned}
    return {"selection": record,
            "spawn_agent": dict(task_name=worker, fork_turns="none", **planned)}


def matches(record):
    requested = record["requested"]
    if requested is None or requested != record["planned"]:
        return False
    if record.get("inherited", []) != record.get("inherit", []):
        return False
    expected = {k: record["preferred"][k] for k in record.get("inherit", [])}
    expected.update(requested)
    return all(expected.get(k) in (None, v) for k, v in record["confirmed"].items())


def observe(record, receipt):
    """Preserve the actual request separately from plans and independent confirmations."""
    if record["planned"] is None:
        raise ValueError("assignment held")
    requested = settings(receipt["requested"])
    confirmed = settings(receipt.get("confirmed", {}))
    inherited = fields(receipt.get("inherited", record.get("inherited", [])))
    if record["requested"] is not None:
        if inherited != record.get("inherited", []):
            raise ValueError("cannot replace an observation")
        if requested != record["requested"] or confirmed.keys() & record["confirmed"].keys():
            raise ValueError("cannot replace an observation")
        confirmed.update(record["confirmed"])
    record.update(requested=requested, inherited=inherited, confirmed=confirmed)
    record["mismatch"] = not matches(record)
