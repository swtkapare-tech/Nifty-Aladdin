# NIFTY Aladdin — how to make it live

The page you opened showed **"Not connected to the data server."** That is correct
behaviour, not a bug. The page is only the screen. It needs the engine running
somewhere, because NSE answers with `Access-Control-Allow-Origin: beta.nseindia.com`
— a browser on any other website is blocked from reading it. Something must fetch
NSE server-side. That "something" is `nifty_aladdin.py`.

One file. Nothing to install. Python 3.6 or newer.

---

## Option A — on your computer (simplest)

1. Save `nifty_aladdin.py` somewhere, e.g. your Desktop.
2. Open Terminal (Mac) or Command Prompt (Windows) in that folder.
3. Run:

```
python3 nifty_aladdin.py
```

On Windows it may be `python nifty_aladdin.py`.

4. Open **http://localhost:8777** in your browser.

Press **REFRESH** for a new pull. Leave **AUTO** on and it pulls every 60 seconds.
Stop with Ctrl+C.

---

## Option B — on your phone, same Wi-Fi (no hosting, no cost)

Do Option A first, keep it running, then:

1. Find your computer's local IP address.
   - Mac: `ipconfig getifaddr en0`
   - Windows: `ipconfig` → look for IPv4 Address
2. On your phone, connected to the same Wi-Fi, open:

```
http://YOUR-LAPTOP-IP:8777
```

Example: `http://192.168.1.14:8777`

The app already listens on all interfaces, so this works as-is. Your computer must
stay on and the app must stay running.

---

## Option C — hosted, works anywhere (free tier)

This gives you a permanent link you can open on the phone from anywhere.

1. Create a free account at **github.com**.
2. New repository → name it `nifty-aladdin` → **Private** is fine → Create.
3. Upload `nifty_aladdin.py` and the `Procfile` from this folder into the repo.
4. Create a free account at **render.com**.
5. **New → Web Service** → connect the repo you just made.
6. Settings:
   - Runtime: **Python**
   - Build command: *(leave blank)*
   - Start command: `python nifty_aladdin.py`
   - Instance type: **Free**
7. Create Web Service. Wait for the first build, then open the URL Render gives you.

Free instances sleep after ~15 minutes of no traffic. The first load after sleep
takes about 30 seconds to wake, then behaves normally.

Railway, Fly.io, a VPS, or any Python host works the same way: it reads `$PORT`
and binds `0.0.0.0`.

---

## What you are looking at

**Top bar** — spot price, last pull time, REFRESH, AUTO toggle.

**Scalp read, 1 minute** — UP LEAN / DOWN LEAN / NEUTRAL with the exact reasons and
a score out of ±3. The rule is printed underneath so you can judge it yourself.

**Price, last 1-minute samples** — the line, plus 9-average, 21-average, RSI.

**Who moved** — open interest change per strike at the money. Calls left, puts right.
This is the positioning read that matters intraday.

**Three levels** — ceiling, magnet, floor, with the contract counts behind each.

**What options expect by 3:30** — the likely swing and three probabilities.

---

## Two things that will look like faults and are not

**"No change at the money since the last pull."**
NSE republishes its option chain on its own clock, not yours. Press REFRESH twice
within a few seconds and nothing has changed at the exchange. The app reports what
NSE published and refuses to invent a change.

**Numbers stay put while AUTO is on.**
Same reason. The chain updates a few times a minute at best, and much less on quiet
strikes. The timestamp in the top bar is the honest one.

---

## What this is not

It is **not a proven system**. The scalp read is a transparent rule, not a validated
edge. Zero signals have been scored so far. A hit rate means nothing below roughly
30 resolved signals, split by calm, trending and volatile days.

It gives you numbers, levels and scenarios. It does not give buy or sell calls,
price targets or position sizes. Analysis, not investment advice.
