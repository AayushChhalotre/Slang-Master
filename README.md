# Slang Master

A PG-13 educational platform that helps people understand hip-hop slang by connecting terms to popular songs and lyrics.

## Features

- **Slang Dictionary**: Search and browse PG-13 filtered hip-hop slang terms
- **Song Integration**: View trending hip-hop songs with clickable slang annotations
- **Context Learning**: Learn slang through real song lyrics
- **Trending Songs**: Discover current hip-hop hits
- **SEO Optimized**: Individual pages for each slang term and song

## Tech Stack

- **Backend**: Python, FastAPI, SQLite
- **Frontend**: Next.js 14, React, TypeScript
- **Scraping**: BeautifulSoup4, Requests
- **Content Filtering**: Custom PG-13 filter

## Setup

### Backend Setup

1. Install Python dependencies:
```bash
cd "Slang Master"
pip install -r requirements.txt
```

2. Run the database migrations (automatic on first run):
```python
python -c "from database import Database; db = Database()"
```

3. Populate the database with scraped data:
```bash
python scripts/populate_database.py
```

4. Start the API server:
```bash
python app.py
# or
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Install Node.js dependencies:
```bash
cd frontend
npm install
```

2. Set environment variable (optional):
```bash
# Create .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Scraping Data

### Scrape Urban Dictionary

```bash
python slang_scraper.py
```

This will create `slang_terms.json` with scraped terms (filtered for PG-13 content).

### Scrape Genius.com

```bash
python genius_scraper.py
```

This will create `genius_songs.json` with lyrics and slang annotations.

## API Endpoints

- `GET /api/slang/search?q={query}` - Search slang terms
- `GET /api/slang/{word}` - Get specific slang term with songs
- `GET /api/songs/trending` - Get trending hip-hop songs
- `GET /api/songs/{id}` - Get song with slang terms
- `GET /api/slang/categories` - Get all categories

See `app.py` for full API documentation.

## Project Structure

```
Slang Master/
├── app.py                 # FastAPI backend
├── database.py            # Database models and operations
├── content_filter.py      # PG-13 content filtering
├── slang_scraper.py       # Urban Dictionary scraper
├── genius_scraper.py      # Genius.com scraper
├── requirements.txt       # Python dependencies
├── scripts/
│   └── populate_database.py  # Database population script
└── frontend/
    ├── app/
    │   ├── page.tsx       # Home page
    │   ├── slang/[word]/  # Slang term pages (SEO)
    │   └── songs/[id]/    # Song pages (SEO)
    └── package.json       # Node.js dependencies
```

## Content Filtering

The platform uses a moderate PG-13 filtering approach:
- **Allowed**: Mild language, educational context
- **Filtered**: Extreme profanity, explicit sexual content, hate speech

See `content_filter.py` for filtering rules.

## Deployment

### 🚀 Quick Start Guide

**For detailed step-by-step instructions, see [QUICK_START_DEPLOYMENT.md](./QUICK_START_DEPLOYMENT.md)**

### Recommended Free Platforms

- **Backend**: [Render.com](https://render.com) (750 hours/month free) or [Railway.app](https://railway.app)
- **Frontend**: [Vercel](https://vercel.com) (unlimited free deployments) or [Netlify](https://netlify.com)

### Quick Deployment Steps

1. **Deploy Backend (Render)**:
   - Create account → New Web Service → Connect GitHub
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - Copy backend URL

2. **Deploy Frontend (Vercel)**:
   - Create account → Import Project → Connect GitHub
   - Root Directory: `frontend`
   - Add env: `NEXT_PUBLIC_API_URL` = (your backend URL)
   - Deploy!

3. **Populate Database**:
   - Use Render Shell to run: `python scripts/populate_database.py`

See [DEPLOYMENT_CHECKLIST.md](./DEPLOYMENT_CHECKLIST.md) for a complete checklist.

## Code Review & Quality

### 🆓 Free Code Review Services

We use multiple free code review services to ensure code quality:

- **SonarCloud**: Code quality analysis (free for public repos)
- **DeepSource**: Auto-fix suggestions and security scanning (free for public repos)
- **GitHub Dependabot**: Automatic dependency updates and security alerts
- **GitHub Actions**: Automated linting and testing on every PR

### Quick Setup

1. **Enable GitHub Dependabot**:
   - Go to Settings → Security & analysis
   - Enable all security features

2. **Set up SonarCloud** (optional):
   - Sign up at [sonarcloud.io](https://sonarcloud.io)
   - Import your repository
   - Add `SONAR_TOKEN` to GitHub Secrets

3. **Set up DeepSource** (optional):
   - Sign up at [deepsource.io](https://deepsource.io)
   - Connect your repository
   - Enable auto-analysis

See [CODE_REVIEW_GUIDE.md](./CODE_REVIEW_GUIDE.md) for detailed instructions.

### Local Linting

**Python**:
```bash
ruff check .
black --check .
```

**TypeScript**:
```bash
cd frontend
npm run lint
npm run format:check
```

## Contributing

Contributions welcome! Please ensure all content passes PG-13 filtering.

Before submitting a PR:
- Run linting locally
- Ensure all tests pass
- Follow the PR template
- Request code review

## License

MIT License
