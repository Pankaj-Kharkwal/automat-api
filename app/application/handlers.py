
from .commands import CreateWorkflow, RunWorkflow
from .queries import GetWorkflow, ListWorkflows, GetExecution
from .result import Ok, Err
from app.domain.services.planner import topological_order, ready_roots
from app.domain.entities import new_execution
from app.domain.interfaces import WorkflowRepository, ExecutionRepository, ExecutionEngine, UnitOfWork

class CommandHandlers:
    def __init__(self, workflows: WorkflowRepository, executions: ExecutionRepository, engine: ExecutionEngine, uow: UnitOfWork):
        self.workflows, self.executions, self.engine, self.uow = workflows, executions, engine, uow

    async def handle_create_workflow(self, cmd: CreateWorkflow):
        wf_id = await self.workflows.add({"name": cmd.name, "graph": cmd.graph})
        return Ok({"id": wf_id})

    async def handle_run_workflow(self, cmd: RunWorkflow):
        wf = await self.workflows.get(cmd.workflow_id)
        if not wf: return Err("not_found", "Workflow not found")
        graph = wf.get("graph") or {}
        order = topological_order(graph)
        _ = new_execution(cmd.workflow_id, order)
        ex = await self.executions.add(cmd.workflow_id, order)
        exec_id = ex.get("_id")
        roots = ready_roots(graph)
        await self.engine.enqueue_nodes(exec_id, roots)
        return Ok({"id": exec_id})

class QueryHandlers:
    def __init__(self, workflows: WorkflowRepository, executions: ExecutionRepository):
        self.workflows, self.executions = workflows, executions
    async def handle_get_workflow(self, q: GetWorkflow):
        wf = await self.workflows.get(q.workflow_id)
        return Ok(wf) if wf else Err("not_found", "Workflow not found")
    async def handle_list_workflows(self, q: ListWorkflows):
        return Ok(await self.workflows.list())
    async def handle_get_execution(self, q: GetExecution):
        ex = await self.executions.get(q.execution_id)
        return Ok(ex) if ex else Err("not_found", "Execution not found")
