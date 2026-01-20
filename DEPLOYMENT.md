# Deployment Guide

## Backend Deployment (Railway/Render)

### Railway

1. Create account at [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your repository
4. Railway will auto-detect Python
5. Add environment variables:
   - `PORT` (usually set automatically)
   - `DATABASE_PATH` (optional, defaults to `slang_master.db`)
6. Deploy!

### Render

1. Create account at [render.com](https://render.com)
2. Click "New" → "Web Service"
3. Connect your GitHub repository
4. Settings:
   - **Name**: slang-master-api
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Add environment variables if needed
6. Deploy!

## Frontend Deployment (Vercel/Netlify)

### Vercel (Recommended for Next.js)

1. Create account at [vercel.com](https://vercel.com)
2. Click "Import Project" → Select your GitHub repo
3. Configure:
   - **Framework Preset**: Next.js
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build` (auto-detected)
   - **Output Directory**: `.next` (auto-detected)
4. Add environment variables:
   - `NEXT_PUBLIC_API_URL`: Your backend API URL
   - `NEXT_PUBLIC_GA_ID`: (Optional) Google Analytics ID
5. Deploy!

### Netlify

1. Create account at [netlify.com](https://netlify.com)
2. Click "Add new site" → "Import an existing project"
3. Connect GitHub repository
4. Build settings:
   - **Base directory**: `frontend`
   - **Build command**: `npm install && npm run build`
   - **Publish directory**: `frontend/.next`
5. Add environment variables (same as Vercel)
6. Deploy!

## Database Setup

### Option 1: SQLite (Development/Testing)
- Works out of the box
- Database file created automatically
- Not recommended for production with multiple instances

### Option 2: PostgreSQL (Production)
1. Create PostgreSQL database (Railway/Render offer this)
2. Update `database.py` to use PostgreSQL:
   ```python
   import psycopg2
   # Update connection string
   ```
3. Install `psycopg2-binary` in requirements.txt

## Environment Variables

### Backend
- `PORT`: Server port (default: 8000)
- `DATABASE_PATH`: SQLite database path

### Frontend
- `NEXT_PUBLIC_API_URL`: Backend API URL
- `NEXT_PUBLIC_GA_ID`: Google Analytics tracking ID

## Post-Deployment

1. **Populate Database**:
   - SSH into your backend server or use CLI
   - Run: `python scripts/populate_database.py`

2. **Link Songs to Slang**:
   - Run: `python scripts/link_song_slang.py`

3. **Set up Cron Jobs** (optional):
   - Schedule scraper runs to update trending songs
   - Update slang terms periodically

## Monitoring

- Check backend logs in Railway/Render dashboard
- Monitor API health: `GET /api/health`
- Set up error tracking (Sentry, etc.)

## Scaling Considerations

- Use PostgreSQL for multi-instance deployments
- Add Redis for caching
- Use CDN for static assets
- Implement rate limiting on API
- Set up database backups
