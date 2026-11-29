from datetime import datetime, timezone
import math

from app.schemas.premium import EsaCoverage, EsaCoverageResponse, EsaCoverageResponseItem, NasaCoverage, NasaCoverageResponse, NasaCoverageResponseItem
from app.schemas.exceptions import PastDateError, InsuranceTypeError
from app.core.config import settings
from pydantic_settings import BaseSettings



# class Settings(BaseSettings):
#     inverse_betteridge_factor: float = 0.3
#     min_premium_amount: float = 15.0
#     fixed_annual_base_cost : float = 0.0001
#     fixed_annual_base_spread: float = 0.0420
#     fixed_annual_fee: float = 10.4
#     default_currency: str = "EUR"
#     catastrophic_Mt: float = 1e4
#     fixed_excahnge_rate_for_NukaCola_to_EUR: float = 5
#     annual_rate_for_state_bonds: float = 0.042
#     coverage_type : dict[int, str] = {
#         1: "person",
#         2: "building",
#         3: "event",
#     }
#     coverage_type_radius_constant : dict[int, float] = {
#         1: 10,
#         2: 15,
#         3: 45,
#     }
#     model_config = {"env_prefix": "", "extra": "ignore"}
    


# settings = Settings()





def _compute_megatonnes(velocity_km_s: float, diameter_m: float) -> float:
    """
    Compute the energy of an impact in megatonnes of TNT equivalent.

    Args:
        velocity_km_s (float): Velocity of the object in kilometers per second.
        diameter_m (float): Diameter of the object in meters.

    Returns:
        float: Energy of the impact in megatonnes of TNT equivalent.
    """
    mass_kg = (4 / 3) * math.pi * (diameter_m / 2) ** 3 * settings.asteroid_density  # Assuming a density of 3000 kg/m^3
    velocity_m_s = velocity_km_s * 1000
    kinetic_energy_joules = 0.5 * mass_kg * velocity_m_s ** 2

    # Convert joules to megatonnes of TNT equivalent
    megatonnes_tnt = kinetic_energy_joules / 4.184e15

    return megatonnes_tnt




def _compute_impact_probability_on_asset(impact_probability: float, megatonnes: float, coverage_type: int) -> float:
    """
    Compute the expected impact probability on an asset based on the impact probability, energy, and coverage type.

    Args:
        impact_probability (float): Probability of impact (between 0 and 1).
        megatonnes (float): Energy of the impact in megatonnes of TNT equivalent.
        coverage_type (int): Type of coverage (1: Person, 2: Building, 3: Event).

    Returns:
        float: Expected impact on the asset.
    """

    if megatonnes >= settings.catastrophic_Mt:
        return impact_probability

    damage_radius = settings.coverage_type_radius_constant[coverage_type] * (megatonnes ** (1 / 3))  # Simplified damage radius formula
    f = min(1.0, (math.pi*damage_radius**2) / settings.earth_surface)  # 51000000 = circa Earth's surface area in km^2 
    return impact_probability * f



def _compute_premium_per_object(impact_probability: float, coverage_amount: float, apply_betteridge_factor: bool = True) -> float:
    """
    Compute the insurance premium for a single object based on the impact probability and coverage amount.

    Args:
        impact_probability (float): Probability of impact (between 0 and 1).
        coverage_amount (float): Coverage amount in the policy.
        apply_betteridge_factor (bool): Whether to apply the inverse Betteridge factor.

    Returns:
        float: Calculated premium for the object.
    """
    if apply_betteridge_factor:
        impact_probability = impact_probability ** settings.inverse_betteridge_factor
        print(f"DEBUG: impact_probability after applying inverse Betteridge factor: {impact_probability}")

    premium = impact_probability * coverage_amount
    return max(premium, settings.min_premium_amount)




