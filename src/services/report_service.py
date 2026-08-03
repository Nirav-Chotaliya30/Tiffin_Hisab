import calendar
from datetime import date
from typing import Dict, Any, List
from sqlalchemy import func, extract
from src.models import DailyEntry, EntryParticipant, Person
from src.database.connection import db_session

class ReportService:

    @staticmethod
    def get_monthly_report(month: int, year: int) -> Dict[str, Any]:
        with db_session() as session:
            # Query entries in target month & year
            entries = session.query(DailyEntry).filter(
                extract('year', DailyEntry.entry_date) == year,
                extract('month', DailyEntry.entry_date) == month
            ).all()

            total_food = sum(e.total_food_bill for e in entries)
            total_chhas = sum(e.chhas_amount for e in entries)
            total_expense = round(total_food + total_chhas, 2)
            total_tiffins = sum(e.num_tiffins for e in entries)
            entry_count = len(entries)

            days_in_month = calendar.monthrange(year, month)[1]
            avg_daily_expense = round(total_expense / entry_count, 2) if entry_count > 0 else 0.0

            # Person-wise breakdown for the month
            participants = session.query(
                Person.id,
                Person.name,
                func.coalesce(func.sum(EntryParticipant.food_share), 0.0).label("food_share"),
                func.coalesce(func.sum(EntryParticipant.chhas_share), 0.0).label("chhas_share"),
                func.coalesce(func.sum(EntryParticipant.total_share), 0.0).label("total_share"),
                func.count(EntryParticipant.id).label("days_attended")
            ).join(EntryParticipant.person).join(EntryParticipant.entry).filter(
                extract('year', DailyEntry.entry_date) == year,
                extract('month', DailyEntry.entry_date) == month
            ).group_by(Person.id, Person.name).order_by(Person.name.asc()).all()

            person_breakdown = [
                {
                    "person_id": p.id,
                    "person_name": p.name,
                    "food_share": round(float(p.food_share), 2),
                    "chhas_share": round(float(p.chhas_share), 2),
                    "total_share": round(float(p.total_share), 2),
                    "days_attended": int(p.days_attended)
                }
                for p in participants
            ]

            month_name = calendar.month_name[month]

            return {
                "month": month,
                "month_name": month_name,
                "year": year,
                "entry_count": entry_count,
                "days_in_month": days_in_month,
                "total_food": round(total_food, 2),
                "total_chhas": round(total_chhas, 2),
                "total_expense": total_expense,
                "total_tiffins": total_tiffins,
                "avg_daily_expense": avg_daily_expense,
                "person_breakdown": person_breakdown
            }

    @staticmethod
    def get_dashboard_metrics() -> Dict[str, Any]:
        today = date.today()
        current_month_report = ReportService.get_monthly_report(today.month, today.year)

        with db_session() as session:
            active_people_count = session.query(Person).filter(Person.is_active == True).count()
            
            # Pending balance overall across all people
            total_owed_all = session.query(
                func.coalesce(func.sum(EntryParticipant.total_share), 0.0)
            ).scalar() or 0.0

            total_paid_all = session.query(
                func.coalesce(func.sum(DailyEntry.total_food_bill), 0.0) # check payment sum
            )

            # Sum payment paid
            total_paid_all = session.query(
                func.coalesce(func.sum(EntryParticipant.total_share), 0.0)
            )

        from src.services.settlement_service import SettlementService
        settlements = SettlementService.get_all_person_settlements()
        total_remaining_settlement = sum(max(0, s["remaining_balance"]) for s in settlements)

        return {
            "month_name": current_month_report["month_name"],
            "year": today.year,
            "monthly_expense": current_month_report["total_expense"],
            "monthly_tiffins": current_month_report["total_tiffins"],
            "active_people": active_people_count,
            "pending_settlement": round(total_remaining_settlement, 2),
            "entry_count": current_month_report["entry_count"]
        }
