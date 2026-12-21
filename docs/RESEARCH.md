# Research background and sources

## Why cities are hotter

The urban heat island (UHI) is the tendency of built-up areas to be warmer
than their rural surroundings. The classic energetic explanation (Oke, 1982)
is a surface energy-balance argument: cities replace vegetated, moist soil
with dry, impervious materials, which (1) absorb more solar radiation (low
albedo), (2) partition less energy into evaporation and more into sensible
heat and storage, (3) release stored heat at night, and (4) add anthropogenic
heat from vehicles, industry and buildings. This model implements exactly
that balance per grid cell — see `docs/MODEL.md`.

Two UHIs are commonly distinguished (Voogt & Oke, 2003): the *surface* UHI
(what a satellite or this model sees; can exceed 10 °C by day) and the
*canopy-layer air* UHI (what a thermometer at street level sees; typically a
few °C, often largest at night). **This project models surface temperature**,
so its UHI numbers are surface-UHI numbers and must not be quoted as air
temperature differences.

## Mitigation levers modelled here

- **Cool roofs / high-albedo surfaces** raise reflectivity so less solar
  energy enters the balance at all (Akbari et al.; EPA compendium).
- **Urban trees and green roofs** restore evapotranspiration (latent heat)
  and add thermal inertia, shifting energy away from sensible heating.
- **High-albedo pavement** applies the reflectivity lever to roads.
- Reviews of measured and modelled mitigation performance (Santamouris,
  2014) find city-scale air-temperature reductions typically of order
  0.5–3 °C for large programmes, with larger *surface*-temperature effects —
  consistent with the direction and rough magnitude of this model's scenario
  deltas, which are surface temperatures at 80 % coverage of eligible
  surfaces in a synthetic city.

## Sources

- Oke, T. R. (1982). The energetic basis of the urban heat island.
  *Quarterly Journal of the Royal Meteorological Society*, 108(455), 1–24.
  https://doi.org/10.1002/qj.49710845502
- Voogt, J. A., & Oke, T. R. (2003). Thermal remote sensing of urban climates.
  *Remote Sensing of Environment*, 86(3), 370–384.
  https://doi.org/10.1016/S0034-4257(03)00079-8
- Arnfield, A. J. (2003). Two decades of urban climate research: a review of
  turbulence, exchanges of energy and water, and the urban heat island.
  *International Journal of Climatology*, 23(1), 1–26.
  https://doi.org/10.1002/joc.859
- Santamouris, M. (2014). Cooling the cities — a review of reflective and
  green roof mitigation technologies to fight heat island and improve comfort
  in urban environments. *Solar Energy*, 103, 682–703.
  https://doi.org/10.1016/j.solener.2014.04.003
- U.S. Environmental Protection Agency. *Heat Island Compendium* (reducing
  urban heat islands: compendium of strategies).
  https://www.epa.gov/heatislands/heat-island-compendium
- U.S. Environmental Protection Agency. *Learn About Heat Islands*.
  https://www.epa.gov/heatislands/learn-about-heat-islands

Parameter defaults (albedo, emissivity, evapotranspiration fraction, thermal
inertia per land-cover class) are representative values within the ranges
discussed in the sources above; they are exposed in
`src/uhi/landcover.py` precisely so they can be calibrated rather than
treated as universal constants.
