from sqlalchemy import Column, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base
import json


class ConceptMap(Base):
    __tablename__ = "concept_maps"

    id = Column(Integer, primary_key=True, index=True)
    deck_id = Column(Integer, ForeignKey("decks.id"), nullable=False, unique=True)
    nodes_json = Column(Text, nullable=False, default="[]")
    edges_json = Column(Text, nullable=False, default="[]")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    deck = relationship("Deck", back_populates="concept_map")

    @property
    def nodes(self):
        return json.loads(self.nodes_json) if self.nodes_json else []

    @nodes.setter
    def nodes(self, value):
        self.nodes_json = json.dumps(value)

    @property
    def edges(self):
        return json.loads(self.edges_json) if self.edges_json else []

    @edges.setter
    def edges(self, value):
        self.edges_json = json.dumps(value)
