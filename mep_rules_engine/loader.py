from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from mep_rules_engine.models import RuleSet


def load_rules(path: str) -> dict[str, RuleSet]:
    """Load rules.json and return a dict keyed by system name."""
    data = _read_json(path)
    if "systems" not in data:
        raise ValueError("Rules file is missing required 'systems' key")
    return {
        name: _parse_ruleset(name, fields)
        for name, fields in data["systems"].items()
    }


def _read_json(path: str) -> dict:
    rules_path = Path(path)
    if not rules_path.exists():
        raise ValueError(f"Rules file not found: {path}")
    with rules_path.open() as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Rules file is not valid JSON: {e}") from e


def _parse_ruleset(system_name: str, fields: dict) -> RuleSet:
    try:
        return RuleSet(**fields)
    except ValidationError as e:
        raise ValueError(f"Invalid rules for system '{system_name}': {e}") from e
