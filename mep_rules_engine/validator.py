from __future__ import annotations

from mep_rules_engine.models import PipeConfig, RuleSet, ValidationResult


def validate(config: PipeConfig, rules: dict[str, RuleSet]) -> ValidationResult:
    """Validate a pipe config against the loaded rules."""
    if config.system not in rules:
        return ValidationResult(valid=False, reason=f'unknown system type "{config.system}"')

    ruleset = rules[config.system]

    if config.diameter_mm < ruleset.min_diameter_mm:
        return ValidationResult(
            valid=False,
            reason=f"diameter {config.diameter_mm}mm is below minimum {ruleset.min_diameter_mm}mm for {config.system}",
        )

    if config.diameter_mm > ruleset.max_diameter_mm:
        return ValidationResult(
            valid=False,
            reason=f"diameter {config.diameter_mm}mm is above maximum {ruleset.max_diameter_mm}mm for {config.system}",
        )

    if config.fall is not None:
        fall = _parse_fall(config.fall)

        if ruleset.max_fall is not None and fall > _parse_fall(ruleset.max_fall):
            return ValidationResult(
                valid=False,
                reason=f"fall {config.fall} is steeper than maximum {ruleset.max_fall} for {config.system}",
            )

        if ruleset.min_fall is not None and fall < _parse_fall(ruleset.min_fall):
            return ValidationResult(
                valid=False,
                reason=f"fall {config.fall} is shallower than minimum {ruleset.min_fall} for {config.system}",
            )

    return ValidationResult(valid=True)


def _parse_fall(fall: str) -> float:
    """Convert a fall ratio string like '1:60' to a float (1/60 ≈ 0.0167).
    A steeper fall has a larger value (1:40 > 1:60 > 1:80)."""
    numerator, denominator = fall.split(":")
    return float(numerator) / float(denominator)
