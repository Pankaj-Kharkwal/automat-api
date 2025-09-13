
from dataclasses import dataclass
from typing import Generic, TypeVar
T = TypeVar("T")
@dataclass
class Ok(Generic[T]): value: T
@dataclass
class Err: code: str; message: str
