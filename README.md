# AI News Telegram Bot

Delivers the latest AI news to your Telegram — scheduled digests + on-demand.

## Sources
- TechCrunch AI
- The Verge AI
- VentureBeat AI
- Ars Technica
- MIT Technology Review
- Wired AI
- HuggingFace Blog
- Google AI Blog

## Commands
| Command | What it does |
|---------|-------------|
| `/start` | Subscribe + welcome |
| `/news` | Latest 5 AI articles now |
| `/digest` | Full digest (10 articles) |
| `/sources` | List all news sources |
| `/subscribe` | Morning (8 AM) + evening (6 PM) auto-digests |
| `/unsubscribe` | Stop auto-digests |
| `/help` | Show all commands |

---

## Step 1 — Create your bot on Telegram

1. Open Telegram → search **@BotFather**
2. Send `/newbot`
3. Pick a name and username (must end in `bot`)
4. Copy your **BOT_TOKEN**

---

## Step 2 — Deploy on Railway (Recommended)

1. Push this project to a GitHub repo
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub**
3. Select your repo
4. Go to **Variables** tab → Add:
   ```
   BOT_TOKEN = your_token_here
   TIMEZONE  = Europe/London
   ```
   (Change timezone to yours — e.g. `America/New_York`, `Asia/Dubai`)
5. Railway auto-detects the `Procfile` and starts the worker
6. Done — open Telegram, find your bot, send `/start`

---

## Step 2 (Alternative) — Deploy on Render

1. Push this project to a GitHub repo
2. Go to [render.com](https://render.com) → **New** → **Background Worker**
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
5. Add Environment Variables:
   ```
   BOT_TOKEN = your_token_here
   TIMEZONE  = Europe/London
   ```
6. Click **Create Background Worker**
7. Open Telegram → find your bot → `/start`

---

## Run locally (optional)

```bash
pip install -r requirements.txt
BOT_TOKEN=your_token python bot.py
```
