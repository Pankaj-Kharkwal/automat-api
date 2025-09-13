
from app.domain.interfaces import UnitOfWork
class MongoUnitOfWork(UnitOfWork):
    def __init__(self, client): self.client = client
    def session(self): return None
