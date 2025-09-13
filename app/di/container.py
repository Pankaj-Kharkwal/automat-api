
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
import os
from app.config import settings
from app.infrastructure.db.mongo_workflow_repo import MongoWorkflowRepository
from app.infrastructure.db.mongo_execution_repo import MongoExecutionRepository
from app.infrastructure.db.mongo_uow import MongoUnitOfWork
from app.infrastructure.queue.redis_bus import RedisExecutionEngine, RedisEventPublisher

class Container:
    def __init__(self):
        self.mongo = AsyncIOMotorClient(settings.mongo_uri, minPoolSize=5, maxPoolSize=50, serverSelectionTimeoutMS=5000)
        self.redis = aioredis.from_url(settings.redis_url, decode_responses=True)
        self.workflows = MongoWorkflowRepository(self.mongo)
        self.executions = MongoExecutionRepository(self.mongo)
        self.uow = MongoUnitOfWork(self.mongo)
        self.engine = RedisExecutionEngine(self.redis, settings.stream_exec)
        self.events = RedisEventPublisher(self.redis, "pankh.events")
        self.block_registry = None  # Will be initialized in startup
        
    async def init_block_registry(self):
        """Initialize the block registry - called during startup"""
        import sys
        import os
        from pathlib import Path
        
        try:
            # Try to import the worker registry (for development/monolithic deployment)
            worker_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "worker")
            worker_dir = os.path.abspath(worker_dir)
            
            if Path(worker_dir).exists() and worker_dir not in sys.path:
                sys.path.insert(0, worker_dir)
                
            from worker.worker.block_registry import init_registry
            
            plugins_dir = os.path.join(os.path.dirname(__file__), "..", "..", "worker", "plugins")
            enable_hot_reload = os.getenv("ENABLE_HOT_RELOAD", "false").lower() == "true"
            
            self.block_registry = await init_registry(plugins_dir, enable_hot_reload)
            return self.block_registry
            
        except (ImportError, ModuleNotFoundError) as e:
            # Fallback to containerized/API-only registry
            from .api_block_registry import init_api_registry
            
            self.block_registry = await init_api_registry()
            return self.block_registry

container = Container()

# Dependency injection functions
def get_block_registry():
    """Get the block registry instance"""
    if container.block_registry is None:
        raise RuntimeError("Block registry not initialized. Call container.init_block_registry() during startup.")
    return container.block_registry
