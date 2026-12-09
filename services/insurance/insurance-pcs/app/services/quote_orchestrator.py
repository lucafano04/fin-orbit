import asyncio
from app.schemas.quote import EsaQuoteRequest, RangeQuoteRequest, RangeCoverageResponse, QuoteCreate, QuoteResponse
from app.services import neo_orchestrator, premium_client, data_service_client



class AsteroidNotFoundError(Exception):
    def __init__(self, missing: list[str]):
        self.missing = missing
        super().__init__(f"ESA asteroids not found: {', '.join(missing)}")


class QuoteNotFoundError(Exception):
    def __init__(self, quote_id: str):
        self.quote_id = quote_id
        super().__init__(f"Quote {quote_id} not found")




async def create_range_quote(body: RangeQuoteRequest, request_id: str, user_id: str | None = None) -> QuoteResponse:
    duration_days = (body.end_date - body.start_date).days + 1

    # 1. Recupera NASA e ESA nel range in parallelo
    print(f"Fetching NASA and ESA data for range {body.start_date} to {body.end_date}")
    nasa_resp, esa_resp = await asyncio.gather(
        neo_orchestrator.get_nasa_close_approaches(
            request_id=request_id,
            start_date=body.start_date,
            end_date=body.end_date,
        ),
        neo_orchestrator.get_esa_risk_list(
            request_id=request_id,
            start_date=body.start_date,
            end_date=body.end_date,
        ),
    )

    # 2. Prepara payload NASA (con deduplica)
    seen: set[tuple] = set()
    nasa_items = []
    for obj in nasa_resp.items:
        key = (obj.close_approach_at, round(obj.miss_distance_km or 0.0, 0))
        if key not in seen:
            seen.add(key)
            nasa_items.append(
                            {
                                "insurance_type": "range",
                                "object": obj.model_dump(mode="json"),
                            }
                        )

    nasa_payload = {
        "coverage_amount": body.coverage_amount,
        "coverage_type": body.coverage_type,
        "coverage_start_date": body.start_date.isoformat(),
        "coverage_end_date": body.end_date.isoformat(),
        "duration_days": duration_days,
        "items": nasa_items,
    }


    # 3. Chiama premium-service (NASA sempre; ESA solo se ci sono impatti nel range)
    if esa_resp.items:
        esa_payload = {
            "items": [
                {
                    "insurance_type": "exact",
                    "coverage_amount": body.coverage_amount,
                    "coverage_type": body.coverage_type,
                    "object": obj.model_dump(mode="json"),
                }
                for obj in esa_resp.items
            ]
        }
        print(f"ESA response: {esa_resp}")
        print(f"ESA payload: {esa_payload}")
        nasa_quote, esa_quote = await asyncio.gather(
            premium_client.calculate_nasa(nasa_payload, request_id=request_id),
            premium_client.calculate_esa(esa_payload, request_id=request_id),
        )
    else:
        nasa_quote = await premium_client.calculate_nasa(nasa_payload, request_id=request_id)
        esa_quote = None

    # 4. Combina i risultati
    total_premium = round(
        nasa_quote["total_premium"] + (esa_quote["total_premium"] if esa_quote else 0.0),
        2,
    )

    # send the quote to the data service for storage+
    quote_create = QuoteCreate(
        quote_type="range",
        total_premium=total_premium,
        user_id=user_id,
        coverage=RangeCoverageResponse(
            total_premium=total_premium,
            coverage_amount=body.coverage_amount,
            coverage_type=body.coverage_type,
            coverage_start_date=body.start_date,
            coverage_end_date=body.end_date,
            duration_days=duration_days,
            insured_subject=body.insured_subject,
            nasa_items=nasa_quote["items"] if nasa_quote else [],
            esa_items=esa_quote["items"] if esa_quote else [],
        ),
        ttl_minutes=30,
    )
    return await data_service_client.save_quote(quote_create, request_id=request_id)



async def create_esa_quote(body: EsaQuoteRequest, request_id: str, user_id: str | None = None) -> QuoteResponse:
    designations = list({item.designation for item in body.items})

    # 1. Recupera solo gli asteroidi richiesti (Cache-Aside + Stale-If-Error)
    esa_resp = await neo_orchestrator.get_esa_risk_list(
        request_id=request_id, designations=designations
    )
    by_desig = {obj.designation: obj for obj in esa_resp.items}

    # 2. Verifica che esistano tutti
    print(f"ESA response: {esa_resp}")
    print(f"ESA items by designation: {by_desig}")
    missing = [d for d in designations if d not in by_desig]
    print(f"Missing ESA designations: {missing}")
    if missing:
        raise AsteroidNotFoundError(missing)

    # 3. Costruisce il payload per premium-service
    payload = {
        "items": [
            {
                "insurance_type": item.insurance_type,
                "coverage_amount": item.coverage_amount,
                "coverage_type": item.coverage_type,
                "object": by_desig[item.designation].model_dump(mode="json"),
            }
            for item in body.items
        ]
    }
    esa_cov_resp = await premium_client.calculate_esa(payload, request_id=request_id)
    for item_resp, item_req in zip(esa_cov_resp.get("items", []), body.items):
        item_resp["insured_subject"] = item_req.insured_subject.model_dump(mode="json")
    qoute_create = QuoteCreate(
        quote_type="esa",
        total_premium=esa_cov_resp["total_premium"],
        user_id=user_id,
        coverage=esa_cov_resp,
        ttl_minutes=30,
    )
    return await data_service_client.save_quote(qoute_create, request_id=request_id)


async def get_quote(quote_id: str, request_id: str, user_id: str | None = None) -> QuoteResponse:
    quote = await data_service_client.get_quote(quote_id, request_id=request_id, user_id=user_id)
    if quote is None:
        raise QuoteNotFoundError(quote_id)

    quote_user_id = quote.get("user_id")
    if quote_user_id is not None and (user_id is None or str(quote_user_id) != str(user_id)):
        raise QuoteNotFoundError(quote_id)

    return quote


async def list_quotes(user_id: str, request_id: str) -> list[QuoteResponse]:
    return await data_service_client.list_quotes(user_id=user_id, request_id=request_id)