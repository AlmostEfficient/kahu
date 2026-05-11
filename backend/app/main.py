import os
from collections.abc import AsyncIterator

import asyncpg
from fastapi import FastAPI

from .routes.health import router as health_router
from .routes.parcels import router as parcels_router

DATABASE_URL = os.getenv("DATABASE_URL")


async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    pool = None
    if DATABASE_URL:
        pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
    app.state.db_pool = pool
    try:
        yield
    finally:
        if pool is not None:
            await pool.close()


app = FastAPI(title="Kahu API", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(parcels_router)
