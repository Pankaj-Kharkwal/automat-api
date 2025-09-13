
from fastapi import APIRouter, Depends, HTTPException
from app.security.auth import api_key_auth
from app.api.schemas import WorkflowCreate
from app.application.commands import CreateWorkflow, RunWorkflow
from app.application.queries import GetWorkflow, ListWorkflows
from app.application.handlers import CommandHandlers, QueryHandlers
from app.di.container import container

router = APIRouter(prefix="/api/v1/workflows")

@router.post("")
async def create_workflow(payload: WorkflowCreate, _: bool = Depends(api_key_auth)):
    ch = CommandHandlers(container.workflows, container.executions, container.engine, container.uow)
    out = await ch.handle_create_workflow(CreateWorkflow(name=payload.name, graph=payload.graph))
    if hasattr(out, "value"): return {"id": out.value["id"]}
    raise HTTPException(400, out.message)

@router.get("")
async def list_workflows(_: bool = Depends(api_key_auth)):
    qh = QueryHandlers(container.workflows, container.executions)
    out = await qh.handle_list_workflows(ListWorkflows())
    return getattr(out, "value", [])

@router.get("/{wf_id}")
async def get_workflow(wf_id: str, _: bool = Depends(api_key_auth)):
    qh = QueryHandlers(container.workflows, container.executions)
    out = await qh.handle_get_workflow(GetWorkflow(workflow_id=wf_id))
    if hasattr(out, "value"): return out.value
    raise HTTPException(404, out.message)

@router.post("/{wf_id}/run")
async def run_workflow(wf_id: str, _: bool = Depends(api_key_auth)):
    ch = CommandHandlers(container.workflows, container.executions, container.engine, container.uow)
    out = await ch.handle_run_workflow(RunWorkflow(workflow_id=wf_id))
    if hasattr(out, "value"): return {"id": out.value["id"]}
    raise HTTPException(404, out.message)
