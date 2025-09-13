
from __future__ import annotations
from typing import Protocol, Any, Dict, List, Optional, Iterable
from abc import ABC, abstractmethod

class Block(Protocol):
    type: str
    async def execute(self, data: Dict[str, Any], context: "ExecutionContext") -> Dict[str, Any]: ...

class WorkflowRepository(ABC):
    @abstractmethod
    async def add(self, wf: Dict[str, Any]) -> str: ...
    @abstractmethod
    async def get(self, wf_id: str) -> Optional[Dict[str, Any]]: ...
    @abstractmethod
    async def list(self) -> List[Dict[str, Any]]: ...

class ExecutionRepository(ABC):
    @abstractmethod
    async def add(self, workflow_id: str, node_ids: List[str] | None = None) -> Dict[str, Any]: ...
    @abstractmethod
    async def get(self, exec_id: str) -> Optional[Dict[str, Any]]: ...
    @abstractmethod
    async def update_node_state(self, exec_id: str, node_id: str, state: str, extra: Dict[str, Any]|None=None) -> None: ...
    @abstractmethod
    async def set_status(self, exec_id: str, status: str) -> None: ...

class ExecutionEngine(ABC):
    @abstractmethod
    async def enqueue_nodes(self, exec_id: str, nodes: Iterable[str]) -> None: ...

class EventPublisher(ABC):
    @abstractmethod
    async def publish(self, event: Dict[str, Any]) -> None: ...

class UnitOfWork(ABC):
    async def __aenter__(self): return self
    async def __aexit__(self, exc_type, exc, tb): ...
    @abstractmethod
    def session(self) -> Any: ...
