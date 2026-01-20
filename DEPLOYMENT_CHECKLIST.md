# Deployment Checklist

Use this checklist to track your deployment progress.

## Pre-Deployment

- [ ] Code is committed to GitHub
- [ ] All files are in the repository
- [ ] Tested locally (backend and frontend work)

## Backend Deployment (Render)

- [ ] Created Render.com account
- [ ] Created new Web Service
- [ ] Connected GitHub repository
- [ ] Set build command: `pip install -r requirements.txt`
- [ ] Set start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- [ ] Deployment completed successfully
- [ ] Backend URL copied: `https://________________.onrender.com`
- [ ] Health check works: `/api/health` returns success

## Frontend Deployment (Vercel)

- [ ] Created Vercel.com account
- [ ] Imported project from GitHub
- [ ] Set root directory: `frontend`
- [ ] Added environment variable: `NEXT_PUBLIC_API_URL` = (backend URL)
- [ ] Deployment completed successfully
- [ ] Frontend URL copied: `https://________________.vercel.app`
- [ ] Frontend loads without errors

## Database Setup

- [ ] Scraped slang terms (or have `slang_terms.json`)
- [ ] Scraped songs (or have `genius_songs.json`)
- [ ] Ran `python scripts/populate_database.py` via Render Shell
- [ ] Ran `python scripts/link_song_slang.py` via Render Shell
- [ ] Verified data in database (test API endpoints)

## Testing

- [ ] Backend API responds: `/api/health`
- [ ] Search works: `/api/slang/search?q=test`
- [ ] Frontend loads homepage
- [ ] Search functionality works on frontend
- [ ] Trending songs display
- [ ] Clicking slang terms works
- [ ] Clicking songs works
- [ ] Navigation between pages works

## Post-Deployment

- [ ] Set up uptime monitoring (UptimeRobot recommended)
- [ ] Added Google Analytics (optional)
- [ ] Set up custom domain (optional)
- [ ] Scheduled data updates (optional)
- [ ] Shared the live URL!

---

## Your Deployment URLs

**Backend**: `https://________________.onrender.com`  
**Frontend**: `https://________________.vercel.app`

---

## Quick Commands Reference

### Render Shell Commands
```bash
# Check current directory
pwd

# List files
ls

# Run scraper (if JSON files don't exist)
python slang_scraper.py
python genius_scraper.py

# Populate database
python scripts/populate_database.py
python scripts/link_song_slang.py

# Check if database exists
ls -la *.db
```

### Test API Endpoints
```bash
# Health check
curl https://your-backend-url.onrender.com/api/health

# Search slang
curl https://your-backend-url.onrender.com/api/slang/search?q=cap

# Get trending songs
curl https://your-backend-url.onrender.com/api/songs/trending
```
