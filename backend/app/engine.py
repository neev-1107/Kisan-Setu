"""Transparent eligibility engine: pure Python, no DB, no AI guessing.
Each rule is evaluated to met / not_met / unclear (unclear = fact unknown)."""
from dataclasses import dataclass

MET, NOT_MET, UNCLEAR = "met", "not_met", "unclear"
OPS = {
    "eq": lambda a, b: a == b,
    "neq": lambda a, b: a != b,
    "lte": lambda a, b: a <= b,
    "gte": lambda a, b: a >= b,
    "in": lambda a, b: a in b,
}

@dataclass(frozen=True)
class Rule:
    field: str
    op: str
    value: object
    label: dict  # {"en": ..., "hi": ..., "pa": ...}

def eval_rule(rule: Rule, profile: dict) -> str:
    if rule.op not in OPS:
        raise ValueError(f"Unknown operator: {rule.op}")
    actual = profile.get(rule.field)
    if actual is None:
        return UNCLEAR
    return MET if OPS[rule.op](actual, rule.value) else NOT_MET

def evaluate(rules: list[Rule], profile: dict):
    """Returns (verdict, [(rule, state)]). verdict: likely | maybe | unlikely."""
    results = [(r, eval_rule(r, profile)) for r in rules]
    states = {s for _, s in results}
    if NOT_MET in states:
        verdict = "unlikely"
    elif UNCLEAR in states or not rules:
        verdict = "maybe"
    else:
        verdict = "likely"
    return verdict, results
