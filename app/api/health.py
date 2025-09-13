
from fastapi import APIRouter
router = APIRouter()

@router.get("/health")
async def health(): 
    return {"status":"ok"}

@router.get("/api/v1/healthz")
async def healthz(): 
    return {"status":"ok"}
