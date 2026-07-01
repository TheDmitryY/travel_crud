import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.middlewars.request import SyncStatusCodeMiddleware, RequestIdMiddleware
from app.core.configs.settings import settings
from app.domain.entities.response import APIResponse

app = FastAPI(
    title=settings.APP_NAME,
    description="TravelAPI",
    version="0.0.1"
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
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True
        )
