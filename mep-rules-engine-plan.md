# mep-rules-engine — Module Plan

*Owner: Joseph | Status: Not started | Last updated: April 2026*

---

## Related work and community

The closest open source effort is a proposal in the IfcOpenShell/BlenderBIM
repository for a 3D orthogonal MEP pathfinder — same voxel grid + A*
architecture, same IFC output goal. As of April 2026 it is an unimplemented
proposal, not working code.

https://github.com/IfcOpenShell/IfcOpenShell/issues/6521

The modules being built here could potentially feed into that effort:

- `mep-rules-engine` — the rules concept (system type, diameter constraints,
  elbow angles) maps directly to what their optional UI describes
- `voxel-clash-map` — the grid representation would be shared infrastructure
- `pipe-route-solver` — the A* implementation could be contributed directly

Worth engaging with that community once there is working code to show.
The IfcOpenShell project is the natural home for this kind of tooling.

---

## Context — where this fits

This is the first module in a larger automated MEP pipe routing system.
The full system takes a Revit/IFC model, lets an engineer specify two
connection points, and automatically computes a valid fabrication-ready
pipe route.

This module is the simplest piece with no geometry or IFC dependencies.
Building it first is a way to establish the pattern — a clean Python
module with a defined interface, tests, and a README — before tackling
harder problems.

Full system architecture is documented separately (to be written).

---

## What this module does

Loads a set of MEP system rules from a human-readable JSON file and
answers two kinds of question:

1. **Query** — "What are the rules for a sewer pipe?" Returns a RuleSet
   the solver can use as search constraints.

2. **Validate** — "Is a 100mm uPVC sewer pipe with a 1:60 fall valid?"
   Returns a ValidationResult with a plain English reason if not.

---

## What this module does NOT do

