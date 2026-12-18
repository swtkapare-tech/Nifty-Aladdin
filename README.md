# NIFTY Aladdin — hosted site

Live NIFTY 50 scalping screen. Static page in `public/`, one serverless function
in `netlify/functions/snapshot.js` that fetches NSE server-side.

Why a function: NSE answers with `Access-Control-Allow-Origin: beta.nseindia.com`,
so a browser on any other domain cannot read it. The function does the fetch.

- `public/index.html` — the screen (refresh button, 60s auto-refresh)
- `netlify/functions/snapshot.js` — engine: NSE pull, Black-Scholes greeks,
  max pain, gamma magnet, OI walls, intraday probability band
- `netlify.toml` — publish dir, functions dir, `/api/snapshot` redirect

Stateless by design: the browser posts its previous OI map back, so "who moved"
deltas work without a database.

Analysis, not investment advice. Not a proven system — no signals scored yet.
