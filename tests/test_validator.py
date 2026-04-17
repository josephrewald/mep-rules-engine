import pytest

from mep_rules_engine.loader import load_rules
from mep_rules_engine.models import PipeConfig
from mep_rules_engine.validator import validate


RULES = load_rules("rules.json")


@pytest.mark.parametrize("system, diameter_mm, fall, expected_valid", [
    ("sewer",      100, "1:60",  True),
    ("sewer",      80,  "1:60",  False),   # diameter below minimum
    ("sewer",      100, "1:30",  False),   # fall too steep
    ("sewer",      100, "1:90",  False),   # fall too shallow
    ("water",      15,  None,    True),
    ("water",      8,   None,    False),   # diameter below minimum
    ("gas",        20,  None,    True),
    ("supply_air", 150, None,    True),
    ("supply_air", 100, None,    False),   # diameter below minimum
    ("unknown",    50,  None,    False),   # unknown system type
])
def test_validate(system, diameter_mm, fall, expected_valid):
    config = PipeConfig(system=system, diameter_mm=diameter_mm, fall=fall)
    result = validate(config, RULES)
    assert result.valid == expected_valid
