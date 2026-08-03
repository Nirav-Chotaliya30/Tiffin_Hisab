from datetime import date, datetime
from src.services.settings_service import SettingsService

def format_currency(amount: float) -> str:
    symbol = SettingsService.get_currency_symbol()
    return f"{symbol}{amount:,.2f}"

def format_date(d: date) -> str:
    if isinstance(d, datetime):
        d = d.date()
    return d.strftime("%d/%m/%Y")

def parse_date(date_str: str) -> date:
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Invalid date format: {date_str}")
