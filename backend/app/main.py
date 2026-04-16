from contextlib import asynccontextmanager
import asyncio
import json
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.db.session import check_database_connection
from app.db.redis import get_redis
from app.services.free_vote_grant_service import daily_free_vote_loop
from app.services.realtime_service import RealtimeService
from app.websocket import manager
from app.websocket.manager import channel_event, channel_leaderboard, channel_participant


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    await check_database_connection()
    realtime = RealtimeService()
    app.state.realtime = realtime
    app.state.redis = get_redis()
    app.state.pubsub_task = asyncio.create_task(_pubsub_loop(app))
    app.state.free_vote_grant_task = asyncio.create_task(daily_free_vote_loop())
    yield
    if app.state.pubsub_task:
        app.state.pubsub_task.cancel()
    if app.state.free_vote_grant_task:
        app.state.free_vote_grant_task.cancel()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url="/docs" if settings.ENABLE_DOCS else None,
    redoc_url="/redoc" if settings.ENABLE_DOCS else None,
    openapi_url="/openapi.json" if settings.ENABLE_DOCS else None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_PREFIX)

Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.middleware("http")
async def request_id_middleware(request: Request, call_next) -> Response:
    request_id = request.headers.get("X-Request-Id") or str(uuid4())
    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    return response


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next) -> Response:
    redis = get_redis()
    ip_address = request.client.host if request.client else "unknown"
    bucket = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    key = f"rl:ip:{ip_address}:{request.url.path}:{bucket}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, settings.RATE_LIMIT_WINDOW_SECONDS)
    if count > settings.RATE_LIMIT_MAX_REQUESTS:
        return JSONResponse(status_code=429, content={"detail": "rate_limited"})
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.PROJECT_NAME}


@app.websocket("/ws/events/{event_id}")
async def websocket_event(websocket: WebSocket, event_id: str):
    channel = channel_event(event_id)
    await manager.connect(channel, websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        pass
    finally:
        manager.disconnect(channel, websocket)


@app.websocket("/ws/leaderboard/{event_id}")
async def websocket_leaderboard(websocket: WebSocket, event_id: str):
    channel = channel_leaderboard(event_id)
    await manager.connect(channel, websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        pass
    finally:
        manager.disconnect(channel, websocket)


@app.websocket("/ws/participants/{participant_id}")
async def websocket_participant(websocket: WebSocket, participant_id: str):
    channel = channel_participant(participant_id)
    await manager.connect(channel, websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        pass
    finally:
        manager.disconnect(channel, websocket)
async def _pubsub_loop(app: FastAPI) -> None:
    redis = app.state.redis
    pubsub = redis.pubsub()
    channels = ["event:*", "participant:*", "leaderboard:*"]
    await pubsub.psubscribe(*channels)
    try:
        async for message in pubsub.listen():
            if message.get("type") != "pmessage":
                continue
            channel = message.get("channel")
            data = message.get("data")
            if not channel or not data:
                continue
            if isinstance(channel, bytes):
                channel = channel.decode("utf-8")
            if isinstance(data, bytes):
                data = data.decode("utf-8")
            try:
                payload = json.loads(data)
            except Exception:
                continue
            await manager.broadcast(channel, payload)
    finally:
        await pubsub.close()
