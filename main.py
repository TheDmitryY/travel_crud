from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.middlewars.request import SyncStatusCodeMiddleware, RequestIdMiddleware
from app.core.configs.settings import settings
from app.domain.entities.response import APIResponse
from app.api.v1 import router as v1_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.infrastructure.database.session import Base, engine
    from app.infrastructure.database.models.users import User
    from app.infrastructure.database.models.project import Project
    from app.infrastructure.database.models.place import Place
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description="TravelAPI",
    version="0.0.1",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(SyncStatusCodeMiddleware)
app.add_middleware(RequestIdMiddleware)

app.include_router(v1_router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health_check(request: Request):
    request_id = getattr(
        request.state,
        "request_id",
        "not-found"
    )

    return APIResponse.success_response(
        data="API alive",
        status_code=200,
        request_id=request_id
        )

if __name__ == "__main__":
    port = settings.API_PORT
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True
        )
