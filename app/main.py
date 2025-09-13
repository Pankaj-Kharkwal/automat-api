
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as core_router
from app.logging import setup_logging, logger
from app.di.container import container

setup_logging("INFO")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing block registry...")
    try:
        await container.init_block_registry()
        logger.info("Block registry initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize block registry: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")

app = FastAPI(title="Pankh API v4", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    resp = await call_next(request)
    logger.info("http.request", path=request.url.path, method=request.method, status=resp.status_code)
    return resp

app.include_router(core_router)
