from datetime import date, datetime, timezone
from enum import Enum
from typing import Annotated, Literal, Optional, Union
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, computed_field, model_validator


# ----- ESA Coverage Request -----

class EsaRiskObject(BaseModel):
    designation: str = Field(examples=["65803"])
    name: Optional[str] = Field(default=None, examples=["Didymos"])
    diameter_m: Optional[float] = Field(default=None, examples=[1100.0])
    diameter_estimated: bool = Field(examples=[True])
    vi_max_at: datetime = Field(examples=["1988-10-30T06:42:12Z"])
    impact_probability_max: float = Field(ge=0.0, le=1.0, examples=[0.28064212])
    palermo_scale_max: Optional[float] = Field(default=None, examples=[+6.79])
    torino_scale: Optional[int] = Field(default=None, examples=[10])
    velocity_km_s: Optional[float] = Field(default=None, examples=[9.911])
    years_range: str = Field(examples=["1984-2077"])
    impact_probability_cum: float = Field(ge=0.0, le=1.0, examples=[0.7003451])
    palermo_scale_cum: Optional[float] = Field(default=None, examples=[+7.69])


class EsaCoverageItem(BaseModel):
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    object: EsaRiskObject


class EsaCoverage(BaseModel):
    items: list[EsaCoverageItem] = Field(min_length=1)


# ----- NASA Coverage Request -----

class NasaCloseApproachObject(BaseModel):
    neo_id: str = Field(examples=["2101955"])
    name: str = Field(examples=["101955 Bennu (1999 RQ36)"])
    is_potentially_hazardous: bool = Field(examples=[True])
    estimated_diameter_m_min: Optional[float] = Field(default=None, examples=[241.30])
    estimated_diameter_m_max: Optional[float] = Field(default=None, examples=[539.56])
    close_approach_at: datetime = Field(examples=["2049-03-07T19:37:00Z"])
    miss_distance_km: Optional[float] = Field(default=None, examples=[27370848.64])
    miss_distance_lunar: Optional[float] = Field(default=None, examples=[71.17])
    relative_velocity_km_s: Optional[float] = Field(default=None, examples=[4.47])
    orbiting_body: str = Field(default="Earth", examples=["Earth"])


class NasaCoverageItem(BaseModel):
    insurance_type: Literal["range"]
    object: NasaCloseApproachObject


class NasaCoverage(BaseModel):
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    coverage_start_date: datetime = Field(description="Start date of the insurance coverage")
    coverage_end_date: datetime = Field(description="End date of the insurance coverage")
    duration_days: int = Field(gt=0, le=7, description="Duration of the insurance coverage in days. Maximum 7 days.")
    items: list[NasaCoverageItem] = Field(min_length=1)



# ------ ESA Coverage Response after calculation of the premium -----

class EsaCoverageResponseItem(BaseModel):
    insurance_type: Literal["exact", "cum"]
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    premium: float = Field()
    object: EsaRiskObject
    

class EsaCoverageResponse(BaseModel):
    total_premium: float
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    items: list[EsaCoverageResponseItem] = Field(min_length=1)



# ------ NASA Coverage Response after calculation of the premium -----

class NasaCoverageResponseItem(BaseModel):
    insurance_type: Literal["range"]
    # coverage_amount: float = Field(gt=0, le=55_000_000)
    # coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    premium: float = Field()
    object: NasaCloseApproachObject


class NasaCoverageResponse(BaseModel):
    total_premium: float
    coverage_amount: float = Field(gt=0, le=55_000_000)
    coverage_type: int = Field(gt=0, le=3, description="Different coverage (1: Person, 2: Building, 3: Event)")
    coverage_start_date: date = Field(description="Start date of the insurance coverage")
    coverage_end_date: date = Field(description="End date of the insurance coverage")
    duration_days: int = Field(gt=0, le=7, description="Duration of the insurance coverage in days. Maximum 7 days.")
    items: list[NasaCoverageResponseItem] = Field(min_length=1)