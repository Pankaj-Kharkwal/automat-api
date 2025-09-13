
from dataclasses import dataclass
@dataclass
class GetWorkflow: workflow_id: str
@dataclass
class ListWorkflows: pass
@dataclass
class GetExecution: execution_id: str
