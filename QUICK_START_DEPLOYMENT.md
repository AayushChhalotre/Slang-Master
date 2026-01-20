# Quick Start: Free Platform Deployment Guide

## 🆓 Free Platform Options

### **Recommended Setup (100% Free)**

#### Backend: **Render.com** (Recommended)
- ✅ **Free Tier**: 750 hours/month (enough for 24/7 operation)
- ✅ **Free PostgreSQL database** included
- ✅ Easy GitHub integration
- ✅ Automatic deployments
- ⚠️ Spins down after 15 min inactivity (wakes on request)

**Alternative**: Railway.app
- ✅ $5 free credit monthly (usually enough for small apps)
- ✅ No spin-down
- ⚠️ Credit-based pricing after free tier

#### Frontend: **Vercel** (Recommended)
- ✅ **Unlimited** free deployments
- ✅ Perfect for Next.js (made by Next.js creators)
- ✅ Automatic HTTPS & CDN
- ✅ Preview deployments for every PR
- ✅ Zero configuration needed

**Alternative**: Netlify
- ✅ 100GB bandwidth/month free
- ✅ Good Next.js support
- ✅ Form handling included

---

## 🚀 Step-by-Step Deployment

### **Step 1: Prepare Your Code**

1. **Ensure your code is on GitHub**:
   ```bash
   # If not already on GitHub, create a repo and push:
   git init
   git add .
   git commit -m "Initial commit - Slang Master MVP"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/slang-master.git
   git push -u origin main
   ```

2. **Verify these files exist**:
   - ✅ `Procfile` (for backend)
   - ✅ `runtime.txt` (for backend)
   - ✅ `requirements.txt` (for backend)
   - ✅ `frontend/package.json` (for frontend)
   - ✅ `vercel.json` (for frontend)

---

### **Step 2: Deploy Backend (Render.com)**

