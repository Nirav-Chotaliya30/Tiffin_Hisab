from datetime import date
from typing import List, Dict, Any, Tuple, Optional
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from src.models import Person, EntryParticipant, DailyEntry, Payment
from src.database.connection import db_session

class SettlementService:

    @staticmethod
    def get_all_person_settlements() -> List[Dict[str, Any]]:
        with db_session() as session:
            people = session.query(Person).order_by(Person.name.asc()).all()
            results = []

            for p in people:
                # Sum of shares from participations
                part_sums = session.query(
                    func.coalesce(func.sum(EntryParticipant.food_share), 0.0),
                    func.coalesce(func.sum(EntryParticipant.chhas_share), 0.0),
                    func.coalesce(func.sum(EntryParticipant.total_share), 0.0),
                    func.count(EntryParticipant.id)
                ).filter(EntryParticipant.person_id == p.id).first()

                total_food = round(float(part_sums[0]), 2)
                total_chhas = round(float(part_sums[1]), 2)
                total_owed = round(float(part_sums[2]), 2)
                participation_count = int(part_sums[3])

                # Sum of payments
                paid_sum = session.query(
                    func.coalesce(func.sum(Payment.amount_paid), 0.0)
                ).filter(Payment.person_id == p.id).scalar()

                total_paid = round(float(paid_sum), 2)
                remaining_balance = round(total_owed - total_paid, 2)

                results.append({
                    "person_id": p.id,
                    "person_name": p.name,
                    "phone": p.phone,
                    "is_active": p.is_active,
                    "participation_count": participation_count,
                    "total_food": total_food,
                    "total_chhas": total_chhas,
                    "total_owed": total_owed,
                    "total_paid": total_paid,
                    "remaining_balance": remaining_balance
                })

            return results

    @staticmethod
    def get_person_summary(person_id: int) -> Dict[str, Any]:
        with db_session() as session:
            person = session.query(Person).filter(Person.id == person_id).first()
            if not person:
                return {}

            participations = session.query(EntryParticipant).options(
                joinedload(EntryParticipant.entry)
            ).join(EntryParticipant.entry).filter(
                EntryParticipant.person_id == person_id
            ).order_by(DailyEntry.entry_date.desc()).all()

            details = []
            total_food = 0.0
            total_chhas = 0.0
            grand_total = 0.0

            for part in participations:
                total_food += part.food_share
                total_chhas += part.chhas_share
                grand_total += part.total_share
                details.append({
                    "entry_id": part.entry_id,
                    "date": part.entry.entry_date,
                    "food_share": part.food_share,
                    "chhas_share": part.chhas_share,
                    "total_share": part.total_share,
                    "num_tiffins": part.entry.num_tiffins,
                    "num_participants": part.entry.num_participants
                })

            # Payments
            payments = session.query(Payment).filter(
                Payment.person_id == person_id
            ).order_by(Payment.payment_date.desc()).all()

            total_paid = sum(pm.amount_paid for pm in payments)

            return {
                "person_id": person.id,
                "person_name": person.name,
                "phone": person.phone,
                "is_active": person.is_active,
                "participations": details,
                "payments": [
                    {
                        "id": pm.id,
                        "date": pm.payment_date,
                        "amount_paid": pm.amount_paid,
                        "notes": pm.notes
                    } for pm in payments
                ],
                "total_food": round(total_food, 2),
                "total_chhas": round(total_chhas, 2),
                "grand_total": round(grand_total, 2),
                "total_paid": round(total_paid, 2),
                "remaining_balance": round(grand_total - total_paid, 2)
            }

    @staticmethod
    def record_payment(
        person_id: int,
        payment_date: date,
        amount_paid: float,
        notes: str = ""
    ) -> Tuple[bool, str, Optional[Payment]]:
        if amount_paid <= 0:
            return False, "Payment amount must be greater than zero.", None

        with db_session() as session:
            person = session.query(Person).filter(Person.id == person_id).first()
            if not person:
                return False, "Person not found.", None

            payment = Payment(
                person_id=person_id,
                payment_date=payment_date,
                amount_paid=amount_paid,
                notes=notes.strip()
            )
            session.add(payment)
            session.commit()
            session.refresh(payment)
            return True, f"Recorded payment of ₹{amount_paid:.2f} for {person.name}.", payment

    @staticmethod
    def delete_payment(payment_id: int) -> Tuple[bool, str]:
        with db_session() as session:
            payment = session.query(Payment).filter(Payment.id == payment_id).first()
            if not payment:
                return False, "Payment record not found."

            session.delete(payment)
            session.commit()
            return True, "Payment deleted successfully."

    @staticmethod
    def get_payment_history(limit: Optional[int] = None) -> List[Dict[str, Any]]:
        with db_session() as session:
            query = session.query(Payment).options(
                joinedload(Payment.person)
            ).order_by(Payment.payment_date.desc(), Payment.id.desc())

            if limit:
                query = query.limit(limit)

            payments = query.all()
            return [
                {
                    "id": pm.id,
                    "payment_date": pm.payment_date,
                    "person_id": pm.person_id,
                    "person_name": pm.person.name if pm.person else "Unknown",
                    "amount_paid": pm.amount_paid,
                    "notes": pm.notes
                }
                for pm in payments
            ]
