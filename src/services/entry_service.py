from datetime import date, datetime
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, extract
from src.models import DailyEntry, EntryParticipant, Person
from src.database.connection import db_session

class EntryService:

    @staticmethod
    def calculate_shares(total_food_bill: float, chhas_amount: float, participant_count: int) -> Dict[str, float]:
        if participant_count <= 0:
            return {"food_share": 0.0, "chhas_share": 0.0, "total_per_person": 0.0}
        
        food_share = round(total_food_bill / participant_count, 2)
        chhas_share = round(chhas_amount / participant_count, 2)
        total_per_person = round(food_share + chhas_share, 2)
        return {
            "food_share": food_share,
            "chhas_share": chhas_share,
            "total_per_person": total_per_person
        }

    @staticmethod
    def create_entry(
        entry_date: date,
        num_tiffins: int,
        total_food_bill: float,
        chhas_amount: float,
        participant_ids: List[int],
        notes: str = ""
    ) -> Tuple[bool, str, Optional[DailyEntry]]:
        if not participant_ids:
            return False, "At least one participant must be selected.", None

        if num_tiffins < 1:
            return False, "Number of tiffins must be at least 1.", None

        if total_food_bill < 0 or chhas_amount < 0:
            return False, "Bill amounts cannot be negative.", None

        calc = EntryService.calculate_shares(total_food_bill, chhas_amount, len(participant_ids))

        with db_session() as session:
            entry = DailyEntry(
                entry_date=entry_date,
                num_tiffins=num_tiffins,
                total_food_bill=total_food_bill,
                chhas_amount=chhas_amount,
                num_participants=len(participant_ids),
                food_share_per_person=calc["food_share"],
                chhas_share_per_person=calc["chhas_share"],
                total_per_person=calc["total_per_person"],
                notes=notes.strip()
            )
            session.add(entry)
            session.flush() # Get entry.id

            for pid in participant_ids:
                part = EntryParticipant(
                    entry_id=entry.id,
                    person_id=pid,
                    food_share=calc["food_share"],
                    chhas_share=calc["chhas_share"],
                    total_share=calc["total_per_person"]
                )
                session.add(part)

            session.commit()
            session.refresh(entry)
            return True, "Daily entry saved successfully.", entry

    @staticmethod
    def update_entry(
        entry_id: int,
        entry_date: date,
        num_tiffins: int,
        total_food_bill: float,
        chhas_amount: float,
        participant_ids: List[int],
        notes: str = ""
    ) -> Tuple[bool, str]:
        if not participant_ids:
            return False, "At least one participant must be selected."

        if num_tiffins < 1:
            return False, "Number of tiffins must be at least 1."

        if total_food_bill < 0 or chhas_amount < 0:
            return False, "Bill amounts cannot be negative."

        calc = EntryService.calculate_shares(total_food_bill, chhas_amount, len(participant_ids))

        with db_session() as session:
            entry = session.query(DailyEntry).filter(DailyEntry.id == entry_id).first()
            if not entry:
                return False, "Entry not found."

            entry.entry_date = entry_date
            entry.num_tiffins = num_tiffins
            entry.total_food_bill = total_food_bill
            entry.chhas_amount = chhas_amount
            entry.num_participants = len(participant_ids)
            entry.food_share_per_person = calc["food_share"]
            entry.chhas_share_per_person = calc["chhas_share"]
            entry.total_per_person = calc["total_per_person"]
            entry.notes = notes.strip()

            # Remove old participants
            session.query(EntryParticipant).filter(EntryParticipant.entry_id == entry_id).delete()

            # Add updated participants
            for pid in participant_ids:
                part = EntryParticipant(
                    entry_id=entry.id,
                    person_id=pid,
                    food_share=calc["food_share"],
                    chhas_share=calc["chhas_share"],
                    total_share=calc["total_per_person"]
                )
                session.add(part)

            session.commit()
            return True, "Entry updated successfully."

    @staticmethod
    def delete_entry(entry_id: int) -> Tuple[bool, str]:
        with db_session() as session:
            entry = session.query(DailyEntry).filter(DailyEntry.id == entry_id).first()
            if not entry:
                return False, "Entry not found."

            session.delete(entry)
            session.commit()
            return True, "Entry deleted successfully."

    @staticmethod
    def get_entry_by_id(entry_id: int) -> Optional[DailyEntry]:
        with db_session() as session:
            return session.query(DailyEntry).options(
                joinedload(DailyEntry.participants).joinedload(EntryParticipant.person)
            ).filter(DailyEntry.id == entry_id).first()

    @staticmethod
    def get_entries(
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        month: Optional[int] = None,
        year: Optional[int] = None,
        person_id: Optional[int] = None,
        limit: Optional[int] = None
    ) -> List[DailyEntry]:
        with db_session() as session:
            query = session.query(DailyEntry).options(
                joinedload(DailyEntry.participants).joinedload(EntryParticipant.person)
            )

            if start_date:
                query = query.filter(DailyEntry.entry_date >= start_date)
            if end_date:
                query = query.filter(DailyEntry.entry_date <= end_date)
            if year:
                query = query.filter(extract('year', DailyEntry.entry_date) == year)
            if month:
                query = query.filter(extract('month', DailyEntry.entry_date) == month)
            if person_id:
                query = query.join(DailyEntry.participants).filter(EntryParticipant.person_id == person_id)

            query = query.order_by(DailyEntry.entry_date.desc(), DailyEntry.id.desc())

            if limit:
                query = query.limit(limit)

            return query.all()
