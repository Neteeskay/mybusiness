from fastapi import APIRouter

from app.db.session import check_database_connection

router = APIRouter()


@router.get("/health")
async def api_health_check() -> dict[str, str]:
    await check_database_connection()
    return {"status": "ok", "database": "ok"}
