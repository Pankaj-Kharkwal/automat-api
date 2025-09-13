
from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class CreateWorkflow: name: str; graph: Dict[str, Any]
@dataclass
class RunWorkflow: workflow_id: str
