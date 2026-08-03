from sqlalchemy import ForeignKey, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base

class EntryParticipant(Base):
    __tablename__ = "entry_participants"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    entry_id: Mapped[int] = mapped_column(Integer, ForeignKey("daily_entries.id", ondelete="CASCADE"), nullable=False, index=True)
    person_id: Mapped[int] = mapped_column(Integer, ForeignKey("people.id", ondelete="RESTRICT"), nullable=False, index=True)
    
    food_share: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    chhas_share: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_share: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    entry = relationship("DailyEntry", back_populates="participants")
    person = relationship("Person", back_populates="participations")

    def __repr__(self):
        return f"<EntryParticipant(entry_id={self.entry_id}, person_id={self.person_id}, total={self.total_share})>"
