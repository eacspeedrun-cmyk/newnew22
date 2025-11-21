# Railway Deployment Guide

## Quick Setup Steps:

1. **Connect to Railway:**
   - Go to [railway.app](https://railway.app)
   - Sign up/login with GitHub
   - Click "New Project"
   - Select "Deploy from GitHub repo"

2. **Set Environment Variables:**
   - In Railway dashboard, go to your service
   - Click on "Variables" tab
   - Add: `DISCORD_BOT_TOKEN` = your bot token

3. **Deploy:**
   - Railway will automatically detect Python
   - It will install dependencies from `requirements.txt`
   - Bot will start automatically

## Files Created:
- ✅ `requirements.txt` - Python dependencies
- ✅ `Procfile` - Start command for Railway
- ✅ `railway.json` - Railway configuration
- ✅ `.gitignore` - Excludes .env file

## Important Notes:
- ⚠️ Never commit your `.env` file to GitHub
- ✅ Your bot token should be set in Railway's environment variables
- ✅ Railway will auto-restart your bot if it crashes
- ✅ Check logs in Railway dashboard if bot doesn't start

## Troubleshooting:
- If bot doesn't start, check Railway logs
- Make sure `DISCORD_BOT_TOKEN` is set correctly
- Verify Python version (Railway auto-detects, but you can specify in `runtime.txt` if needed)

