
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from datetime import datetime
from app.config import settings
from app.domain.entities import NodeStatus

class MongoExecutionRepository:
    def __init__(self, client: AsyncIOMotorClient):
        self.db = client[settings.mongo_db]
        self.col = self.db["executions"]
        self.wfcol = self.db["workflows"]
    async def add(self, workflow_id: str, node_ids: List[str] | None = None) -> Dict[str, Any]:
        wf = await self.wfcol.find_one({"_id": ObjectId(workflow_id)})
        graph = (wf or {}).get("graph", {})
        nodes = node_ids or [n["id"] for n in graph.get("nodes", [])]
        doc = {
            "workflow_id": workflow_id, "status": "pending",
            "created_at": datetime.utcnow(), "updated_at": datetime.utcnow(),
            "node_states": [
                {"node_id": nid, "status": NodeStatus.pending.value, "attempts": 0, "started_at": None, "finished_at": None, "error": None}
                for nid in nodes
            ],
            "outputs": {},
        }
        r = await self.col.insert_one(doc); doc["_id"]=str(r.inserted_id); return doc
    async def get(self, exec_id: str) -> Optional[Dict[str, Any]]:
        r = await self.col.find_one({"_id": ObjectId(exec_id)})
        if not r: return None
        r["_id"]=str(r["_id"]); return r
    async def update_node_state(self, exec_id: str, node_id: str, state: str, extra: Dict[str, Any]|None=None) -> None:
        extra = extra or {}; now = datetime.utcnow()
        setf = { "node_states.$.status": state, "updated_at": now }
        if state == "running": setf["node_states.$.started_at"] = now
        if state in ("completed","failed"): setf["node_states.$.finished_at"] = now
        if "attempts" in extra: setf["node_states.$.attempts"] = extra["attempts"]
        if "error" in extra: setf["node_states.$.error"] = extra["error"]
        await self.col.update_one({"_id": ObjectId(exec_id), "node_states.node_id": node_id},{"$set": setf})
    async def set_status(self, exec_id: str, status: str) -> None:
        await self.col.update_one({"_id": ObjectId(exec_id)}, {"$set": {"status": status, "updated_at": datetime.utcnow()}})
