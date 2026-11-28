from datetime import datetime, timezone
from typing import Optional

import httpx2 as httpx

from app.core.config import ESA_RISK_LIST_URL, UPSTREAM_TIMEOUT_SECONDS
from app.schemas.neo import RiskObject


class UpstreamError(Exception):
    pass


def _parse_float(value: str) -> Optional[float]:
    v = value.strip()
    try:
        return float(v)
    except ValueError:
        return None


def _parse_int(value: str) -> Optional[int]:
    v = value.strip()
    try:
        return int(v)
    except ValueError:
        return None


def _parse_utc_datetime(value: str, fmt: str) -> datetime:
    return datetime.strptime(value.strip(), fmt).replace(tzinfo=timezone.utc)


def parse_esa_risk_list(raw_text: str) -> tuple[datetime, list[RiskObject]]:
    lines = [line for line in raw_text.splitlines() if line.strip()]
    if len(lines) < 4:
        raise UpstreamError("Unexpected ESA risk list format (too few lines)")

    # Row 0: "Last Update: 2026-03-05 17:37 UTC"
    as_of = datetime.now(timezone.utc)
    if lines[0].startswith("Last Update:"):
        raw_ts = lines[0].replace("Last Update:", "").replace("UTC", "").strip()
        try:
            as_of = _parse_utc_datetime(raw_ts, "%Y-%m-%d %H:%M")
        except ValueError:
            pass

    objects: list[RiskObject] = []
    # Line 0: update timestamp. Lines 1-3: headers. Lines 4+: data.
    data_lines = [l for l in lines[4:] if '|' in l]
    for line in data_lines:
        cols = [c.strip() for c in line.split("|")]
        # print(f"DEBUG: cols={cols}")
        if len(cols) < 11:
            continue

        # Column 0: "2023VD3" or "101955 Bennu"
        obj_parts = cols[0].split()
        if not obj_parts:
            continue
        designation = obj_parts[0]
        name = " ".join(obj_parts[1:]) if len(obj_parts) > 1 else None

        try:
            vi_max_at = _parse_utc_datetime(cols[3], "%Y-%m-%d %H:%M")
            ip_max = float(cols[4])
            ip_cum = float(cols[9])
        except ValueError:
            continue

        objects.append(
            RiskObject(
                designation=designation,
                name=name,
                diameter_m=_parse_float(cols[1]),
                diameter_estimated=(cols[2] == "*"),
                vi_max_at=vi_max_at,
                impact_probability_max=ip_max,
                palermo_scale_max=_parse_float(cols[5]),
                torino_scale=_parse_int(cols[6]),
                velocity_km_s=_parse_float(cols[7]),
                years_range=cols[8],
                impact_probability_cum=ip_cum,
                palermo_scale_cum=_parse_float(cols[10]),
            )
        )

    return as_of, objects


async def fetch_esa_risk_list() -> tuple[datetime, list[RiskObject]]:
    try:
        async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT_SECONDS) as client:
            resp = await client.get(ESA_RISK_LIST_URL)
            resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise UpstreamError(f"ESA NEOCC unreachable or returned error: {exc}") from exc

    return parse_esa_risk_list(resp.text)