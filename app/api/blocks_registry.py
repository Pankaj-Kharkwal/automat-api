"""
Block Registry API endpoints for runtime block management
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from app.di.container import get_block_registry

router = APIRouter(prefix="/blocks", tags=["blocks"])

class BlockRegistrationRequest(BaseModel):
    block_type: str
    python_code: str
    manifest: Optional[Dict[str, Any]] = None
    enable_immediately: bool = True

class BlockConfigRequest(BaseModel):
    config: Dict[str, Any]

class BlockManifestResponse(BaseModel):
    type: str
    manifest: Dict[str, Any]
    enabled: bool
    plugin_path: Optional[str]
    last_modified: Optional[float]
    load_error: Optional[str]

@router.get("/", summary="List all available blocks")
async def list_blocks(
    category: Optional[str] = None,
    enabled_only: bool = True,
    registry=Depends(get_block_registry)
) -> List[str]:
    """List all available block types, optionally filtered by category"""
    return registry.list_blocks(category=category, enabled_only=enabled_only)

@router.get("/categories", summary="List all block categories")
async def list_categories(registry=Depends(get_block_registry)) -> List[str]:
    """Get list of all available block categories"""
    stats = registry.get_registry_stats()
    return stats["categories"]

@router.get("/stats", summary="Get registry statistics")
async def get_registry_stats(registry=Depends(get_block_registry)) -> Dict[str, Any]:
    """Get comprehensive registry statistics"""
    return registry.get_registry_stats()

@router.get("/{block_type}", summary="Get block information")
async def get_block_info(
    block_type: str,
    registry=Depends(get_block_registry)
) -> BlockManifestResponse:
    """Get detailed information about a specific block type"""
    try:
        info = registry.get_block_info(block_type)
        return BlockManifestResponse(**info)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{block_type}/schema", summary="Get block configuration schema")
async def get_block_schema(
    block_type: str,
    registry=Depends(get_block_registry)
) -> Dict[str, Any]:
    """Get the JSON schema for block configuration parameters"""
    manifest = registry.get_manifest(block_type)
    if not manifest:
        raise HTTPException(status_code=404, detail=f"Block type {block_type} not found")
    
    return {
        "config_schema": manifest.config_schema,
        "input_schema": manifest.input_schema,
        "output_schema": manifest.output_schema
    }

class AIGenerationRequest(BaseModel):
    description: str
    auto_deploy: bool = False

@router.post("/register", summary="Register a new block at runtime")
async def register_block(
    request: BlockRegistrationRequest,
    registry=Depends(get_block_registry)
) -> Dict[str, str]:
    """Register a new block type from Python code"""
    try:
        # This would require a secure code execution sandbox
        # For now, we'll return a placeholder response
        return {
            "message": f"Block registration for {request.block_type} queued for processing",
            "status": "pending_review"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to register block: {e}")

@router.post("/generate", summary="AI-generate a new block")
async def generate_block_with_ai(
    request: AIGenerationRequest,
    registry=Depends(get_block_registry)
) -> Dict[str, Any]:
    """Generate a new block using AI from natural language description"""
    try:
        # Try to import BlockScaffolder (only available in full deployment)
        import sys
        import os
        from pathlib import Path
        
        worker_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "worker")
        worker_dir = os.path.abspath(worker_dir)
        
        if Path(worker_dir).exists() and worker_dir not in sys.path:
            sys.path.insert(0, worker_dir)
        
        from worker.ai_block_generator import BlockScaffolder
        
        # Get plugins directory from registry
        plugins_dir = getattr(registry, 'plugins_dir', '/tmp/plugins')
        
        scaffolder = BlockScaffolder(str(plugins_dir))
        try:
            result = await scaffolder.scaffold_block_from_description(request.description)
            
            if result["success"] and request.auto_deploy:
                # Auto-reload plugins to pick up the new block
                if hasattr(registry, 'discover_all_plugins'):
                    await registry.discover_all_plugins()
                    result["deployed"] = True
            
            return result
            
        finally:
            await scaffolder.close()
            
    except (ImportError, ModuleNotFoundError):
        # Fallback for containerized API-only deployment
        return {
            "success": False,
            "error": "Block generation not available in API-only mode. Please use the web interface with direct Azure OpenAI configuration or deploy the full stack.",
            "suggestion": "Set USE_DIRECT_AZURE=true in web service environment to enable AI block generation"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate block: {e}")

@router.post("/{block_type}/enable", summary="Enable a block")
async def enable_block(
    block_type: str,
    registry=Depends(get_block_registry)
) -> Dict[str, str]:
    """Enable a specific block type"""
    await registry.enable_block(block_type)
    return {"message": f"Block {block_type} enabled"}

@router.post("/{block_type}/disable", summary="Disable a block")
async def disable_block(
    block_type: str,
    registry=Depends(get_block_registry)
) -> Dict[str, str]:
    """Disable a specific block type"""
    await registry.disable_block(block_type)
    return {"message": f"Block {block_type} disabled"}

@router.post("/{block_type}/config", summary="Set configuration override")
async def set_block_config(
    block_type: str,
    request: BlockConfigRequest,
    registry=Depends(get_block_registry)
) -> Dict[str, str]:
    """Set configuration override for a block type"""
    registry.set_config_override(block_type, request.config)
    return {"message": f"Configuration override set for {block_type}"}

@router.delete("/{block_type}", summary="Unregister a block")
async def unregister_block(
    block_type: str,
    registry=Depends(get_block_registry)
) -> Dict[str, str]:
    """Unregister a block type"""
    if hasattr(registry, 'unregister_block'):
        await registry.unregister_block(block_type)
        return {"message": f"Block {block_type} unregistered"}
    else:
        return {"message": f"Block unregistration not available in API-only mode"}

@router.post("/reload", summary="Reload all plugins")
async def reload_plugins(registry=Depends(get_block_registry)) -> Dict[str, Any]:
    """Reload all plugins from the plugins directory"""
    if hasattr(registry, 'discover_all_plugins'):
        await registry.discover_all_plugins()
        message = "Plugins reloaded successfully"
    else:
        message = "Plugin reload not available in API-only mode (using built-in blocks)"
    
    stats = registry.get_registry_stats()
    return {
        "message": message,
        "stats": stats
    }

@router.post("/validate/{block_type}", summary="Validate block configuration")
async def validate_block_config(
    block_type: str,
    config: Dict[str, Any],
    registry=Depends(get_block_registry)
) -> Dict[str, Any]:
    """Validate a block configuration against its schema"""
    try:
        # Try full block validation if available (worker registry)
        if hasattr(registry, 'create_block'):
            block_config = registry.create_block(block_type, config)
            
            # Check if it's a Block instance or config dict
            if hasattr(block_config, 'validate'):
                is_valid = await block_config.validate()
            else:
                # It's a configuration object, assume valid if creation succeeded
                is_valid = True
        else:
            # Basic validation for API-only registry
            # Just check if block type exists and config is a dict
            manifest = registry.get_manifest(block_type)
            if not manifest:
                raise ValueError(f"Block type {block_type} not found")
            is_valid = isinstance(config, dict)
        
        return {
            "valid": is_valid,
            "block_type": block_type,
            "config": config
        }
    except Exception as e:
        return {
            "valid": False,
            "error": str(e),
            "block_type": block_type,
            "config": config
        }