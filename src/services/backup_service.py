import os
import shutil
import sqlite3
from typing import Tuple
from src.database.connection import get_default_db_path, reset_db_connection, get_engine

class BackupService:

    @staticmethod
    def backup_database(destination_file_path: str) -> Tuple[bool, str]:
        current_db_path = get_default_db_path()
        if not os.path.exists(current_db_path):
            return False, f"Source database file does not exist at '{current_db_path}'."

        try:
            # Ensure destination directory exists
            dest_dir = os.path.dirname(destination_file_path)
            if dest_dir:
                os.makedirs(dest_dir, exist_ok=True)

            # Perform atomic SQLite online backup to ensure consistency
            src_conn = sqlite3.connect(current_db_path)
            dst_conn = sqlite3.connect(destination_file_path)
            with dst_conn:
                src_conn.backup(dst_conn)
            dst_conn.close()
            src_conn.close()

            return True, f"Database backup successfully saved to:\n{destination_file_path}"
        except Exception as e:
            return False, f"Backup failed: {str(e)}"

    @staticmethod
    def restore_database(source_file_path: str) -> Tuple[bool, str]:
        if not os.path.exists(source_file_path):
            return False, f"Selected backup file does not exist: {source_file_path}"

        # Verify header is a valid SQLite file
        try:
            conn = sqlite3.connect(source_file_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()

            required_tables = {"people", "daily_entries", "entry_participants"}
            if not required_tables.issubset(set(tables)):
                return False, "The selected file is not a valid Tiffin Hisab database backup."

        except Exception as e:
            return False, f"Invalid database file: {str(e)}"

        # Close existing connection and overwrite file
        try:
            current_db_path = get_default_db_path()
            reset_db_connection(current_db_path)

            # Perform restore
            shutil.copy2(source_file_path, current_db_path)

            # Re-initialize DB engine and schema
            reset_db_connection(current_db_path)
            return True, "Database restored successfully! All data has been updated."
        except Exception as e:
            return False, f"Restore failed: {str(e)}"
