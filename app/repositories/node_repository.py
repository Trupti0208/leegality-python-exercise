from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.node import Node
from app.repositories.base import BaseRepository


class NodeRepository(BaseRepository[Node]):
    def __init__(self, db: Session):
        super().__init__(Node, db)

    def get_by_name(self, name: str) -> Optional[Node]:
        return self.db.query(Node).filter(Node.name == name).first()

    def get_all_ordered(self, skip: int = 0, limit: int = 100) -> List[Node]:
        return self.db.query(Node).order_by(Node.id).offset(skip).limit(limit).all()

    def exists_by_name(self, name: str) -> bool:
        return self.db.query(Node).filter(Node.name == name).first() is not None
