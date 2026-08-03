from datetime import datetime, date
from sqlalchemy import Date, Float, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base

class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    payment_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    person_id: Mapped[int] = mapped_column(Integer, ForeignKey("people.id", ondelete="RESTRICT"), nullable=False, index=True)
    amount_paid: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    notes: Mapped[str] = mapped_column(String(255), nullable=True, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationship
    person = relationship("Person", back_populates="payments")

    def __repr__(self):
        return f"<Payment(id={self.id}, person_id={self.person_id}, amount={self.amount_paid}, date={self.payment_date})>"
