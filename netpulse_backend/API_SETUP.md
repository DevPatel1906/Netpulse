# API Setup Guide for NetPulse Backend

This guide explains how to set up the required API keys for Reddit and News API integration.

## Required API Keys

### 1. Reddit API
**Required for:** Fetching real-time mentions from Reddit communities

**Setup Steps:**
1. Go to [Reddit App Preferences](https://www.reddit.com/prefs/apps)
2. Click "Create App" or "Create Another App"
3. Fill in the details:
   - **Name:** NetPulse (or any name you prefer)
   - **App Type:** Choose "script"
   - **Description:** NetPulse sentiment analysis tool
   - **About URL:** Leave blank or add your website
   - **Redirect URI:** `http://localhost:8000/` (for development)
4. Click "Create App"
5. Note down the **Client ID** (under the app name) and **Client Secret**

**Environment Variables:**
```bash
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
```

### 2. News API
**Required for:** Fetching news articles and mentions

**Setup Steps:**
1. Go to [NewsAPI.org](https://newsapi.org/)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Free tier includes 1,000 requests per day

**Environment Variables:**
```bash
NEWS_API_KEY=your_news_api_key_here
```

## Environment Configuration

### Option 1: Create .env file (Recommended)
Create a `.env` file in the `netpulse_backend` directory:

```bash
# Django Secret Key
SECRET_KEY=your-secret-key-here

# Reddit API Credentials
REDDIT_CLIENT_ID=your-reddit-client-id
REDDIT_CLIENT_SECRET=your-reddit-client-secret

# News API Key
NEWS_API_KEY=your-news-api-key

# Redis Configuration (optional for development)
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Option 2: Set Environment Variables
Set these environment variables in your system:

**Windows (PowerShell):**
```powershell
$env:REDDIT_CLIENT_ID="your_client_id"
$env:REDDIT_CLIENT_SECRET="your_client_secret"
$env:NEWS_API_KEY="your_news_api_key"
```

**Linux/Mac:**
```bash
export REDDIT_CLIENT_ID="your_client_id"
export REDDIT_CLIENT_SECRET="your_client_secret"
export NEWS_API_KEY="your_news_api_key"
```

## Testing the Setup

After setting up your API keys, you can test the integration:

```bash
cd netpulse_backend
python test_api.py
```

This will test both Reddit and News API integrations and verify that URLs are accessible.

## Features Enabled

With proper API configuration, NetPulse will:

1. **Fetch Real Reddit Data:**
   - Search across multiple subreddits (technology, business, startups, etc.)
   - Get real post content, scores, and engagement metrics
   - Generate proper Reddit URLs that redirect to actual posts
   - Analyze sentiment based on post scores and comments

2. **Fetch Real News Data:**
   - Search for news articles containing your keywords
   - Get real article content, authors, and publication dates
   - Generate proper news URLs that redirect to actual articles
   - Analyze sentiment using advanced keyword analysis

3. **Fallback to Mock Data:**
   - If APIs fail or return no results, the system falls back to realistic mock data
   - Ensures the dashboard always has content to display

## Troubleshooting

### Reddit API Issues
- **401 Unauthorized:** Check your Client ID and Client Secret
- **429 Too Many Requests:** Reddit has rate limits, wait before retrying
- **No Results:** Try different keywords or check subreddit availability

### News API Issues
- **401 Unauthorized:** Check your API key
- **429 Too Many Requests:** You've exceeded the daily limit (1,000 requests)
- **No Results:** Try different keywords or check date range

### General Issues
- **Import Errors:** Make sure all required packages are installed (`pip install -r requirements.txt`)
- **Connection Errors:** Check your internet connection and firewall settings
- **Django Errors:** Ensure Django is properly configured and the database is set up

## Security Notes

- Never commit your `.env` file to version control
- Keep your API keys secure and don't share them publicly
- Monitor your API usage to avoid rate limits
- Consider using environment-specific configurations for production

## Next Steps

After setting up the APIs:

1. Start the Django backend: `python manage.py runserver`
2. Start the frontend: `npm run dev` (in the frontend directory)
3. Search for keywords in the dashboard
4. Navigate to the sentiment page to see real data
5. Click on "View Source" links to verify they redirect to actual content