def compute_esa_total_premium(esa_objects: EsaCoverage) -> EsaCoverageResponse:
    """
    Compute the total insurance premium for a list of ESA risk objects.

    Args:
        esa_objects (EsaCoverage): List of ESA risk objects with their respective coverage amounts and types.

    Returns:
        EsaCoverageResponse: The response containing the total premium and the items with their calculated premiums.
    """
    EsaCoverageResponse_items = []
    total_premium = 0.0

    
    for obj in esa_objects.items:
        # print(f"DEBUG: obj={obj}")
        impact_p = 0.0
        total_coc = 0.0
        coverage_amount = obj.coverage_amount
        esa_obj = obj.object
        now = datetime.now(timezone.utc)

        if obj.insurance_type == "exact" and esa_obj.vi_max_at <= now:
            raise PastDateError(f"{esa_obj.designation}: date {esa_obj.vi_max_at} is in the past")

        if obj.insurance_type == "cum":
            start_year, end_year = map(int, esa_obj.years_range.split("-"))
            if end_year < now.year:
                raise PastDateError(f"{esa_obj.designation}: date interval {esa_obj.years_range} is in the past")



        if obj.insurance_type == "cum":
            # impact_p = esa_obj.impact_probability_cum
            # years_of_coverage_interval = int(esa_obj.years_range.split("-")[1]) - int(esa_obj.years_range.split("-")[0]) + 1
            # palermo_scale = esa_obj.palermo_scale_cum
            # years_until_impact = int(esa_obj.years_range.split("-")[0]) - datetime.now().year
            start_year, end_year = map(int, esa_obj.years_range.split("-"))
            current_year = datetime.now(timezone.utc).year
            effective_start = max(start_year, current_year)
            years_until_impact = effective_start - current_year
            years_of_coverage_interval = max(0, end_year - effective_start + 1)
            
            # using present value of annuity formula
            annual_rate = min(
                settings.fixed_annual_base_cost
                + settings.fixed_annual_base_spread * (10 ** palermo_scale),
                1.0,  # max 100% annual rate
            )
            coc = coverage_amount * annual_rate
            total_coc = coc * ((1 - (1 + settings.annual_rate_for_state_bonds) ** - years_of_coverage_interval)/settings.annual_rate_for_state_bonds) * (1 + settings.annual_rate_for_state_bonds)** - years_until_impact
            print(f"DEBUG: obj={esa_obj.designation}, impact_p={impact_p}, palermo_scale={palermo_scale}, years_of_coverage_interval={years_of_coverage_interval}, years_until_impact={years_until_impact}, coc={coc}, total_coc={total_coc}")
    
        elif obj.insurance_type == "exact":
            impact_p = esa_obj.impact_probability_max
            # years_of_coverage_interval = obj.vi_max_at.year
            palermo_scale = esa_obj.palermo_scale_max
            years_until_impact = max(0.0, (esa_obj.vi_max_at - datetime.now(timezone.utc)).days / 365.25)
            annual_rate = min(
                settings.fixed_annual_base_cost
                + settings.fixed_annual_base_spread * (10 ** palermo_scale),
                1.0,  # max 100% annual rate
            )
            coc = coverage_amount * annual_rate
            total_coc = coc/(1 + settings.annual_rate_for_state_bonds) ** years_until_impact
            print(f"DEBUG: obj={esa_obj.designation}, impact_p={impact_p}, palermo_scale={palermo_scale}, years_until_impact={years_until_impact}, coc={coc}, total_coc={total_coc}")
            
        else:
            raise InsuranceTypeError(f"Unknown insurance type: {obj.insurance_type}. Must be either 'exact' or 'cum'.")

        
        megatonnes = _compute_megatonnes(esa_obj.velocity_km_s, esa_obj.diameter_m)
        impact_probability_on_asset = _compute_impact_probability_on_asset(impact_p, megatonnes, obj.coverage_type)
        premium = _compute_premium_per_object(impact_probability_on_asset, coverage_amount)
        print(f"DEBUG: obj={esa_obj.designation}, impact_p={impact_p}, megatonnes={megatonnes}, impact_probability_on_asset={impact_probability_on_asset}, premium={premium}, total_coc={total_coc}")
        print(f"DEBUG: obj={esa_obj.designation}, impact_p={impact_p}, impact_probability_on_asset={impact_probability_on_asset}, premium={premium}, total_coc={total_coc}")
        # total_coc = 0.0
        # if obj.com:
        #     # using present value of annuity formula
        #     coc = coverage_amount * (settings.fixed_annual_base_cost + settings.fixed_annual_base_spread * 10 ** palermo_scale) 
        #     total_coc = coc * ((1 - (1 + settings.annual_rate_for_state_bonds) ** - years)/settings.annual_rate_for_state_bonds) * (1 + settings.annual_rate_for_state_bonds)** - years_until_impact
        # else:
        #     coc = coverage_amount * (settings.fixed_annual_base_cost + settings.fixed_annual_base_spread * 10 ** palermo_scale)
        #     total_coc = coc/(1 + settings.annual_rate_for_state_bonds) ** years_until_impact
        premium = round(premium + total_coc, 2)
        EsaCoverageResponse_items.append(
            EsaCoverageResponseItem(
                insurance_type=obj.insurance_type,
                coverage_amount=coverage_amount,
                coverage_type=obj.coverage_type,
                premium=premium,
                object=esa_obj
            )
        )
        total_premium += premium

    return EsaCoverageResponse(
        total_premium=round(total_premium, 2),
        items=EsaCoverageResponse_items
    )


