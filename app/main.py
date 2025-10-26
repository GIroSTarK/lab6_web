from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .db import close_mongo, init_mongo
from .routers.cars import router as cars_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_mongo(app)
    try:
        yield
    finally:
        await close_mongo(app)


settings = get_settings()
app = FastAPI(title="Cars API", lifespan=lifespan)

cors_origins = settings.get_cors_origins()
allow_credentials = not (len(cors_origins) == 1 and cors_origins[0] == "*")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cars_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
