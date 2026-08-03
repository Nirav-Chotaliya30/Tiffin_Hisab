import pandas as pd
from typing import List, Dict, Any
from src.utils.helpers import format_date

class ExcelExporter:

    @staticmethod
    def export_history_to_excel(entries: List[Any], file_path: str) -> bool:
        data = []
        for e in entries:
            participants_str = ", ".join([p.person.name for p in e.participants if p.person])
            data.append({
                "Entry ID": e.id,
                "Date": format_date(e.entry_date),
                "Tiffins": e.num_tiffins,
                "Food Bill (₹)": e.total_food_bill,
                "Chhas Bill (₹)": e.chhas_amount,
                "Total Bill (₹)": e.total_food_bill + e.chhas_amount,
                "Participants Count": e.num_participants,
                "Participants": participants_str,
                "Food Share/Person (₹)": e.food_share_per_person,
                "Chhas Share/Person (₹)": e.chhas_share_per_person,
                "Total Share/Person (₹)": e.total_per_person,
                "Notes": e.notes
            })

        df = pd.DataFrame(data)
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name="Entry History", index=False)
        return True

    @staticmethod
    def export_person_summary_to_excel(summary: Dict[str, Any], file_path: str) -> bool:
        p_name = summary.get("person_name", "Person")
        
        # Participations Sheet
        part_data = []
        for p in summary.get("participations", []):
            part_data.append({
                "Date": format_date(p["date"]),
                "Tiffins Count": p["num_tiffins"],
                "Food Share (₹)": p["food_share"],
                "Chhas Share (₹)": p["chhas_share"],
                "Total Share (₹)": p["total_share"]
            })
        df_parts = pd.DataFrame(part_data)

        # Summary Metrics
        summary_rows = [
            {"Metric": "Person Name", "Value": p_name},
            {"Metric": "Phone", "Value": summary.get("phone", "")},
            {"Metric": "Total Food Share (₹)", "Value": summary.get("total_food", 0.0)},
            {"Metric": "Total Chhas Share (₹)", "Value": summary.get("total_chhas", 0.0)},
            {"Metric": "Grand Total Share (₹)", "Value": summary.get("grand_total", 0.0)},
            {"Metric": "Total Amount Paid (₹)", "Value": summary.get("total_paid", 0.0)},
            {"Metric": "Remaining Balance (₹)", "Value": summary.get("remaining_balance", 0.0)},
        ]
        df_summary = pd.DataFrame(summary_rows)

        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name="Overview", index=False)
            df_parts.to_excel(writer, sheet_name="Participations", index=False)
        return True

    @staticmethod
    def export_monthly_report_to_excel(report: Dict[str, Any], file_path: str) -> bool:
        # Overview tab
        overview_data = [
            {"Metric": "Month & Year", "Value": f"{report['month_name']} {report['year']}"},
            {"Metric": "Total Expense (₹)", "Value": report["total_expense"]},
            {"Metric": "Food Expense (₹)", "Value": report["total_food"]},
            {"Metric": "Chhas Expense (₹)", "Value": report["total_chhas"]},
            {"Metric": "Total Tiffins", "Value": report["total_tiffins"]},
            {"Metric": "Active Days", "Value": report["entry_count"]},
            {"Metric": "Average Daily Expense (₹)", "Value": report["avg_daily_expense"]},
        ]
        df_overview = pd.DataFrame(overview_data)

        # Person breakdown tab
        breakdown_data = []
        for p in report.get("person_breakdown", []):
            breakdown_data.append({
                "Person Name": p["person_name"],
                "Days Attended": p["days_attended"],
                "Food Share (₹)": p["food_share"],
                "Chhas Share (₹)": p["chhas_share"],
                "Total Share (₹)": p["total_share"]
            })
        df_breakdown = pd.DataFrame(breakdown_data)

        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df_overview.to_excel(writer, sheet_name="Monthly Overview", index=False)
            df_breakdown.to_excel(writer, sheet_name="Person Breakdown", index=False)
        return True

    @staticmethod
    def export_settlements_to_excel(settlements: List[Dict[str, Any]], file_path: str) -> bool:
        data = []
        for s in settlements:
            data.append({
                "Person Name": s["person_name"],
                "Phone": s["phone"],
                "Status": "Active" if s["is_active"] else "Disabled",
                "Participations Count": s["participation_count"],
                "Total Food (₹)": s["total_food"],
                "Total Chhas (₹)": s["total_chhas"],
                "Total Amount Owed (₹)": s["total_owed"],
                "Amount Paid (₹)": s["total_paid"],
                "Remaining Balance (₹)": s["remaining_balance"]
            })
        df = pd.DataFrame(data)
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name="Settlements", index=False)
        return True
