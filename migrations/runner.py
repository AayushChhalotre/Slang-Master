"""
Migration runner for Slang Master
Applies all pending migrations to the database
"""

import logging
import importlib
import os
from pathlib import Path
from database import Database

logger = logging.getLogger(__name__)


class MigrationRunner:
    """Runs database migrations"""
    
    def __init__(self, db: Database):
        self.db = db
        self.migrations_dir = Path(__file__).parent
    
    def get_migration_files(self) -> list:
        """Get all migration files in order"""
        migration_files = []
        
        for file in sorted(self.migrations_dir.glob("*.py")):
            if file.name.startswith("migration_") and file.name.endswith(".py"):
                migration_files.append(file.name[:-3])  # Remove .py extension
        
        return migration_files
    
    def run_migrations(self) -> bool:
        """Run all pending migrations"""
        logger.info("Starting migration runner...")
        
        migration_files = self.get_migration_files()
        applied_migrations = self.db.get_applied_migrations()
        
        logger.info(f"Found {len(migration_files)} migration files")
        logger.info(f"Already applied: {len(applied_migrations)} migrations")
        
        pending_migrations = [m for m in migration_files if m not in applied_migrations]
        
        if not pending_migrations:
            logger.info("No pending migrations")
            return True
        
        logger.info(f"Running {len(pending_migrations)} pending migrations...")
        
        for migration_name in pending_migrations:
            try:
                # Import migration module
                migration_module = importlib.import_module(f"migrations.{migration_name}")
                
                if hasattr(migration_module, "migrate"):
                    logger.info(f"Applying migration: {migration_name}")
                    migration_module.migrate(self.db)
                else:
                    logger.error(f"Migration {migration_name} does not have a 'migrate' function")
                    return False
            except Exception as e:
                logger.error(f"Error running migration {migration_name}: {e}")
                return False
        
        logger.info("All migrations completed successfully")
        return True


def run_all_migrations(db: Database = None) -> bool:
    """Run all pending migrations"""
    if db is None:
        from config import Config
        db = Database(Config.get_database_path())
    
    runner = MigrationRunner(db)
    return runner.run_migrations()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    from config import Config
    db = Database(Config.get_database_path())
    
    success = run_all_migrations(db)
    
    db.close()
    exit(0 if success else 1)
