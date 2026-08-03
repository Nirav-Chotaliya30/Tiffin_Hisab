from datetime import datetime, date
from sqlalchemy import Date, Integer, Float, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base

class DailyEntry(Base):
    __tablename__ = "daily_entries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    entry_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    num_tiffins: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    total_food_bill: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    chhas_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    num_participants: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    food_share_per_person: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    chhas_share_per_person: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_per_person: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    notes: Mapped[str] = mapped_column(String(255), nullable=True, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    participants = relationship("EntryParticipant", back_populates="entry", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<DailyEntry(id={self.id}, date={self.entry_date}, tiffins={self.num_tiffins}, total={self.total_food_bill + self.chhas_amount})>"
