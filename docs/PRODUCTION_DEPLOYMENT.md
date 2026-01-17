# 🚀 HealthLens Production Deployment Guide

This guide walks you through deploying HealthLens to production.

---

## Prerequisites

- GitHub account (free)
- Railway account (free tier available) - [railway.app](https://railway.app)
- Apple Developer account ($99/year) - for App Store / TestFlight

---

## Part 1: Deploy Backend to Railway

### Step 1: Push Code to GitHub

If you haven't already, push your code to GitHub:

```bash
cd /Users/vamshikrishnaramasamy/CodeProjects/HealthLens
git add .
git commit -m "Prepare for production deployment"
git push origin main
```

### Step 2: Create Railway Project

1. Go to [railway.app](https://railway.app) and sign in with GitHub
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose the **HealthLens** repository
5. Railway will auto-detect Python and start building

### Step 3: Add PostgreSQL Database

1. In your Railway project dashboard, click **"+ New"**
2. Select **"Database" → "PostgreSQL"**
3. Railway automatically creates `DATABASE_URL` environment variable

### Step 4: Configure Environment Variables

In Railway dashboard, go to your app's **"Variables"** tab and add:

| Variable | Value |
|----------|-------|
| `SECRET_KEY` | Generate with: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `GEMINI_API_KEY` | Your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey) |
| `GOOGLE_CLIENT_ID` | Your Google OAuth Client ID |
| `SMTP_EMAIL` | (Optional) Your email for notifications |
| `SMTP_PASSWORD` | (Optional) App-specific password |

### Step 5: Get Your Production URL

1. In Railway dashboard, go to **Settings → Domains**
2. Click **"Generate Domain"** to get a free `.railway.app` URL
3. Example: `healthlens-production.up.railway.app`
4. Copy this URL for the next step

---

## Part 2: Update iOS App for Production

### Step 1: Update Production URL

Open `ios/HealthLens.swiftpm/App/AppSettings.swift` and update:

```swift
// Set to true when deploying to production
static let isProduction = true

// Production URL (your Railway deployment)
static let productionURL = "https://YOUR-APP-NAME.up.railway.app"
```

### Step 2: Update Google OAuth Redirect

If using Google Sign-In, you may need to add your production URL to the Google Cloud Console:
1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Edit your OAuth client
3. Add your Railway URL to "Authorized redirect URIs"

---

## Part 3: App Store / TestFlight

### Step 1: Join Apple Developer Program

1. Go to [developer.apple.com/programs](https://developer.apple.com/programs/)
2. Click **"Enroll"** and pay $99/year
3. Wait 24-48 hours for approval

### Step 2: Create App Store Connect Entry

1. Go to [appstoreconnect.apple.com](https://appstoreconnect.apple.com)
2. Click **"My Apps" → "+"** → **"New App"**
3. Fill in:
   - **Name**: HealthLens
   - **Bundle ID**: com.healthlens.app
   - **SKU**: healthlens-1

### Step 3: Archive and Upload

In Xcode:
1. Select **"Any iOS Device"** as the build target
2. Go to **Product → Archive**
3. Once complete, click **"Distribute App"**
4. Choose **"App Store Connect"**
5. Follow the prompts to upload

### Step 4: Submit for TestFlight

1. In App Store Connect, go to your app
2. Click **"TestFlight"** tab
3. Wait for Apple to process (usually 1-2 hours)
4. Add testers via email
5. Testers download via TestFlight app

---

## Part 4: Security Checklist

Before going live, verify:

- [ ] `SECRET_KEY` is a strong random string (not the default)
- [ ] `DEBUG` mode is OFF (Railway handles this)
- [ ] All API keys are in environment variables (not hardcoded)
- [ ] `.env` file is in `.gitignore`
- [ ] HTTPS is enabled (Railway provides this automatically)
- [ ] Google OAuth Client ID is configured for production URL

---

## Quick Reference: Environment Variables

```bash
# Required
SECRET_KEY=<random-32-char-string>
DATABASE_URL=<auto-provided-by-railway>
GEMINI_API_KEY=<from-google-ai-studio>

# Optional
GOOGLE_CLIENT_ID=<from-google-cloud-console>
SMTP_EMAIL=<your-email>
SMTP_PASSWORD=<app-password>
SERVER_URL=<your-railway-url>
```

---

## Troubleshooting

### Backend won't start on Railway
- Check the **"Logs"** tab in Railway dashboard
- Ensure all required environment variables are set
- Verify `requirements.txt` has all dependencies

### Database errors
- Run migrations if using Flask-Migrate
- Check `DATABASE_URL` is correctly formatted

### iOS app can't connect
- Verify `isProduction = true` in AppSettings.swift
- Check the production URL is correct
- Ensure backend is running (check Railway logs)

### Google Sign-In fails in production
- Update OAuth redirect URIs in Google Cloud Console
- Make sure the production URL is whitelisted

---

## Cost Breakdown

| Service | Cost |
|---------|------|
| Railway (Starter) | $0-5/month |
| Railway PostgreSQL | $0-5/month |
| Apple Developer | $99/year |
| Google APIs | Free (within limits) |
| **Total** | ~$100-200/year |

---

## Next Steps After Deployment

1. **Set up monitoring**: Add error tracking (Sentry, LogRocket)
2. **Add analytics**: Track user engagement
3. **Configure backups**: Regular PostgreSQL backups
4. **Add push notifications**: For medication reminders
5. **Rate limiting**: Protect API from abuse

Good luck with your launch! 🎉
