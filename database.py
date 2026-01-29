"""
Database schema and models for Slang Master
Uses SQLite for simplicity, can be migrated to PostgreSQL later
"""

import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime
import time
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database management for Slang Master"""
    
    def __init__(self, db_path: str = 'slang_master.db'):
        self.db_path = db_path
        self.conn = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        
        cursor = self.conn.cursor()
        
        # Migrations table (for tracking applied migrations)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS migrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Slang terms table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS slang_terms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL UNIQUE,
                definition TEXT NOT NULL,
                example TEXT,
                category TEXT,
                source TEXT DEFAULT 'urban_dictionary',
                is_pg13_approved BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Songs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS songs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist TEXT NOT NULL,
                lyrics TEXT,
                url TEXT,
                genre TEXT DEFAULT 'hip-hop',
                is_trending BOOLEAN DEFAULT 0,
                trending_position INTEGER,
                scraped_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(title, artist)
            )
        ''')
        
        # Song-slang relationships (many-to-many)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS song_slang (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                song_id INTEGER NOT NULL,
                slang_term_id INTEGER NOT NULL,
                line_number INTEGER,
                lyric_excerpt TEXT,
                context TEXT,
                FOREIGN KEY (song_id) REFERENCES songs(id) ON DELETE CASCADE,
                FOREIGN KEY (slang_term_id) REFERENCES slang_terms(id) ON DELETE CASCADE,
                UNIQUE(song_id, slang_term_id)
            )
        ''')
        
        # Users table (for future authentication)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE,
                username TEXT UNIQUE,
                password_hash TEXT,
                is_premium BOOLEAN DEFAULT 0,
                premium_expires_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # User favorites
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                slang_term_id INTEGER,
                song_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (slang_term_id) REFERENCES slang_terms(id) ON DELETE CASCADE,
                FOREIGN KEY (song_id) REFERENCES songs(id) ON DELETE CASCADE,
                CHECK ((slang_term_id IS NOT NULL) OR (song_id IS NOT NULL))
            )
        ''')
        
        # Search indices
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_slang_word ON slang_terms(word)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_slang_category ON slang_terms(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_songs_artist ON songs(artist)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_songs_trending ON songs(is_trending)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_song_slang_song ON song_slang(song_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_song_slang_term ON song_slang(slang_term_id)')
        
        self.conn.commit()
        logger.info("Database initialized successfully")
    
    def insert_slang_term(self, term: Dict) -> Optional[int]:
        """Insert a slang term into the database"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO slang_terms 
                (word, definition, example, category, source, is_pg13_approved, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (
                term.get('word'),
                term.get('definition'),
                term.get('example'),
                term.get('category', 'general'),
                term.get('source', 'urban_dictionary'),
                1  # Assumed approved if inserting
            ))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            logger.warning(f"Term '{term.get('word')}' already exists: {e}")
            # Update existing term
            cursor.execute('''
                UPDATE slang_terms 
                SET definition = ?, example = ?, category = ?, updated_at = CURRENT_TIMESTAMP
                WHERE word = ?
            ''', (
                term.get('definition'),
                term.get('example'),
                term.get('category', 'general'),
                term.get('word')
            ))
            self.conn.commit()
            cursor.execute('SELECT id FROM slang_terms WHERE word = ?', (term.get('word'),))
            row = cursor.fetchone()
            return row[0] if row else None
        except Exception as e:
            logger.error(f"Error inserting slang term: {e}")
            return None
    
    def insert_song(self, song: Dict) -> Optional[int]:
        """Insert a song into the database"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO songs 
                (title, artist, lyrics, url, genre, scraped_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (
                song.get('title'),
                song.get('artist'),
                song.get('lyrics'),
                song.get('url'),
                song.get('genre', 'hip-hop'),
                datetime.fromtimestamp(song.get('scraped_at')) if song.get('scraped_at') else None
            ))
            self.conn.commit()
            return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error inserting song: {e}")
            return None
    
    def link_song_slang(self, song_id: int, slang_term_id: int, line_number: int = None, 
                       lyric_excerpt: str = None, context: str = None):
        """Link a slang term to a song"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO song_slang 
                (song_id, slang_term_id, line_number, lyric_excerpt, context)
                VALUES (?, ?, ?, ?, ?)
            ''', (song_id, slang_term_id, line_number, lyric_excerpt, context))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Error linking song-slang: {e}")
    
    def search_slang(self, query: str, category: str = None, limit: int = 50) -> List[Dict]:
        """Search for slang terms"""
        cursor = self.conn.cursor()
        
        if category:
            cursor.execute('''
                SELECT * FROM slang_terms 
                WHERE (word LIKE ? OR definition LIKE ?) 
                AND category = ? 
                AND is_pg13_approved = 1
                ORDER BY word
                LIMIT ?
            ''', (f'%{query}%', f'%{query}%', category, limit))
        else:
            cursor.execute('''
                SELECT * FROM slang_terms 
                WHERE (word LIKE ? OR definition LIKE ?) 
                AND is_pg13_approved = 1
                ORDER BY word
                LIMIT ?
            ''', (f'%{query}%', f'%{query}%', limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_slang_by_word(self, word: str) -> Optional[Dict]:
        """Get a slang term by exact word match"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM slang_terms WHERE word = ? AND is_pg13_approved = 1', (word,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_songs_using_slang(self, slang_term_id: int) -> List[Dict]:
        """Get all songs that use a specific slang term"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT s.*, ss.line_number, ss.lyric_excerpt, ss.context
            FROM songs s
            JOIN song_slang ss ON s.id = ss.song_id
            WHERE ss.slang_term_id = ?
            ORDER BY s.created_at DESC
        ''', (slang_term_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_slang_in_song(self, song_id: int) -> List[Dict]:
        """Get all slang terms used in a specific song"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT st.*, ss.line_number, ss.lyric_excerpt, ss.context
            FROM slang_terms st
            JOIN song_slang ss ON st.id = ss.slang_term_id
            WHERE ss.song_id = ?
            ORDER BY ss.line_number
        ''', (song_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_trending_songs(self, limit: int = 20) -> List[Dict]:
        """Get trending songs"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM songs 
            WHERE is_trending = 1 
            ORDER BY trending_position ASC, created_at DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def apply_migration(self, migration_name: str, sql_statements: List[str]) -> bool:
        """
        Apply a migration to the database
        
        Args:
            migration_name: Name of the migration
            sql_statements: List of SQL statements to execute
            
        Returns:
            True if migration was applied successfully
        """
        try:
            cursor = self.conn.cursor()
            
            # Check if migration already applied
            cursor.execute('SELECT id FROM migrations WHERE name = ?', (migration_name,))
            if cursor.fetchone():
                logger.info(f"Migration '{migration_name}' already applied")
                return True
            
            # Execute migration statements
            for statement in sql_statements:
                cursor.execute(statement)
            
            # Record migration
            cursor.execute('INSERT INTO migrations (name) VALUES (?)', (migration_name,))
            self.conn.commit()
            
            logger.info(f"Migration '{migration_name}' applied successfully")
            return True
        except Exception as e:
            logger.error(f"Error applying migration '{migration_name}': {e}")
            self.conn.rollback()
            return False
    
    def get_applied_migrations(self) -> List[str]:
        """Get list of applied migrations"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT name FROM migrations ORDER BY applied_at')
        rows = cursor.fetchall()
        return [row[0] for row in rows]
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
