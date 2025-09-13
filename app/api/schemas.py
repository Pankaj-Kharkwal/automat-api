
from pydantic import BaseModel, Field
from typing import Dict, Any, List

class GraphNode(BaseModel):
    id: str; type: str; params: Dict[str, Any] = Field(default_factory=dict)

class GraphEdge(BaseModel):
    id: str; from_node: str; to_node: str

class WorkflowCreate(BaseModel):
    name: str; graph: Dict[str, Any]

class ExecutionResponse(BaseModel):
    id: str; workflow_id: str; status: str
