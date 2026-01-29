"""
Migration 001: Initial database schema
Creates all base tables for Slang Master
"""

import logging

logger = logging.getLogger(__name__)


def migrate(db):
    """
    Apply migration to database
    
    Args:
        db: Database instance
    """
    migration_name = "migration_001_initial_schema"
    
    migration_statements = [
        # Add password hash index for faster lookups
        '''
        CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)
        ''',
        
        # Add session tracking table
        '''
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT NOT NULL UNIQUE,
            refresh_token TEXT,
            expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_activity_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            user_agent TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        ''',
        
        # Add index for session lookups
        '''
        CREATE INDEX IF NOT EXISTS idx_user_sessions_token ON user_sessions(token)
        ''',
        
        '''
        CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id)
        ''',
        
        # Add audit log table
        '''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            resource_type TEXT,
            resource_id INTEGER,
            details TEXT,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        )
        ''',
        
        # Add index for audit log lookups
        '''
        CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id)
        ''',
        
        '''
        CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action)
        ''',
        
        # Add password reset tokens table
        '''
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT NOT NULL UNIQUE,
            expires_at TIMESTAMP NOT NULL,
            used_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        ''',
        
        '''
        CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_token ON password_reset_tokens(token)
        ''',
        
        # Add subscription history table
        '''
        CREATE TABLE IF NOT EXISTS subscription_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            plan_name TEXT NOT NULL,
            start_date TIMESTAMP NOT NULL,
            end_date TIMESTAMP,
            status TEXT DEFAULT 'active',
            price DECIMAL(10, 2),
            currency TEXT DEFAULT 'USD',
            stripe_subscription_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        ''',
        
        '''
        CREATE INDEX IF NOT EXISTS idx_subscription_history_user_id ON subscription_history(user_id)
        ''',
    ]
    
    return db.apply_migration(migration_name, migration_statements)
