from fastapi import FastAPI

from app.core.config import settings
from app.modules.users.router import auth_router, users_router

app = FastAPI(title=settings.app_name)
app.include_router(auth_router)
app.include_router(users_router)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
