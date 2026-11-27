from datetime import date

from app.schemas.neo import EsaRiskResponse, NasaCloseApproachesResponse
from app.services import data_service_client, neo_adapter_client


async def get_esa_risk_list(
    request_id: str, force_refresh: bool = False
) -> EsaRiskResponse:
    cached = await data_service_client.get_esa_cache(request_id)

    if cached and not cached["is_stale"] and not force_refresh:
        return EsaRiskResponse(
            source="cache",
            stale=False,
            fetched_at=cached["fetched_at"],
            expires_at=cached["expires_at"],
            total=cached["total"],
            items=cached["items"],
        )

    try:
        items = await neo_adapter_client.fetch_esa_risk_list(request_id)
        saved = await data_service_client.put_esa_cache(items, request_id)
        return EsaRiskResponse(
            source="esa-api",
            stale=False,
            fetched_at=saved["fetched_at"],
            expires_at=saved["expires_at"],
            total=saved["total"],
            items=saved["items"],
        )
    except neo_adapter_client.UpstreamError:
        if cached:
            return EsaRiskResponse(
                source="cache",
                stale=True,
                fetched_at=cached["fetched_at"],
                expires_at=cached["expires_at"],
                total=cached["total"],
                items=cached["items"],
            )
        raise


async def get_nasa_close_approaches(
    start_date: date,
    end_date: date,
    request_id: str,
    force_refresh: bool = False,
) -> NasaCloseApproachesResponse:
    cached = await data_service_client.get_nasa_cache(start_date, end_date, request_id)

    if cached and not cached["is_stale"] and not force_refresh:
        return NasaCloseApproachesResponse(
            source="cache",
            stale=False,
            start_date=cached["start_date"],
            end_date=cached["end_date"],
            fetched_at=cached["fetched_at"],
            expires_at=cached["expires_at"],
            total=cached["total"],
            items=cached["items"],
        )

    try:
        items = await neo_adapter_client.fetch_nasa_close_approaches(
            start_date, end_date, request_id
        )
        saved = await data_service_client.put_nasa_cache(
            start_date, end_date, items, request_id
        )
        return NasaCloseApproachesResponse(
            source="nasa-api",
            stale=False,
            start_date=saved["start_date"],
            end_date=saved["end_date"],
            fetched_at=saved["fetched_at"],
            expires_at=saved["expires_at"],
            total=saved["total"],
            items=saved["items"],
        )
    except neo_adapter_client.RateLimitError as exc:
        if cached:
            return NasaCloseApproachesResponse(
                source="cache",
                stale=True,
                retry_after=exc.retry_after,
                start_date=cached["start_date"],
                end_date=cached["end_date"],
                fetched_at=cached["fetched_at"],
                expires_at=cached["expires_at"],
                total=cached["total"],
                items=cached["items"],
            )
        raise
    except neo_adapter_client.UpstreamError:
        if cached:
            return NasaCloseApproachesResponse(
                source="cache",
                stale=True,
                start_date=cached["start_date"],
                end_date=cached["end_date"],
                fetched_at=cached["fetched_at"],
                expires_at=cached["expires_at"],
                total=cached["total"],
                items=cached["items"],
            )
        raise