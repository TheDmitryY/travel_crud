import httpx
import json
import logging
import redis.asyncio as redis
from app.core.configs.settings import settings
from typing import Optional

logger = logging.getLogger(__name__)

CACHE_TTL = 3600

redis_client = redis.from_url(settings.REDIS_URL)

async def get_artwork_details(external_id: str) -> Optional[dict]:
    cache_key = f"artwork:{external_id}"    
    try:
        cached_val = await redis_client.get(cache_key)
        if cached_val is not None:
            decoded = cached_val.decode('utf-8')
            if decoded == "null":
                logger.info(f"Redis cache hit for artwork external_id '{external_id}'")
                return None
            logger.info(f"Redis cache hit for artwork details of external_id '{external_id}'")
            return json.loads(decoded)
    except Exception as exc:
        logger.warning(f"Error accessing Redis cache for reading: {exc}")

    url = f"https://api.artic.edu/api/v1/artworks/{external_id}"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)
            if response.status_code == 200:
                data = response.json()
                try:
                    await redis_client.setex(cache_key, CACHE_TTL, json.dumps(data))
                    logger.info(f"Cached artwork details in Redis for external_id '{external_id}'")
                except Exception as exc:
                    logger.warning(f"Error saving to Redis cache: {exc}")
                return data
            elif response.status_code == 404:
                logger.info(f"Artwork with external_id '{external_id}' not found (404) at museum API.")
                try:
                    await redis_client.setex(cache_key, CACHE_TTL, "null")
                except Exception as exc:
                    logger.warning(f"Error caching 404 status in Redis: {exc}")
                return None
            else:
                logger.warning(f"Museum API returned status {response.status_code} for external_id '{external_id}'.")
                return None
    except httpx.RequestError as exc:
        logger.error(f"HTTP request error while validating artwork {external_id}: {exc}")
        return None

async def validate_artwork_exists(external_id: str) -> bool:
    details = await get_artwork_details(external_id)
    return details is not None
