
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from app.config import settings
from app.domain.interfaces import WorkflowRepository

class MongoWorkflowRepository(WorkflowRepository):
    def __init__(self, client: AsyncIOMotorClient):
        self.db = client[settings.mongo_db]; self.col = self.db["workflows"]
    async def add(self, wf: Dict[str, Any]) -> str:
        res = await self.col.insert_one(wf); return str(res.inserted_id)
    async def get(self, wf_id: str) -> Optional[Dict[str, Any]]:
        r = await self.col.find_one({"_id": ObjectId(wf_id)})
        if not r: return None
        r["_id"] = str(r["_id"]); return r
    async def list(self) -> List[Dict[str, Any]]:
        cur = self.col.find({}).sort("_id", -1); out = []
        async for r in cur: r["_id"]=str(r["_id"]); out.append(r)
        return out