- Does not score or rank routes (that is the solver's job)
- Does not know about 3D space or coordinates
- Does not read IFC files
- Does not enforce soft constraints like "stay near walls" — those are
  cost penalties in the solver, not hard rules here
- Does not handle Layer 2 concerns: materials mapping to part numbers,
  lagging, insulation, fabrication details — that comes later

---

## Two layers of rules — why only Layer 1 is in scope

**Layer 1 — coarse geometry (this module)**
Rules the solver needs before it can search for a valid route.
The route cannot be found without knowing these upfront.

- Minimum and maximum pipe diameter
- Allowed fall/gradient range
- Legal elbow angles (solver can only turn at angles real fittings allow)

**Layer 2 — fabrication detail (future module)**
Rules applied after the route is decided, to detail it for construction.

- Material selection
- Pressure ratings
- Lagging and insulation
- Part number mapping for BOM

---

## Why wrap the JSON in a module at all

The solver could read rules.json directly. Reasons to wrap it:

- **Catches bad data early** — if someone edits the JSON and types a
  string where a number should be, the error surfaces at load time with
  a clear message, not as a mysterious crash in the pathfinding code
- **One place to change things** — if the rules schema evolves, one
  file changes, not everywhere the solver reads JSON
- **Testable in isolation** — rules bugs are separable from solver bugs
- **Portfolio reason** — practising the pattern of a clean, publishable
  Python module with a defined interface

---

## Inputs and outputs

### Input 1 — rules.json (static, loaded once at startup)

Written by an engineer. Version controlled. Should be editable by
someone who is not a programmer.

```json
{
  "systems": {
    "water": {
      "min_diameter_mm": 15,
      "max_diameter_mm": 300,
      "min_fall": null,
      "max_fall": null,
      "elbow_angles_deg": [45, 90],
      "min_leg_mm": 100
    },
    "sewer": {
      "min_diameter_mm": 100,
      "max_diameter_mm": 600,
      "min_fall": "1:80",
      "max_fall": "1:40",
      "elbow_angles_deg": [45, 90],
      "min_leg_mm": 200
    },
    "gas": {
      "min_diameter_mm": 15,
      "max_diameter_mm": 150,
      "min_fall": null,
      "max_fall": null,
      "elbow_angles_deg": [45, 90],
      "min_leg_mm": 100
    },
    "supply_air": {
      "min_diameter_mm": 150,
      "max_diameter_mm": 1200,
      "min_fall": null,
      "max_fall": null,
      "elbow_angles_deg": [45, 90],
      "min_leg_mm": 300
    },
    "return_air": {
      "min_diameter_mm": 150,
      "max_diameter_mm": 1200,
      "min_fall": null,
      "max_fall": null,
      "elbow_angles_deg": [45, 90],
      "min_leg_mm": 300
    }
  }
}
```

### Input 2 — query (at runtime, from the solver or a validator caller)

Either a system name (for a RuleSet query) or a PipeConfig (for
validation).

### Output 1 — RuleSet

The constraints for a system type. Used by the solver as search
parameters before routing begins.

### Output 2 — ValidationResult

`{ valid: bool, reason: str | None }`

Used by the solver to check candidate segments, or by any future
caller that wants to validate a proposed pipe configuration.

---

## Illustrative command line usage

These examples are for reasoning about the module only — a CLI is
not being built in this plan. The real interface is the Python API.
The solver will call validate() directly, not via a shell command.

If a CLI is needed later for development/troubleshooting, add Typer
as a dev dependency and wrap the existing functions. Remove before
publishing if not needed in production.

Query the rules for a system:
```
$ mep-rules query --system sewer

System: sewer
Min diameter:  100mm
Max diameter:  600mm
Min fall:      1:80
Max fall:      1:40
Elbow angles:  45°, 90°
Min leg:       200mm
```

Validate a specific pipe configuration:
```
$ mep-rules validate --system sewer --diameter 100 --fall 1:60
✓ Valid

$ mep-rules validate --system sewer --diameter 80 --fall 1:60
✗ Invalid: diameter 80mm is below minimum 100mm for sewer

$ mep-rules validate --system sewer --diameter 100 --fall 1:30
✗ Invalid: fall 1:30 is steeper than maximum 1:40 for sewer

$ mep-rules validate --system unknown --diameter 100
✗ Invalid: unknown system type "unknown"
```

---

## Module structure

```
mep_rules_engine/
    __init__.py
    models.py       # Pydantic models: RuleSet, PipeConfig, ValidationResult
    loader.py       # loads and validates rules.json
    validator.py    # validates a PipeConfig against loaded rules
tests/
    test_validator.py
rules.json
README.md
pyproject.toml
```

---

## Step 1 — Data models

*Checkpoint: read models.py (~5 min)*

Claude Code creates `models.py` with three Pydantic models:

- `RuleSet` — rules for one system type (min/max diameter, fall range,
  elbow angles, min leg length between fittings)
- `PipeConfig` — the thing being validated (system type, diameter, fall)
- `ValidationResult` — output (valid bool, optional reason string)

No logic in this file. Data shapes only. Pydantic handles type
validation automatically — if a field gets the wrong type it raises
a clear error without any extra validation code needed.

**Instructions for Claude Code:**
> Create models.py in mep_rules_engine/. Three Pydantic BaseModel
> classes as described above. Use Pydantic v2. Include docstrings on
> each class explaining what it represents. No logic.

---

## Step 2 — Rules loader

*Checkpoint: read loader.py (~5 min)*

Claude Code creates `loader.py` with one public function:

```python
def load_rules(path: str) -> dict[str, RuleSet]:
    """Load rules.json and return a dict keyed by system name."""
```

- Raises a clear, human-readable error if the file is missing
- Raises a clear, human-readable error if a field has the wrong type
- Does not crash with a raw Python exception the engineer won't understand

**Instructions for Claude Code:**
> Create loader.py in mep_rules_engine/. One public function:
> load_rules(path). Reads rules.json, returns dict[str, RuleSet].
> Validate field types on load. Raise ValueError with plain English
> messages on bad input, not raw KeyError or TypeError.

---

## Step 3 — Validator

*Checkpoint: read validator.py (~5 min)*

Claude Code creates `validator.py` with one public function:

```python
def validate(config: PipeConfig, rules: dict[str, RuleSet]) -> ValidationResult:
    """Validate a pipe config against the loaded rules."""
```

Checks in order:
1. Is the system type known?
2. Is the diameter within min/max?
3. Is the fall within allowed range? (if fall is specified and system
   has fall rules)

Returns on first failure with a plain English reason.

**Instructions for Claude Code:**
> Create validator.py in mep_rules_engine/. One public function:
> validate(config, rules). Check system known, diameter in range, fall
> in range. Return on first failure. Reason strings should read like
> the CLI examples in this document — specific values, not generic
> messages.

---

## Step 4 — Tests

*Checkpoint: read test_validator.py (~5 min)*

Claude Code creates `tests/test_validator.py`. Table-style parametrize
tests readable as a spec. Each row is one scenario. No row should
require understanding the implementation to understand what it tests.

```python
@pytest.mark.parametrize("system, diameter_mm, fall, expected_valid", [
    ("sewer",      100, "1:60",  True),
    ("sewer",      80,  "1:60",  False),   # diameter too small
    ("sewer",      100, "1:30",  False),   # fall too steep
    ("sewer",      100, "1:90",  False),   # fall too shallow
    ("water",      15,  None,    True),
    ("water",      8,   None,    False),   # diameter too small
    ("gas",        20,  None,    True),
    ("supply_air", 150, None,    True),
    ("supply_air", 100, None,    False),   # diameter too small
    ("unknown",    50,  None,    False),   # unknown system
])
```

**Instructions for Claude Code:**
> Create tests/test_validator.py. Use pytest parametrize with the table
> above as a starting point — add rows if there are cases not covered.
> Load rules from the rules.json in the repo root. Each test should
> have a comment explaining why it is expected to pass or fail.

---

## Step 5 — README and packaging

*Checkpoint: read README.md (~2 min)*

Claude Code creates:

- `README.md` — one paragraph what it does, install instructions,
  minimal usage example (load rules, validate a pipe, print result)
- `pyproject.toml` — pip-installable locally with `pip install -e .`

**Instructions for Claude Code:**
> Create README.md and pyproject.toml. Package name mep-rules-engine,
> Python 3.11+, dependency: pydantic>=2.0. README should have a code
> example showing the full flow: load_rules(), build a PipeConfig,
> call validate(), print the result.

---

## Future rules to add (not in scope now)

- Material constraints (Layer 2 — wait until geometry builder exists)
- Pressure ratings (Layer 2)
- Insulation requirements (Layer 2)
- No-go zones (needs voxel map from voxel-clash-map module)
- Wall/ceiling proximity penalties (solver cost function, not this module)
- Full AS/NZS standards translation (after toy example is working)

---

## Notes and decisions

- Rules engine owns **hard constraints only** (valid/invalid). Soft
  constraints like "stay near walls" are cost penalties in the solver.
- Fall is expressed as a ratio string "1:60" — steeper fall = smaller
  second number. 1:40 is steeper than 1:80.
- rules.json must remain editable by an engineer who is not a programmer.
  Keep the schema flat and use plain English keys.
- Give each step to Claude Code independently. Do not hand the whole
  plan at once.
- Read the output at every checkpoint before proceeding to the next step.
  15 minutes is enough. If it takes longer the step was too big.
