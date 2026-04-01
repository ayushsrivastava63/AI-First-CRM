import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    Time,
    ForeignKey,
    Enum as SAEnum,
    JSON,
    DateTime,
)
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


# ── Enums ──────────────────────────────────────────────
class InteractionType(str, enum.Enum):
    MEETING = "Meeting"
    CALL = "Call"
    EMAIL = "Email"
    VIDEO_CONFERENCE = "Video Conference"


class Sentiment(str, enum.Enum):
    POSITIVE = "Positive"
    NEUTRAL = "Neutral"
    NEGATIVE = "Negative"


# ── ORM Models ────────────────────────────────────────
class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    hcp_name = Column(String(255), nullable=False)
    interaction_type = Column(
        SAEnum(InteractionType), default=InteractionType.MEETING, nullable=False
    )
    date = Column(Date, default=datetime.date.today)
    time = Column(Time, default=datetime.datetime.now().time)
    attendees = Column(JSON, default=list)  # stored as JSON array of strings
    topics_discussed = Column(Text, default="")
    sentiment = Column(SAEnum(Sentiment), default=Sentiment.NEUTRAL)
    outcomes = Column(Text, default="")
    follow_up_actions = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    materials = relationship(
        "Material", back_populates="interaction", cascade="all, delete-orphan"
    )
    samples = relationship(
        "Sample", back_populates="interaction", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Interaction(id={self.id}, hcp='{self.hcp_name}')>"


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    interaction_id = Column(
        Integer, ForeignKey("interactions.id", ondelete="CASCADE"), nullable=False
    )
    material_name = Column(String(255), nullable=False)

    interaction = relationship("Interaction", back_populates="materials")

    def __repr__(self):
        return f"<Material(id={self.id}, name='{self.material_name}')>"


class Sample(Base):
    __tablename__ = "samples"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    interaction_id = Column(
        Integer, ForeignKey("interactions.id", ondelete="CASCADE"), nullable=False
    )
    sample_name = Column(String(255), nullable=False)

    interaction = relationship("Interaction", back_populates="samples")

    def __repr__(self):
        return f"<Sample(id={self.id}, name='{self.sample_name}')>"
