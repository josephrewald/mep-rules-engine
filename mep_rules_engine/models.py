from __future__ import annotations

from pydantic import BaseModel


class RuleSet(BaseModel):
    """Rules for one MEP system type. Used by the solver as search constraints."""

    min_diameter_mm: float
    max_diameter_mm: float
    min_fall: str | None
    max_fall: str | None
    elbow_angles_deg: list[int]
    min_leg_mm: float


class PipeConfig(BaseModel):
    """A proposed pipe configuration to be validated against a RuleSet."""

    system: str
    diameter_mm: float
    fall: str | None = None


class ValidationResult(BaseModel):
    """The outcome of validating a PipeConfig. If invalid, reason explains why."""

    valid: bool
    reason: str | None = None
