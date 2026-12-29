from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    inverse_betteridge_factor: float = 0.3
    dunning_kruger_factor: float = 9.5
    min_premium_amount: float = 15.0
    fixed_annual_base_cost : float = 0.0001
    fixed_annual_base_spread: float = 0.0420
    fixed_annual_fee: float = 10.4
    default_currency: str = "EUR"
    catastrophic_Mt: float = 1e4
    fixed_excahnge_rate_for_NukaCola_to_EUR: float = 5
    annual_rate_for_state_bonds: float = 0.042
    potentially_hazardous_factor : int = 2
    not_potentially_hazardous_factor : int = 1
    coverage_type : dict[int, str] = {
        1: "person",
        2: "building",
        3: "event",
    }
    coverage_type_radius_constant : dict[int, float] = {
        1: 10,
        2: 15,
        3: 45,
    }
    earth_surface: float = 510000000  # Approximate surface area of Earth in km^2
    asteroid_density: float = 3000  # Density of asteroid in kg/m^3

    model_config = {"env_prefix": "", "extra": "ignore"}


settings = Settings()