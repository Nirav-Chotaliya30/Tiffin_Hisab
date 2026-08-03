from typing import Optional
from src.models import AppSetting
from src.database.connection import db_session

class SettingsService:
    DEFAULT_CURRENCY = "₹"

    @staticmethod
    def get_setting(key: str, default: str = "") -> str:
        with db_session() as session:
            setting = session.query(AppSetting).filter(AppSetting.key == key).first()
            if setting and setting.value is not None:
                return setting.value
            return default

    @staticmethod
    def set_setting(key: str, value: str) -> bool:
        with db_session() as session:
            setting = session.query(AppSetting).filter(AppSetting.key == key).first()
            if not setting:
                setting = AppSetting(key=key, value=value)
                session.add(setting)
            else:
                setting.value = value
            session.commit()
            return True

    @staticmethod
    def get_currency_symbol() -> str:
        return SettingsService.get_setting("currency_symbol", SettingsService.DEFAULT_CURRENCY)

    @staticmethod
    def set_currency_symbol(symbol: str) -> bool:
        return SettingsService.set_setting("currency_symbol", symbol.strip())
