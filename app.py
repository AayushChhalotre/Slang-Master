"""
Backend API for Slang Master
FastAPI-based REST API for slang search, song lookup, and content management
"""

from fastapi import FastAPI, HTTPException, Query, Depends, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
import logging
import sqlite3
from datetime import datetime, timedelta

from database import Database
from content_filter import PG13ContentFilter
from config import Config
from security import SecurityManager, PasswordValidator, create_security_manager
from middleware import (
    LoggingMiddleware,
    ErrorHandlingMiddleware,
    RequestValidationMiddleware,
    SecurityHeadersMiddleware,
    setup_logging
)
from migrations.runner import run_all_migrations
from caching import get_cache, invalidate_cache, CACHE_KEYS

# Setup logging
setup_logging(Config.LOG_LEVEL, Config.LOG_FORMAT)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=Config.API_TITLE,
    description=Config.API_DESCRIPTION,
    version=Config.API_VERSION,
    debug=Config.DEBUG
)

# Add middleware (order matters)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RequestValidationMiddleware)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=Config.CORS_ALLOW_CREDENTIALS,
    allow_methods=Config.CORS_ALLOW_METHODS,
    allow_headers=Config.CORS_ALLOW_HEADERS,
)

# Validate configuration
if not Config.validate():
    logger.warning("Configuration validation failed. Check environment variables.")

# Database instance
db = Database(Config.get_database_path())

# Run migrations on startup
logger.info("Running database migrations...")
run_all_migrations(db)

# Content filter instance
content_filter = PG13ContentFilter()

# Security manager
security_manager = create_security_manager(Config.SECRET_KEY, Config.ACCESS_TOKEN_EXPIRE_HOURS)

# Security
security = HTTPBearer(auto_error=False)

# Constants
AUTH_REQUIRED_MSG = "Authentication required"


