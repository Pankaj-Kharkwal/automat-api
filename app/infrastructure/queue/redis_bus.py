
import json
import redis.asyncio as aioredis
from app.domain.interfaces import ExecutionEngine, EventPublisher

class RedisExecutionEngine(ExecutionEngine):
    def __init__(self, redis: aioredis.Redis, stream: str):
        self.redis, self.stream = redis, stream
    async def enqueue_nodes(self, exec_id: str, nodes):
        for nid in nodes:
            await self.redis.xadd(self.stream, {"m": json.dumps({"execution_id": exec_id, "node_id": nid, "attempt": 0})})

class RedisEventPublisher(EventPublisher):
    def __init__(self, redis: aioredis.Redis, stream: str):
        self.redis, self.stream = redis, stream
    async def publish(self, event: dict): await self.redis.xadd(self.stream, {"e": json.dumps(event)})
