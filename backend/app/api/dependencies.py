from fastapi import Depends, Header, HTTPException, Request, status
from redis.asyncio import Redis

from app.core.redis import get_redis


def rate_limit(limit: int, window: int, scope: str):
    async def _check_rate_limit(request: Request, redis: Redis = Depends(get_redis)):
        client_ip = request.client.host if request.client else "unknown"
        key = f"ratelimit:{scope}:{client_ip}"
        count = await redis.incr(key)

        if count == 1:
            await redis.expire(key, window)
        if count > limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Muitas requisições. Tente novamente em instantes.",
            )

    return _check_rate_limit


def idempotency_guard(scope: str, ttl: int = 30):
    async def _check_idempotency(
        court_id: int,
        redis: Redis = Depends(get_redis),
        idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    ):
        if idempotency_key:
            key = f"idempotency:{scope}:{court_id}:{idempotency_key}"
            locked = await redis.set(key, "PROCESSING", nx=True, ex=ttl)
            if not locked:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"{scope.capitalize()} já está sendo processado "
                    "ou já foi registrado com esta Idempotency-Key.",
                )

    return _check_idempotency
