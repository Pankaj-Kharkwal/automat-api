
from enum import Enum
from typing import List, Dict, Any

class NodeStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"

def new_execution(workflow_id: str, node_ids: List[str]) -> Dict[str, Any]:
    return {
        "workflow_id": workflow_id,
        "status": "pending",
        "node_states": [
            {"node_id": nid, "status": NodeStatus.pending.value, "attempts": 0, "started_at": None, "finished_at": None, "error": None}
            for nid in node_ids
        ],
        "outputs": {},
    }
