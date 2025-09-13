
from fastapi import APIRouter, Depends, HTTPException
from typing import Any, Dict
from app.security.auth import api_key_auth
from app.infrastructure.blocks.registry import list_manifests, get_manifest, validate_params

router = APIRouter(prefix="/api/v1/blocks")

@router.get("", dependencies=[Depends(api_key_auth)])
async def list_blocks(): return list_manifests()

@router.get("/{block_type}", dependencies=[Depends(api_key_auth)])
async def get_block(block_type: str):
    m = get_manifest(block_type)
    if not m: raise HTTPException(404, "Unknown block type")
    return m

@router.post("/validate", dependencies=[Depends(api_key_auth)])
async def validate_block(payload: Dict[str, Any]):
    return validate_params(payload.get("type"), payload.get("params") or {})
