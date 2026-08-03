from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.models import Person, EntryParticipant, Payment
from src.database.connection import db_session

class PeopleService:

    @staticmethod
    def get_all_people(include_disabled: bool = True) -> List[Person]:
        with db_session() as session:
            query = session.query(Person)
            if not include_disabled:
                query = query.filter(Person.is_active == True)
            return query.order_by(Person.name.asc()).all()

    @staticmethod
    def get_person_by_id(person_id: int) -> Optional[Person]:
        with db_session() as session:
            return session.query(Person).filter(Person.id == person_id).first()

    @staticmethod
    def get_person_by_name(name: str) -> Optional[Person]:
        with db_session() as session:
            return session.query(Person).filter(func.lower(Person.name) == name.strip().lower()).first()

    @staticmethod
    def create_person(name: str, phone: str = "") -> Tuple[bool, str, Optional[Person]]:
        name_clean = name.strip()
        if not name_clean:
            return False, "Person name cannot be empty.", None

        with db_session() as session:
            existing = session.query(Person).filter(func.lower(Person.name) == name_clean.lower()).first()
            if existing:
                return False, f"A person named '{name_clean}' already exists.", None

            person = Person(name=name_clean, phone=phone.strip(), is_active=True)
            session.add(person)
            session.commit()
            session.refresh(person)
            return True, "Person added successfully.", person

    @staticmethod
    def update_person(person_id: int, name: str, phone: str, is_active: bool) -> Tuple[bool, str]:
        name_clean = name.strip()
        if not name_clean:
            return False, "Person name cannot be empty."

        with db_session() as session:
            person = session.query(Person).filter(Person.id == person_id).first()
            if not person:
                return False, "Person not found."

            # Check duplicate name for other people
            duplicate = session.query(Person).filter(
                func.lower(Person.name) == name_clean.lower(),
                Person.id != person_id
            ).first()
            if duplicate:
                return False, f"Another person named '{name_clean}' already exists."

            person.name = name_clean
            person.phone = phone.strip()
            person.is_active = is_active
            session.commit()
            return True, "Person updated successfully."

    @staticmethod
    def toggle_person_active(person_id: int) -> Tuple[bool, str]:
        with db_session() as session:
            person = session.query(Person).filter(Person.id == person_id).first()
            if not person:
                return False, "Person not found."
            person.is_active = not person.is_active
            status_str = "enabled" if person.is_active else "disabled"
            session.commit()
            return True, f"Person '{person.name}' has been {status_str}."

    @staticmethod
    def delete_person(person_id: int) -> Tuple[bool, str]:
        with db_session() as session:
            person = session.query(Person).filter(Person.id == person_id).first()
            if not person:
                return False, "Person not found."

            # Check history
            participation_count = session.query(EntryParticipant).filter(EntryParticipant.person_id == person_id).count()
            payment_count = session.query(Payment).filter(Payment.person_id == person_id).count()

            if participation_count > 0 or payment_count > 0:
                # Do not delete permanently if history exists
                return False, f"Cannot delete '{person.name}' because they have transaction/participation history. You can disable them instead."

            session.delete(person)
            session.commit()
            return True, f"Person '{person.name}' deleted successfully."