1. **Sign up**: Go to [render.com](https://render.com) and create free account

2. **Create Web Service**:
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the `slang-master` repo

3. **Configure Settings**:
   ```
   Name: slang-master-api
   Environment: Python 3
   Region: Choose closest to you
   Branch: main
   Root Directory: (leave empty - root is fine)
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn app:app --host 0.0.0.0 --port $PORT
   ```

4. **Add Environment Variables** (optional):
   - `PORT`: (auto-set by Render)
   - `DATABASE_PATH`: `slang_master.db` (default)

5. **Click "Create Web Service"** - Deployment starts automatically!

6. **Wait for deployment** (~5-10 minutes first time)

7. **Copy your backend URL** (e.g., `https://slang-master-api.onrender.com`)

---

### **Step 3: Deploy Frontend (Vercel)**

1. **Sign up**: Go to [vercel.com](https://vercel.com) and create free account

2. **Import Project**:
   - Click "Add New..." → "Project"
   - Import from GitHub
   - Select your `slang-master` repository

3. **Configure Project**:
   ```
   Framework Preset: Next.js (auto-detected)
   Root Directory: frontend
   Build Command: npm run build (auto-detected)
   Output Directory: .next (auto-detected)
   Install Command: npm install (auto-detected)
   ```

4. **Add Environment Variables**:
   ```
   NEXT_PUBLIC_API_URL = https://slang-master-api.onrender.com
   ```
   (Use the backend URL from Step 2)

5. **Click "Deploy"** - Takes ~2-3 minutes!

6. **Copy your frontend URL** (e.g., `https://slang-master.vercel.app`)

---

### **Step 4: Populate Database**

After both are deployed, you need to populate the database with data:

#### Option A: Using Render Shell (Recommended)

1. Go to Render dashboard → Your web service
2. Click "Shell" tab
3. Run these commands:
   ```bash
   # First, scrape some data (optional - you can skip if you have JSON files)
   python slang_scraper.py
   python genius_scraper.py
   
   # Then populate database
   python scripts/populate_database.py
   python scripts/link_song_slang.py
   ```

#### Option B: Local Setup Then Upload

1. **Run scrapers locally**:
   ```bash
   cd "Slang Master"
   python slang_scraper.py  # Creates slang_terms.json
   python genius_scraper.py  # Creates genius_songs.json
   ```

2. **Upload JSON files to Render**:
   - Use Render's file upload or
   - Commit JSON files to GitHub (they'll be in the repo)

3. **Run populate scripts via Render Shell**:
   ```bash
   python scripts/populate_database.py
   python scripts/link_song_slang.py
   ```

---

### **Step 5: Test Your Deployment**

1. **Test Backend**:
   - Visit: `https://your-backend-url.onrender.com/api/health`
   - Should return: `{"status": "healthy", "database": "connected"}`

2. **Test Frontend**:
   - Visit your Vercel URL
   - Try searching for a slang term
   - Check if trending songs load

3. **Test API Endpoints**:
   - `https://your-backend-url.onrender.com/api/slang/search?q=cap`
   - `https://your-backend-url.onrender.com/api/songs/trending`

---

## 🔧 Troubleshooting

### Backend Issues

**Problem**: Backend spins down after inactivity
- **Solution**: Use a free uptime monitor like [UptimeRobot](https://uptimerobot.com) to ping your API every 5 minutes
- Or upgrade to Render's paid tier ($7/month) for always-on

**Problem**: Database not found
- **Solution**: Check `DATABASE_PATH` environment variable
- Database file is created automatically on first run

**Problem**: Build fails
- **Solution**: Check Render logs for Python version issues
- Ensure `requirements.txt` has all dependencies

### Frontend Issues

**Problem**: API calls fail (CORS errors)
- **Solution**: Backend CORS is already configured in `app.py` to allow all origins
- Check that `NEXT_PUBLIC_API_URL` is set correctly in Vercel

**Problem**: Build fails
- **Solution**: Check Vercel build logs
- Ensure `frontend/package.json` has all dependencies
- Try clearing Vercel cache and redeploying

---

## 📊 Free Tier Limits

### Render (Backend)
- ✅ 750 hours/month (enough for 24/7)
- ✅ 512MB RAM
- ✅ Free PostgreSQL (90 days, then $7/month or export data)
- ⚠️ Spins down after 15 min inactivity

### Vercel (Frontend)
- ✅ Unlimited deployments
- ✅ 100GB bandwidth/month
- ✅ Automatic HTTPS
- ✅ No spin-down

---

## 🎯 Next Steps After Deployment

1. **Set up domain** (optional):
   - Vercel: Add custom domain in project settings
   - Render: Add custom domain in service settings

2. **Set up monitoring**:
   - Use [UptimeRobot](https://uptimerobot.com) (free) to monitor backend
   - Set up Vercel Analytics (free tier available)

3. **Add Google Analytics**:
   - Get GA4 tracking ID
   - Add to Vercel env: `NEXT_PUBLIC_GA_ID`

4. **Schedule data updates**:
   - Use Render Cron Jobs (paid) or
   - External cron service like [cron-job.org](https://cron-job.org) (free)
   - Schedule: `python slang_scraper.py` and `python genius_scraper.py` weekly

5. **Set up error tracking**:
   - [Sentry](https://sentry.io) has free tier
   - Or use Render/Vercel built-in logs

---

## 💰 Cost Summary

**Total Monthly Cost: $0** (if staying on free tiers)

- Backend: $0 (Render free tier)
- Frontend: $0 (Vercel free tier)
- Database: $0 (SQLite) or $0 for 90 days (PostgreSQL free tier)
- Domain: ~$1-15/year (optional)

**When you might need to pay**:
- Render PostgreSQL after 90 days: $7/month (or switch to SQLite)
- Render always-on: $7/month (or use uptime monitor)
- Custom domain: $1-15/year

---

## ✅ Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Render account created
- [ ] Backend deployed on Render
- [ ] Backend URL copied
- [ ] Vercel account created
- [ ] Frontend deployed on Vercel
- [ ] `NEXT_PUBLIC_API_URL` set in Vercel
- [ ] Database populated with data
- [ ] Backend health check passes
- [ ] Frontend loads correctly
- [ ] Search functionality works
- [ ] Trending songs display

---

## 🆘 Need Help?

If you encounter issues:
1. Check Render/Vercel deployment logs
2. Verify environment variables are set
3. Test API endpoints directly
4. Check browser console for frontend errors
5. Review the main `DEPLOYMENT.md` for detailed info

Good luck with your deployment! 🚀