# -- NASA Coverage Calculation ---

def _calculate_impact_probability_for_nasa_object(miss_distance_lunar: float, is_potentially_hazard: bool) -> float:
    """
    Calculate the impact probability for a NASA risk object based on its miss distance.

    Args:
        miss_distance_lunar (float): Miss distance in lunar distances.

    Returns:
        float: The impact probability.
    """
    m_pha = 0.0
    if is_potentially_hazard:
        m_pha = settings.potentially_hazardous_factor
    else:
        m_pha = settings.not_potentially_hazardous_factor
    confidence = 1e-5 * (1 + settings.dunning_kruger_factor)
    p = min (1, confidence * (1 / miss_distance_lunar**2) * m_pha)
    return p


def compute_nasa_total_premium(nasa_objects: NasaCoverage) -> NasaCoverageResponse:
    """
    Compute the total insurance premium for a list of NASA risk objects.

    Args:
        nasa_objects (NasaCoverage): List of NASA risk objects with their respective coverage amounts and types.

    Returns:
        NasaCoverageResponse: The response containing the total premium and the items with their calculated premiums.
    """
    if nasa_objects.coverage_start_date < datetime.now(timezone.utc):
        raise PastDateError(f"Coverage start date {nasa_objects.coverage_start_date} is in the past")
    if nasa_objects.coverage_end_date < nasa_objects.coverage_start_date:
        raise PastDateError(f"Coverage end date {nasa_objects.coverage_end_date} is before start date {nasa_objects.coverage_start_date}")
    total_premium = 0.0
    min_lunar_dist = float('inf')
    per_obj_p_asset: list[float] = []
    sum_p_assets = 0.0
    prob_no_claim = 1.0
    coverage_type = nasa_objects.coverage_type
    coverage_amount = nasa_objects.coverage_amount
    
    for obj in nasa_objects.items:
        nasa_obj = obj.object
        
        min_lunar_dist = min(min_lunar_dist, nasa_obj.miss_distance_lunar)
        impact_p = _calculate_impact_probability_for_nasa_object(nasa_obj.miss_distance_lunar, is_potentially_hazard=nasa_obj.is_potentially_hazardous)
        megatonnes = _compute_megatonnes(nasa_obj.relative_velocity_km_s, nasa_obj.estimated_diameter_m_max)
        impact_probability_on_asset = _compute_impact_probability_on_asset(impact_p, megatonnes, coverage_type)
        # adding p for each object
        per_obj_p_asset.append(impact_probability_on_asset)
        sum_p_assets += impact_probability_on_asset
        prob_no_claim *= (1.0 - min(1.0, impact_probability_on_asset))


    p_total_real = 1.0 - prob_no_claim
    coverage_amount = nasa_objects.coverage_amount
    total_premium = _compute_premium_per_object(p_total_real, coverage_amount)

    # Discount for early purchase of insurance (if the earliest approach is far in the future
    now = datetime.now(timezone.utc)
    earliest_approach = min(item.object.close_approach_at for item in nasa_objects.items)
    years_until = max(0.0, (earliest_approach - now).total_seconds() / (365.25 * 86400))
    discount_factor = (1.0 + settings.annual_rate_for_state_bonds) ** (-years_until)

    coc = (
        coverage_amount
        * (
            settings.fixed_annual_base_cost
            + settings.fixed_annual_base_spread / ((1.0 + min_lunar_dist) ** 2)
        )
        * (max(1.0, nasa_objects.duration_days) / 365.25)
        * discount_factor
    )

    total_total_premium = (total_premium + coc)


    response_items = []
    for obj, p_asset in zip(nasa_objects.items, per_obj_p_asset):
        weight = (p_asset / sum_p_assets) if sum_p_assets > 0 else (1.0 / len(nasa_objects.items))
        item_premium = round(total_total_premium * weight, 2)

        response_items.append(
            NasaCoverageResponseItem(
                insurance_type=obj.insurance_type,
                premium=item_premium,
                object=obj.object,
            )
        )

    total_premium = round(total_total_premium, 2)

    return NasaCoverageResponse(
        total_premium=total_premium,
        coverage_amount=nasa_objects.coverage_amount,
        coverage_type=nasa_objects.coverage_type,
        duration_days=nasa_objects.duration_days,
        items=response_items
    )















