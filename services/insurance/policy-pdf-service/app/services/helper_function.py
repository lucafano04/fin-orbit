import math
asteroid_density = 3000  # kg/m^3


def _compute_megatonnes(velocity_km_s: float, diameter_m: float) -> str:
    """Impact energy in megatonnes of TNT."""
    mass_kg = (4 / 3) * math.pi * (diameter_m / 2) ** 3 * asteroid_density
    velocity_m_s = velocity_km_s * 1000
    kinetic_energy_joules = 0.5 * mass_kg * velocity_m_s ** 2

    # Convert joules to megatonnes of TNT equivalent
    megatonnes_tnt = kinetic_energy_joules / 4.184e15

    return str(megatonnes_tnt)