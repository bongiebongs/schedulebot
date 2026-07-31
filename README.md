# Class Schedule Bot

A private Telegram bot that:
- Sends you a poll before each week asking which classes you're attending
- Records your answers
- Answers questions like *"can I go out with friends on Wednesday?"* by checking for clashes with your confirmed schedule

Everything here runs on free tiers — Render's free web service + free Postgres,
plus two small free helper sites (cron-job.org and UptimeRobot). No credit card needed anywhere.

---

## Step 1 — Create your Telegram bot

1. Open Telegram, search for **@BotFather**, and start a chat.
2. Send `/newbot`, follow the prompts (give it a name and a username ending in "bot").
3. BotFather will give you a **token** — a long string like `123456:ABC-DEF...`. Copy it somewhere safe.
4. Now search for **@userinfobot**, start a chat with it, and it'll immediately reply with your numeric Telegram ID. Copy that too — this is your `OWNER_CHAT_ID`, and it's what makes the bot respond only to you.

## Step 2 — Add your real classes

Open `config.py` in this folder and edit the `CLASSES` list — put in your actual class names, days, and times. Also check `TIMEZONE` is right for where you live.

## Step 3 — Put this on GitHub

1. Create a free GitHub account if you don't have one.
2. Create a new (empty) repository, e.g. `schedule-bot`.
3. Upload this whole folder to it — easiest way as a beginner: on the repo page, click **Add file > Upload files**, and drag in everything from this folder.

## Step 4 — Deploy on Render

1. Create a free Render account at render.com (sign in with GitHub — no card needed).
2. In the dashboard, click **New > Blueprint**, and pick the GitHub repo you just made. Render reads `render.yaml` and sets up:
   - A free **web service** (the bot itself)
   - A free **Postgres database**
3. It'll ask you to fill in a few environment variables — for now enter:
   - `BOT_TOKEN` — from Step 1
   - `OWNER_CHAT_ID` — from Step 1
   - `WEBHOOK_SECRET` — make up any random string
   - `TRIGGER_SECRET` — make up another random string
   - `WEBHOOK_URL` — leave blank for now, we'll fill it in next
4. Click **Apply/Deploy**. Once the web service finishes its first deploy, copy its URL from the top of its page — it'll look like `https://schedule-bot-xxxx.onrender.com`.
5. Go to that web service's **Environment** tab, set `WEBHOOK_URL` to that exact URL (no trailing slash), save, and let it redeploy. This tells your bot where it lives so it can register itself with Telegram.

## Step 5 — Test the bot

Message your bot on Telegram: `/start`. It should reply. If it doesn't reply within a minute, check the **Logs** tab of your Render web service for errors (most common: a typo in one of the env vars).

## Step 6 — Set up the free weekly trigger (cron-job.org)

Render's own cron jobs cost money, so instead we use a free outside service to "ring the doorbell" once a week.

1. Go to **cron-job.org** and make a free account.
2. Create a new cron job:
   - **URL:** `https://YOUR-RENDER-URL.onrender.com/trigger-weekly-poll?token=YOUR_TRIGGER_SECRET`
     (use your real Render URL and the `TRIGGER_SECRET` you made up in Step 4)
   - **Schedule:** whatever day/time you want the poll sent — e.g. every Sunday at 9:00 AM. cron-job.org lets you pick your actual timezone in its settings, so no UTC math needed.
3. Save it. You can hit "Run now" / "Test run" any time to send yourself a poll immediately and check it works.

## Step 7 — Keep it from falling asleep (UptimeRobot, free)

Render's free web services fall asleep after 15 minutes with no visitors, and take up to a minute to wake back up. That's fine most of the time, but could make the weekly trigger unreliable if it's asleep exactly when cron-job.org rings it. Fix it for free:

1. Go to **UptimeRobot** and make a free account.
2. Add a new monitor: type **HTTP(s)**, URL = `https://YOUR-RENDER-URL.onrender.com/` (this hits the health check), interval = 5 minutes.
3. Save. This keeps your service awake ~24/7, which is still comfortably inside Render's 750 free hours per month.

## You're done

From here on:
- Every week, the bot will poll you automatically.
- Answer the poll (you can pick multiple classes, or none).
- Try `/schedule` any time to see what's confirmed for the current week.
- Ask things like "can I go out on Saturday?" and it'll check for clashes.

## Notes for later

- **Free Postgres expires** after a while on Render's free plan. When it does, create a new free database in the Render dashboard, update the `DATABASE_URL` env var on your web service, and the bot recreates its tables automatically — you'll just lose old history. If you'd rather not deal with that, Supabase's free Postgres doesn't expire and is a drop-in swap for `DATABASE_URL`.
- **The Q&A is simple keyword matching** (day names, "today", "tomorrow") — it won't understand trickier phrasing. Ask me any time if you want it smarter.
- If anything in this guide doesn't match what you see on screen (these services change their UI sometimes), tell me exactly what you're looking at and I'll help you adjust.