class EsaInsuranceObject:
    def __init__(self, designation: str, name: str, diameter_m: float, diameter_estimated: bool,
                 vi_max_at: datetime, impact_probability_max: float, palermo_scale_max: float,
                 torino_scale: int, velocity_km_s: float, years_range: str,
                 impact_probability_cum: float, palermo_scale_cum: float,
                 insurnce_type: str, coverage_amount: float, coverage_type: int):
        self.designation = designation
        self.name = name
        self.diameter_m = diameter_m
        self.diameter_estimated = diameter_estimated
        self.vi_max_at = datetime.fromisoformat(vi_max_at)
        self.impact_probability_max = impact_probability_max
        self.palermo_scale_max = palermo_scale_max
        self.torino_scale = torino_scale
        self.velocity_km_s = velocity_km_s
        self.years_range = years_range
        self.impact_probability_cum = impact_probability_cum
        self.palermo_scale_cum = palermo_scale_cum
        self.insurnce_type = insurnce_type
        self.coverage_amount = coverage_amount
        self.coverage_type = coverage_type



if __name__ == "__main__":
    # Example usage
    esa_objects = [
        {
            "designation": "2008JL3",
            "name": None,
            "diameter_m": 30,
            "diameter_estimated": True,
            "vi_max_at": "2027-05-01T09:05:00Z",
            "impact_probability_max": 0.000166,
            "palermo_scale_max": -2.1,
            "torino_scale": 0,
            "velocity_km_s": 14.01,
            "years_range": "2027-2126",
            "impact_probability_cum": 0.000184,
            "palermo_scale_cum": -2.1,
            "insurnce_type": "cum",
            "coverage_amount": 1000000,
            "coverage_type": 1
        },
        {
            "designation": "2023VD3",
            "name": None,
            "diameter_m": 14,
            "diameter_estimated": True,
            "vi_max_at": "2034-11-08T17:08:00Z",
            "impact_probability_max": 0.00235,
            "palermo_scale_max": -2.61,
            "torino_scale": 0,
            "velocity_km_s": 21.01,
            "years_range": "2034-2039",
            "impact_probability_cum": 0.00235,
            "palermo_scale_cum": -2.61,
            "insurnce_type": "exact",
            "coverage_amount": 10000,
            "coverage_type": 3
        }
    ]

    esa_objects = [EsaInsuranceObject(**obj) for obj in esa_objects]

    total_premium = compute_esa_total_premium(esa_objects)
    print(total_premium)