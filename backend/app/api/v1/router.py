from fastapi import APIRouter

from app.api.v1.routes import admin, antifraud, auth, events, health, participants, payments, uploads, users, votes

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(antifraud.router, tags=["antifraud"])
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(users.router, tags=["users"])
api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(participants.router, tags=["participants"])
api_router.include_router(payments.router, tags=["payments"])
api_router.include_router(uploads.router, tags=["uploads"])
api_router.include_router(votes.router, tags=["votes"])
api_router.include_router(admin.router, tags=["admin"])
