"""Land-cover classes and their surface-energy-balance parameters.

Parameter values are representative literature-range values for a first-order
model (see docs/RESEARCH.md). They are deliberately exposed and editable so a
user can calibrate them for a real city instead of trusting defaults blindly.
"""
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class SurfaceParams:
    """Surface properties of one land-cover class.

    Attributes:
        name: Class name.
        albedo: Shortwave reflectivity, 0..1 (dimensionless).
        emissivity: Longwave emissivity, 0..1 (dimensionless).
        et_fraction: Fraction of positive net radiation partitioned to
            latent heat (evapotranspiration), 0..1.
        heat_capacity: Effective areal heat capacity of the surface layer,
            J m-2 K-1. Larger values = more thermal inertia = smaller and
            later diurnal temperature swing.
        convective_coeff: Bulk sensible-heat transfer coefficient,
            W m-2 K-1 (higher for rougher / more turbulent surfaces).
        anthropogenic_peak: Peak anthropogenic heat flux, W m-2, scaled by a
            diurnal activity profile during simulation.
    """

    name: str
    albedo: float
    emissivity: float
    et_fraction: float
    heat_capacity: float
    convective_coeff: float
    anthropogenic_peak: float = 0.0

    def __post_init__(self) -> None:
        for field_name in ("albedo", "emissivity", "et_fraction"):
            value = getattr(self, field_name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{field_name} must be in [0, 1], got {value}")
        if self.heat_capacity <= 0:
            raise ValueError("heat_capacity must be positive")
        if self.convective_coeff < 0:
            raise ValueError("convective_coeff must be non-negative")
        if self.anthropogenic_peak < 0:
            raise ValueError("anthropogenic_peak must be non-negative")

    def with_changes(self, **changes) -> "SurfaceParams":
        """Return a copy with selected fields changed (validated)."""
        # Clamp the bounded fractions so scenario transforms can simply add
        # deltas without every caller re-implementing the clamping.
        for key in ("albedo", "emissivity", "et_fraction"):
            if key in changes:
                changes[key] = min(1.0, max(0.0, float(changes[key])))
        return replace(self, **changes)


# Representative defaults. Rationale per class is documented in docs/MODEL.md.
LAND_COVER: dict[str, SurfaceParams] = {
    "water": SurfaceParams(
        name="water", albedo=0.06, emissivity=0.97, et_fraction=0.85,
        heat_capacity=4_200_000.0, convective_coeff=12.0, anthropogenic_peak=0.0,
    ),
    "park": SurfaceParams(
        name="park", albedo=0.20, emissivity=0.97, et_fraction=0.65,
        heat_capacity=900_000.0, convective_coeff=14.0, anthropogenic_peak=2.0,
    ),
    "residential": SurfaceParams(
        name="residential", albedo=0.22, emissivity=0.94, et_fraction=0.25,
        heat_capacity=700_000.0, convective_coeff=16.0, anthropogenic_peak=15.0,
    ),
    "commercial": SurfaceParams(
        name="commercial", albedo=0.18, emissivity=0.93, et_fraction=0.10,
        heat_capacity=900_000.0, convective_coeff=18.0, anthropogenic_peak=45.0,
    ),
    "industrial": SurfaceParams(
        name="industrial", albedo=0.16, emissivity=0.92, et_fraction=0.05,
        heat_capacity=1_000_000.0, convective_coeff=17.0, anthropogenic_peak=60.0,
    ),
    "road": SurfaceParams(
        name="road", albedo=0.10, emissivity=0.95, et_fraction=0.02,
        heat_capacity=800_000.0, convective_coeff=15.0, anthropogenic_peak=20.0,
    ),
}

CLASS_NAMES: list[str] = list(LAND_COVER.keys())

# Rural reference: vegetated land outside the city, used for UHI intensity.
RURAL_REFERENCE = SurfaceParams(
    name="rural", albedo=0.23, emissivity=0.98, et_fraction=0.70,
    heat_capacity=1_100_000.0, convective_coeff=13.0, anthropogenic_peak=0.0,
)


def default_params() -> dict[str, SurfaceParams]:
    """Return a fresh copy of the default parameter table."""
    return dict(LAND_COVER)


def get_params(name: str) -> SurfaceParams:
    if name == "rural":
        return RURAL_REFERENCE
    try:
        return LAND_COVER[name]
    except KeyError:
        raise KeyError(f"unknown land-cover class: {name!r}; known: {CLASS_NAMES}") from None
