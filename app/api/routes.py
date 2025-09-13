
from fastapi import APIRouter
from app.api.workflows import router as workflows_router
from app.api.executions import router as executions_router
from app.api.blocks import router as blocks_router
from app.api.blocks_registry import router as blocks_registry_router
from app.api.health import router as health_router
from app.telemetry import router as metrics_router

router = APIRouter()
router.include_router(health_router)
router.include_router(workflows_router)
router.include_router(executions_router)
router.include_router(blocks_router)
router.include_router(blocks_registry_router)
router.include_router(metrics_router)
