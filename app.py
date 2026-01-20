"""
Backend API for Slang Master
FastAPI-based REST API for slang search, song lookup, and content management
"""

from fastapi import FastAPI, HTTPException, Query, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
import logging
from database import Database
from content_filter import PG13ContentFilter
import os
import hashlib
import secrets
import sqlite3
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Slang Master API",
    description="PG-13 Hip-Hop Slang Learning Platform API",
    version="1.0.0"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database instance
db = Database()

# Content filter instance
content_filter = PG13ContentFilter()

# Security
security = HTTPBearer(auto_error=False)

# Constants
AUTH_REQUIRED_MSG = "Authentication required"

def hash_password(password: str) -> str:
    """Simple password hashing (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_token(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[int]:
    """Verify user token (simplified - use JWT in production)"""
    if not credentials:
        return None
    # In production, verify JWT token here
    # For MVP, we'll use simple token validation
    return None  # Placeholder


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "Slang Master API",
        "version": "1.0.0",
        "description": "PG-13 Hip-Hop Slang Learning Platform"
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "database": "connected"}


@app.get("/api/slang/search")
async def search_slang(
    q: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(50, ge=1, le=100, description="Maximum results")
):
    """Search for slang terms"""
    try:
        results = db.search_slang(q, category, limit)
        return {
            "query": q,
            "category": category,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        logger.error(f"Error searching slang: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/slang/{word}")
async def get_slang_by_word(word: str):
    """Get a specific slang term by word"""
    try:
        term = db.get_slang_by_word(word)
        if not term:
            raise HTTPException(status_code=404, detail=f"Slang term '{word}' not found")
        
        # Get songs using this slang
        songs = db.get_songs_using_slang(term['id'])
        
        return {
            "term": dict(term),
            "songs_using": songs,
            "song_count": len(songs)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting slang term: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/slang/categories")
async def get_categories():
    """Get all available slang categories"""
    cursor = db.conn.cursor()
    cursor.execute('SELECT DISTINCT category FROM slang_terms WHERE category IS NOT NULL ORDER BY category')
    categories = [row[0] for row in cursor.fetchall()]
    return {"categories": categories}


@app.get("/api/songs/trending")
async def get_trending_songs(limit: int = Query(20, ge=1, le=100)):
    """Get trending hip-hop songs"""
    try:
        songs = db.get_trending_songs(limit)
        return {
            "songs": songs,
            "count": len(songs)
        }
    except Exception as e:
        logger.error(f"Error getting trending songs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/songs/{song_id}")
async def get_song(song_id: int):
    """Get a specific song with its slang terms"""
    try:
        cursor = db.conn.cursor()
        cursor.execute('SELECT * FROM songs WHERE id = ?', (song_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail=f"Song with id {song_id} not found")
        
        song = dict(row)
        
        # Get slang terms in this song
        slang_terms = db.get_slang_in_song(song_id)
        
        return {
            "song": song,
            "slang_terms": slang_terms,
            "slang_count": len(slang_terms)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting song: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/songs/{song_id}/slang")
async def get_slang_in_song(song_id: int):
    """Get all slang terms used in a song"""
    try:
        slang_terms = db.get_slang_in_song(song_id)
        return {
            "song_id": song_id,
            "slang_terms": slang_terms,
            "count": len(slang_terms)
        }
    except Exception as e:
        logger.error(f"Error getting slang in song: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/admin/slang")
async def add_slang_term(term: dict):
    """Add a new slang term (admin endpoint)"""
    try:
        # Filter the term first
        is_allowed, reason = content_filter.filter_term(term)
        if not is_allowed:
            raise HTTPException(status_code=400, detail=f"Content not allowed: {reason}")
        
        # Categorize
        category = content_filter.categorize_term(term)
        term['category'] = category
        
        # Insert into database
        term_id = db.insert_slang_term(term)
        
        if term_id:
            return {
                "success": True,
                "term_id": term_id,
                "message": "Slang term added successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to add slang term")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding slang term: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/admin/song")
async def add_song(song: dict):
    """Add a new song (admin endpoint)"""
    try:
        song_id = db.insert_song(song)
        
        if song_id:
            return {
                "success": True,
                "song_id": song_id,
                "message": "Song added successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to add song")
    except Exception as e:
        logger.error(f"Error adding song: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/admin/link")
async def link_song_slang(data: dict):
    """Link a slang term to a song (admin endpoint)"""
    try:
        song_id = data.get('song_id')
        slang_term_id = data.get('slang_term_id')
        line_number = data.get('line_number')
        lyric_excerpt = data.get('lyric_excerpt')
        context = data.get('context')
        
        if not song_id or not slang_term_id:
            raise HTTPException(status_code=400, detail="song_id and slang_term_id are required")
        
        db.link_song_slang(song_id, slang_term_id, line_number, lyric_excerpt, context)
        
        return {
            "success": True,
            "message": "Song-slang link created successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error linking song-slang: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# User Authentication Endpoints
@app.post("/api/auth/register")
async def register_user(data: dict):
    """Register a new user"""
    try:
        email = data.get('email')
        username = data.get('username')
        password = data.get('password')
        
        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        password_hash = hash_password(password)
        
        cursor = db.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (email, username, password_hash)
                VALUES (?, ?, ?)
            ''', (email, username, password_hash))
            db.conn.commit()
            user_id = cursor.lastrowid
            
            return {
                "success": True,
                "user_id": user_id,
                "message": "User registered successfully"
            }
        except sqlite3.IntegrityError:
            raise HTTPException(status_code=400, detail="Email or username already exists")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/auth/login")
async def login_user(data: dict):
    """Login user and return token"""
    try:
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        password_hash = hash_password(password)
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT id, username, is_premium, premium_expires_at
            FROM users
            WHERE email = ? AND password_hash = ?
        ''', (email, password_hash))
        
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        user_id, username, is_premium, premium_expires = row
        
        # Generate simple token (use JWT in production)
        token = secrets.token_urlsafe(32)
        
        return {
            "success": True,
            "token": token,  # In production, use JWT
            "user": {
                "id": user_id,
                "username": username,
                "email": email,
                "is_premium": bool(is_premium),
                "premium_expires_at": premium_expires
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error logging in: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/user/favorites")
async def get_user_favorites(user_id: Optional[int] = Depends(verify_token)):
    """Get user's favorite slang terms and songs"""
    if not user_id:
        raise HTTPException(status_code=401, detail=AUTH_REQUIRED_MSG)
    
    try:
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT st.*, uf.created_at as favorited_at
            FROM user_favorites uf
            JOIN slang_terms st ON uf.slang_term_id = st.id
            WHERE uf.user_id = ?
        ''', (user_id,))
        slang_favorites = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute('''
            SELECT s.*, uf.created_at as favorited_at
            FROM user_favorites uf
            JOIN songs s ON uf.song_id = s.id
            WHERE uf.user_id = ?
        ''', (user_id,))
        song_favorites = [dict(row) for row in cursor.fetchall()]
        
        return {
            "slang_terms": slang_favorites,
            "songs": song_favorites
        }
    except Exception as e:
        logger.error(f"Error getting favorites: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/user/favorites/slang/{term_id}")
async def add_slang_favorite(term_id: int, user_id: Optional[int] = Depends(verify_token)):
    """Add slang term to favorites"""
    if not user_id:
        raise HTTPException(status_code=401, detail=AUTH_REQUIRED_MSG)
    
    try:
        cursor = db.conn.cursor()
        cursor.execute('''
            INSERT OR IGNORE INTO user_favorites (user_id, slang_term_id)
            VALUES (?, ?)
        ''', (user_id, term_id))
        db.conn.commit()
        
        return {"success": True, "message": "Added to favorites"}
    except Exception as e:
        logger.error(f"Error adding favorite: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/user/favorites/slang/{term_id}")
async def remove_slang_favorite(term_id: int, user_id: Optional[int] = Depends(verify_token)):
    """Remove slang term from favorites"""
    if not user_id:
        raise HTTPException(status_code=401, detail=AUTH_REQUIRED_MSG)
    
    try:
        cursor = db.conn.cursor()
        cursor.execute('''
            DELETE FROM user_favorites
            WHERE user_id = ? AND slang_term_id = ?
        ''', (user_id, term_id))
        db.conn.commit()
        
        return {"success": True, "message": "Removed from favorites"}
    except Exception as e:
        logger.error(f"Error removing favorite: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Premium Subscription Endpoints
@app.post("/api/premium/subscribe")
async def subscribe_premium(data: dict, user_id: Optional[int] = Depends(verify_token)):
    """Subscribe user to premium (placeholder - integrate Stripe in production)"""
    if not user_id:
        raise HTTPException(status_code=401, detail=AUTH_REQUIRED_MSG)
    
    # In production, integrate with Stripe here
    # For MVP, we'll just update the database
    try:
        duration_months = data.get('duration_months', 1)
        expires_at = datetime.now() + timedelta(days=duration_months * 30)
        
        cursor = db.conn.cursor()
        cursor.execute('''
            UPDATE users
            SET is_premium = 1, premium_expires_at = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (expires_at, user_id))
        db.conn.commit()
        
        return {
            "success": True,
            "message": "Premium subscription activated",
            "premium_expires_at": expires_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Error subscribing to premium: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/premium/status")
async def get_premium_status(user_id: Optional[int] = Depends(verify_token)):
    """Get user's premium status"""
    if not user_id:
        return {"is_premium": False, "premium_expires_at": None}
    
    try:
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT is_premium, premium_expires_at
            FROM users
            WHERE id = ?
        ''', (user_id,))
        row = cursor.fetchone()
        
        if row:
            is_premium, expires_at = row
            # Check if premium is still valid
            if expires_at:
                expires = datetime.fromisoformat(expires_at) if isinstance(expires_at, str) else expires_at
                if expires < datetime.now():
                    is_premium = False
            
            return {
                "is_premium": bool(is_premium),
                "premium_expires_at": expires_at
            }
        return {"is_premium": False, "premium_expires_at": None}
    except Exception as e:
        logger.error(f"Error getting premium status: {e}")
        return {"is_premium": False, "premium_expires_at": None}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
