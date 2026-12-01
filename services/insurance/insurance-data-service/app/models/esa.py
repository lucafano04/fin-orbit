from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EsaCacheMetadata(Base):
    __tablename__ = "esa_cache_metadata"

    source: Mapped[str] = mapped_column(primary_key=True, default="esa_risk")
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    total: Mapped[int] = mapped_column(Integer, nullable=False)


class EsaRiskObjectModel(Base):
    __tablename__ = "esa_risk_objects"

    designation: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(nullable=True)
    diameter_m: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    diameter_estimated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    vi_max_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    impact_probability_max: Mapped[float] = mapped_column(Float, nullable=False)
    palermo_scale_max: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    torino_scale: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    velocity_km_s: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    years_range: Mapped[str] = mapped_column(String(32), nullable=False)
    impact_probability_cum: Mapped[float] = mapped_column(Float, nullable=False)
    palermo_scale_cum: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False, index=True
    )