def verify_token(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[int]:
    """Verify user token and return user ID"""
    if not credentials:
        return None
    
    try:
        payload = security_manager.verify_token(credentials.credentials)
        if payload:
            return payload.get("user_id")
    except Exception as e:
        logger.warning(f"Token verification failed: {e}")
    
    return None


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
    cache = get_cache()
    
    # Try to get from cache
    cached = cache.get(CACHE_KEYS['categories'])
    if cached is not None:
        return {"categories": cached}
    
    cursor = db.conn.cursor()
    cursor.execute('SELECT DISTINCT category FROM slang_terms WHERE category IS NOT NULL ORDER BY category')
    categories = [row[0] for row in cursor.fetchall()]
    
    # Cache for 1 hour
    cache.set(CACHE_KEYS['categories'], categories, ttl=3600)
    
    return {"categories": categories}


@app.get("/api/slang/advanced-search")
async def advanced_search_slang(
    q: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    sort_by: str = Query("relevance", description="Sort by: relevance, alphabetical, trending"),
    limit: int = Query(50, ge=1, le=100)
):
    """Advanced search with filters and sorting"""
    try:
        cursor = db.conn.cursor()
        
        query = """
            SELECT st.*, COUNT(ss.id) as usage_count
            FROM slang_terms st
            LEFT JOIN song_slang ss ON st.id = ss.slang_term_id
            WHERE (st.word LIKE ? OR st.definition LIKE ?)
            AND st.is_pg13_approved = 1
        """
        params = [f'%{q}%', f'%{q}%']
        
        if category:
            query += " AND st.category = ?"
            params.append(category)
        
        query += " GROUP BY st.id"
        
        if sort_by == "alphabetical":
            query += " ORDER BY st.word ASC"
        elif sort_by == "trending":
            query += " ORDER BY usage_count DESC"
        else:  # relevance
            query += " ORDER BY st.word ASC"
        
        query += f" LIMIT {limit}"
        
        cursor.execute(query, params)
        results = [dict(row) for row in cursor.fetchall()]
        
        return {
            "query": q,
            "category": category,
            "sort_by": sort_by,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        logger.error(f"Error in advanced search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analytics/trending")
async def get_trending_analytics(
    days: int = Query(7, ge=1, le=90),
    limit: int = Query(20, ge=1, le=100)
):
    """Get trending slang terms and analytics"""
    try:
        cache = get_cache()
        cache_key = f"{CACHE_KEYS['trending_terms']}:{limit}"
        
        # Try to get from cache
        cached = cache.get(cache_key)
        if cached is not None:
            return cached
        
        cursor = db.conn.cursor()
        
        # Get most used slang terms
        cursor.execute(f'''
            SELECT st.*, COUNT(ss.id) as usage_count
            FROM slang_terms st
            LEFT JOIN song_slang ss ON st.id = ss.slang_term_id
            GROUP BY st.id
            ORDER BY usage_count DESC
            LIMIT ?
        ''', (limit,))
        
        trending_terms = [dict(row) for row in cursor.fetchall()]
        
        # Get trending songs
        cursor.execute(f'''
            SELECT * FROM songs
            WHERE is_trending = 1
            ORDER BY trending_position ASC
            LIMIT ?
        ''', (limit,))
        
        trending_songs = [dict(row) for row in cursor.fetchall()]
        
        result = {
            "trending_terms": trending_terms,
            "trending_songs": trending_songs,
            "period_days": days
        }
        
        # Cache for 30 minutes
        cache.set(cache_key, result, ttl=1800)
        
        return result
    except Exception as e:
        logger.error(f"Error getting trending analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/collections")
async def get_user_collections(user_id: Optional[int] = Depends(verify_token)):
    """Get user's saved collections"""
    if not user_id:
        return {"collections": []}
    
    try:
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT DISTINCT 
                'favorites' as name,
                'Your favorite slang terms' as description,
                COUNT(*) as count
            FROM user_favorites
            WHERE user_id = ? AND slang_term_id IS NOT NULL
            GROUP BY user_id
        ''', (user_id,))
        
        row = cursor.fetchone()
        if row:
            collections = [dict(row)]
        else:
            collections = []
        
        return {"collections": collections}
    except Exception as e:
        logger.error(f"Error getting collections: {e}")
        raise HTTPException(status_code=500, detail=str(e))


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
async def register_user(data: dict, request: Request):
    """Register a new user"""
    try:
        email = data.get('email')
        username = data.get('username')
        password = data.get('password')
        
        # Validation
        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        if not username:
            raise HTTPException(status_code=400, detail="Username is required")
        
        # Validate password strength
        is_valid, error_msg = PasswordValidator.validate(
            password,
            min_length=Config.MIN_PASSWORD_LENGTH
        )
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Hash password
        password_hash = security_manager.hash_password(password)
        
        cursor = db.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (email, username, password_hash)
                VALUES (?, ?, ?)
            ''', (email, username, password_hash))
            db.conn.commit()
            user_id = cursor.lastrowid
            
            # Log audit
            cursor.execute('''
                INSERT INTO audit_logs (user_id, action, resource_type, details, ip_address)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, "user_registered", "user", f"New user: {username}", request.client.host))
            db.conn.commit()
            
            return {
                "success": True,
                "user_id": user_id,
                "message": "User registered successfully"
            }
        except sqlite3.IntegrityError:
            raise HTTPException(status_code=409, detail="Email or username already exists")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering user: {e}")
        raise HTTPException(status_code=500, detail="Error registering user")


@app.post("/api/auth/login")
async def login_user(data: dict, request: Request):
    """Login user and return JWT token"""
    try:
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password are required")
        
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT id, username, password_hash, is_premium, premium_expires_at
            FROM users
            WHERE email = ?
        ''', (email,))
        
        row = cursor.fetchone()
        if not row:
            logger.warning(f"Login attempt with non-existent email: {email}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        user_id, username, password_hash, is_premium, premium_expires = row
        
        # Verify password
        if not security_manager.verify_password(password, password_hash):
            logger.warning(f"Failed login attempt for user: {email}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Generate JWT token
        token = security_manager.generate_token(user_id, email)
        refresh_token = security_manager.generate_refresh_token()
        expires_at = security_manager.get_token_expiry()
        
        # Store session
        cursor.execute('''
            INSERT INTO user_sessions (user_id, token, refresh_token, expires_at, ip_address, user_agent)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, token, refresh_token, expires_at, request.client.host, request.headers.get("user-agent")))
        
        # Log audit
        cursor.execute('''
            INSERT INTO audit_logs (user_id, action, resource_type, details, ip_address)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, "user_login", "user", f"Login successful", request.client.host))
        db.conn.commit()
        
        return {
            "success": True,
            "access_token": token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": Config.ACCESS_TOKEN_EXPIRE_HOURS * 3600,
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
        raise HTTPException(status_code=500, detail="Error during login")


@app.post("/api/auth/refresh")
async def refresh_token(data: dict, request: Request):
    """Refresh expired access token using refresh token"""
    try:
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            raise HTTPException(status_code=400, detail="Refresh token is required")
        
        cursor = db.conn.cursor()
        cursor.execute('''
            SELECT user_id, expires_at FROM user_sessions
            WHERE refresh_token = ?
        ''', (refresh_token,))
        
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        user_id, expires_at = row
        
        # Check if refresh token is still valid
        if datetime.fromisoformat(expires_at) < datetime.now():
            raise HTTPException(status_code=401, detail="Refresh token expired")
        
        # Get user info
        cursor.execute('SELECT email FROM users WHERE id = ?', (user_id,))
        user_row = cursor.fetchone()
        
        if not user_row:
            raise HTTPException(status_code=404, detail="User not found")
        
        email = user_row[0]
        
        # Generate new access token
        new_token = security_manager.generate_token(user_id, email)
        new_expires = security_manager.get_token_expiry()
        
        # Update session
        cursor.execute('''
            UPDATE user_sessions
            SET token = ?, expires_at = ?, last_activity_at = CURRENT_TIMESTAMP
            WHERE refresh_token = ?
        ''', (new_token, new_expires, refresh_token))
        db.conn.commit()
        
        return {
            "success": True,
            "access_token": new_token,
            "token_type": "bearer",
            "expires_in": Config.ACCESS_TOKEN_EXPIRE_HOURS * 3600
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing token: {e}")
        raise HTTPException(status_code=500, detail="Error refreshing token")


@app.post("/api/auth/logout")
async def logout_user(user_id: Optional[int] = Depends(verify_token), request: Request = None):
    """Logout user and invalidate token"""
    if not user_id:
        raise HTTPException(status_code=401, detail=AUTH_REQUIRED_MSG)
    
    try:
        cursor = db.conn.cursor()
        
        # Get the token from header
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            
            # Delete session
            cursor.execute('DELETE FROM user_sessions WHERE token = ?', (token,))
            
            # Log audit
            cursor.execute('''
                INSERT INTO audit_logs (user_id, action, resource_type, details, ip_address)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, "user_logout", "user", "User logged out", request.client.host))
            db.conn.commit()
        
        return {"success": True, "message": "Logged out successfully"}
    except Exception as e:
        logger.error(f"Error logging out: {e}")
        raise HTTPException(status_code=500, detail="Error logging out")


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


@app.post("/api/payments/create-checkout")
async def create_checkout_session(data: dict, user_id: Optional[int] = Depends(verify_token)):
    """Create a Stripe checkout session for premium subscription"""
    if not user_id:
        raise HTTPException(status_code=401, detail=AUTH_REQUIRED_MSG)
    
    try:
        tier = data.get('tier', 'pro')  # 'pro' or 'premium'
        
        # Define pricing for each tier
        pricing = {
            'pro': {
                'price': 999,  # $9.99 in cents
                'name': 'Slang Master Pro',
                'duration_months': 1
            },
            'premium': {
                'price': 2499,  # $24.99 in cents
                'name': 'Slang Master Premium',
                'duration_months': 1
            }
        }
        
        if tier not in pricing:
            raise HTTPException(status_code=400, detail="Invalid tier")
        
        tier_info = pricing[tier]
        
        # Get user email
        cursor = db.conn.cursor()
        cursor.execute('SELECT email FROM users WHERE id = ?', (user_id,))
        user_row = cursor.fetchone()
        if not user_row:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_email = user_row[0]
        
        # Create Stripe session (placeholder - requires STRIPE_SECRET_KEY env var)
        stripe_key = os.getenv('STRIPE_SECRET_KEY')
        if not stripe_key:
            logger.warning("STRIPE_SECRET_KEY not configured")
            # For demo, return a mock response
            return {
                "success": True,
                "checkout_url": f"/checkout?tier={tier}&user={user_id}",
                "message": "Stripe not configured - demo mode"
            }
        
        import stripe as stripe_lib
        stripe_lib.api_key = stripe_key
        
        try:
            session = stripe_lib.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': tier_info['name'],
                            'description': f"Monthly subscription for {tier_info['name']}"
                        },
                        'unit_amount': tier_info['price'],
                        'recurring': {
                            'interval': 'month',
                            'interval_count': 1
                        }
                    },
                    'quantity': 1
                }],
                mode='subscription',
                customer_email=user_email,
                client_reference_id=str(user_id),
                metadata={
                    'user_id': user_id,
                    'tier': tier
                },
                success_url=f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/payment-success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/pricing"
            )
            
            return {
                "success": True,
                "checkout_url": session.url,
                "session_id": session.id
            }
        except Exception as stripe_error:
            logger.error(f"Stripe error: {stripe_error}")
            raise HTTPException(status_code=500, detail="Payment processing error")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating checkout session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/payments/webhook")
async def handle_stripe_webhook(request: Request):
    """Handle Stripe webhook events for payment confirmation"""
    try:
        webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
        if not webhook_secret:
            logger.warning("STRIPE_WEBHOOK_SECRET not configured")
            return {"received": True}
        
        payload = await request.body()
        sig_header = request.headers.get('stripe-signature')
        
        import stripe as stripe_lib
        
        try:
            event = stripe_lib.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe_lib.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")
        
        # Handle different event types
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            user_id = int(session.get('client_reference_id', 0))
            tier = session.get('metadata', {}).get('tier', 'pro')
            
            if user_id:
                # Update user premium status
                duration_months = 1
                expires_at = datetime.now() + timedelta(days=duration_months * 30)
                
                cursor = db.conn.cursor()
                cursor.execute('''
                    UPDATE users
                    SET is_premium = 1, premium_expires_at = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (expires_at, user_id))
                db.conn.commit()
                
                logger.info(f"Premium subscription activated for user {user_id}")
        
        elif event['type'] == 'customer.subscription.deleted':
            # Handle subscription cancellation
            pass
        
        return {"received": True}
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return {"received": True}  # Return 200 anyway for Stripe


@app.on_event("startup")
async def startup_event():
    """Handle startup events"""
    logger.info("Starting Slang Master API...")
    logger.info(f"Environment: {Config.ENV}")
    logger.info(f"Debug mode: {Config.DEBUG}")
    logger.info(f"Configuration: {Config.to_dict()}")


@app.on_event("shutdown")
async def shutdown_event():
    """Handle shutdown events"""
    logger.info("Shutting down Slang Master API...")
    db.close()


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {Config.HOST}:{Config.PORT}")
    
    uvicorn.run(
        app,
        host=Config.HOST,
        port=Config.PORT,
        log_level=Config.LOG_LEVEL.lower()
    )
