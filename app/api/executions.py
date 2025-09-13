
from fastapi import APIRouter, Depends, HTTPException
from app.security.auth import api_key_auth
from app.application.queries import GetExecution
from app.application.handlers import QueryHandlers
from app.di.container import container

router = APIRouter(prefix="/api/v1/executions")

@router.get("/{exec_id}")
async def get_execution(exec_id: str, _: bool = Depends(api_key_auth)):
    qh = QueryHandlers(container.workflows, container.executions)
    out = await qh.handle_get_execution(GetExecution(execution_id=exec_id))
    if hasattr(out, "value"): return out.value
    raise HTTPException(404, out.message)
