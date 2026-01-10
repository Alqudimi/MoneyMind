import shutil
import os
from datetime import datetime
from smart_finance_manager.utils.logger import logger

class BackupManager:
    def __init__(self, db_path: str = "finance.db", backup_dir: str = "backups"):
        self.db_path = db_path
        self.backup_dir = backup_dir
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)

    def create_backup(self) -> str:
        if not os.path.exists(self.db_path):
            logger.error("Database file not found for backup.")
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(self.backup_dir, f"finance_backup_{timestamp}.db")
        
        try:
            shutil.copy2(self.db_path, backup_file)
            logger.info(f"Backup created successfully: {backup_file}")
            return backup_file
        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            return ""

    def list_backups(self):
        return sorted(os.listdir(self.backup_dir), reverse=True)
