# mep-rules-engine


Loads MEP system rules from a JSON file and validates pipe configurations against them. First module in a larger automated pipe routing system.

## Install

> **Work in progress.** This module is being developed as part of a larger automated MEP pipe routing system and is not yet published to PyPI.

```bash
pip install -e .
```

## Usage

```python
from mep_rules_engine.loader import load_rules
from mep_rules_engine.models import PipeConfig
from mep_rules_engine.validator import validate

rules = load_rules("rules.json")

config = PipeConfig(system="sewer", diameter_mm=100, fall="1:60")
result = validate(config, rules)

print(result.valid)   # True
print(result.reason)  # None
```

If the config is invalid, `result.reason` contains a plain English explanation:

```python
config = PipeConfig(system="sewer", diameter_mm=80, fall="1:60")
result = validate(config, rules)

print(result.valid)   # False
print(result.reason)  # diameter 80.0mm is below minimum 100.0mm for sewer
```
