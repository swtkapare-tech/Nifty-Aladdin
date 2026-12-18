// NIFTY Aladdin — data engine (Netlify Function)
// Fetches NSE server-side, computes greeks + probabilities, returns JSON.
// Stateless by design: the browser sends back its previous OI map so the
// "who moved" delta can be computed without a database.

const RF = 0.065;              // assumed risk-free rate
const DAY_BASIS = 365.0;
const SESSION_MIN = 375.0;     // 09:15 - 15:30 IST

const HEADERS = {
  "User-Agent":
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
  "Accept": "application/json, text/plain, */*",
  "Accept-Language": "en-US,en;q=0.9",
  "Referer": "https://www.nseindia.com/option-chain",
};

// ---- IST helpers -----------------------------------------------------------
function nowIST() {
  return new Date(Date.now() + 5.5 * 3600 * 1000); // shifted clock; use UTC getters
}
function istParts() {
  const d = new Date(Date.now() + 5.5 * 3600 * 1000);
  const p = (n) => String(n).padStart(2, "0");
  return {
    y: d.getUTCFullYear(), m: d.getUTCMonth(), day: d.getUTCDate(),
    h: d.getUTCHours(), mi: d.getUTCMinutes(), s: d.getUTCSeconds(),
    stamp: `${d.getUTCFullYear()}-${p(d.getUTCMonth() + 1)}-${p(d.getUTCDate())} ${p(d.getUTCHours())}:${p(d.getUTCMinutes())}:${p(d.getUTCSeconds())}`,
    ddMonYyyy: `${p(d.getUTCDate())}-${["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][d.getUTCMonth()]}-${d.getUTCFullYear()}`,
    minutesLeft: Math.max(((15 * 60 + 30) - (d.getUTCHours() * 60 + d.getUTCMinutes())) - d.getUTCSeconds() / 60, 0),
  };
}

// ---- normal distribution (no erf in JS) ------------------------------------
function ncdf(x) {
  const t = 1 / (1 + 0.2316419 * Math.abs(x));
  const d = 0.3989423 * Math.exp(-x * x / 2);
  let p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
  return x > 0 ? 1 - p : p;
}
function npdf(x) { return Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI); }

function greeks(S, K, T, sigma, cp) {
  if (!S || !K || !T || T <= 0 || !sigma || sigma <= 0) return null;
  const sq = Math.sqrt(T);
  const d1 = (Math.log(S / K) + (RF + 0.5 * sigma * sigma) * T) / (sigma * sq);
  const d2 = d1 - sigma * sq;
  const gamma = npdf(d1) / (S * sigma * sq);
  const theta = (-(S * npdf(d1) * sigma) / (2 * sq) - cp * RF * K * Math.exp(-RF * T) * ncdf(cp * d2)) / DAY_BASIS;
  const vega = (S * npdf(d1) * sq) / 100;
  const delta = cp === 1 ? ncdf(d1) : ncdf(d1) - 1;
  return { delta: r(delta, 4), gamma: r(gamma, 8), theta: r(theta, 2), vega: r(vega, 2) };
}
function r(v, n) { const f = Math.pow(10, n); return Math.round(v * f) / f; }

function yearsTo(expiryStr) {
  const MON = { Jan:0,Feb:1,Mar:2,Apr:3,May:4,Jun:5,Jul:6,Aug:7,Sep:8,Oct:9,Nov:10,Dec:11 };
  const [dd, mon, yy] = expiryStr.split("-");
  const exp = Date.UTC(+yy, MON[mon], +dd, 10, 0, 0); // 15:30 IST = 10:00 UTC
  return (exp - Date.now()) / (86400000 * DAY_BASIS);
}

async function getJson(url, timeoutMs = 12000) {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, { headers: HEADERS, signal: ctrl.signal });
    if (!res.ok) throw new Error(`NSE returned ${res.status} for ${url.split("?")[0]}`);
    return await res.json();
  } finally { clearTimeout(t); }
}

// ---- main ------------------------------------------------------------------
exports.handler = async (event) => {
  const cors = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cache-Control": "no-store",
  };
  if (event.httpMethod === "OPTIONS") return { statusCode: 204, headers: cors, body: "" };

  let prevOi = null;
  try {
    if (event.body) {
      const b = JSON.parse(event.body);
      if (b && b.prev_oi) prevOi = b.prev_oi;
    }
  } catch (e) { /* ignore */ }

  try {
    const ist = istParts();

    const idx = await getJson("https://www.nseindia.com/api/allIndices");
    let n50 = null, vix = null;
    for (const row of (idx.data || [])) {
      if (row.indexSymbol === "NIFTY 50") n50 = row;
      else if (row.indexSymbol === "INDIA VIX") vix = row;
    }
    if (!n50) throw new Error("NIFTY 50 not present in the NSE index feed");

    // nearest expiry
    const probe = await getJson(
      "https://www.nseindia.com/api/option-chain-v3?type=Indices&symbol=NIFTY&expiry=" + ist.ddMonYyyy
    );
    const exps = (probe.records && probe.records.expiryDates) || [];
    if (!exps.length) throw new Error("NSE returned no expiry dates");
    const expiry = exps[0];
    const chain = (probe.records && probe.records.data && probe.records.data.length)
      ? probe
      : await getJson("https://www.nseindia.com/api/option-chain-v3?type=Indices&symbol=NIFTY&expiry=" + expiry);

    const rec = chain.records || {};
    const rows = rec.data || [];
    if (!rows.length) throw new Error("option chain returned 0 rows for " + expiry);

    const S = rec.underlyingValue || n50.last;
    const chainTs = rec.timestamp;
    const T = yearsTo(expiry);
    const strikes = [...new Set(rows.map((x) => x.strikePrice))].sort((a, b) => a - b);
    const atm = strikes.reduce((best, k) => (Math.abs(k - S) < Math.abs(best - S) ? k : best), strikes[0]);

    let ceOi = 0, peOi = 0;
    for (const x of rows) {
      if (x.CE) ceOi += x.CE.openInterest || 0;
      if (x.PE) peOi += x.PE.openInterest || 0;
    }

    // max pain
    let mpBest = null, mpVal = null;
    for (const K of strikes) {
      let tot = 0;
      for (const x of rows) {
        if (x.CE) tot += Math.max(0, K - x.strikePrice) * (x.CE.openInterest || 0);
        if (x.PE) tot += Math.max(0, x.strikePrice - K) * (x.PE.openInterest || 0);
      }
      if (mpVal === null || tot < mpVal) { mpVal = tot; mpBest = K; }
    }

    const r0 = rows.find((x) => x.strikePrice === atm) || {};
    const ce = r0.CE || {}, pe = r0.PE || {};
    const civ = (ce.impliedVolatility || 0) / 100 || null;
    const piv = (pe.impliedVolatility || 0) / 100 || null;
    const ivs = [civ, piv].filter(Boolean);
    const atmIv = ivs.length ? ivs.reduce((a, b) => a + b, 0) / ivs.length : null;
    const straddle = (ce.lastPrice != null && pe.lastPrice != null)
      ? r(ce.lastPrice + pe.lastPrice, 2) : null;

    // gamma-weighted OI -> magnet strike
    const gam = [];
    for (const x of rows) {
      const K = x.strikePrice;
      const gc = greeks(S, K, T, ((x.CE || {}).impliedVolatility || 0) / 100 || null, 1);
      const gp = greeks(S, K, T, ((x.PE || {}).impliedVolatility || 0) / 100 || null, -1);
      let g = 0;
      if (gc) g += gc.gamma * ((x.CE || {}).openInterest || 0);
      if (gp) g += gp.gamma * ((x.PE || {}).openInterest || 0);
      gam.push([K, g]);
    }
    gam.sort((a, b) => b[1] - a[1]);
    const pin = gam.length ? gam[0][0] : null;
    const totGam = gam.reduce((a, b) => a + b[1], 0) || 1;
    const top5 = r((gam.slice(0, 5).reduce((a, b) => a + b[1], 0) / totGam) * 100, 1);

    const wallsRes = rows.filter((x) => x.CE)
      .map((x) => [x.strikePrice, x.CE.openInterest || 0, x.CE.changeinOpenInterest || 0])
      .sort((a, b) => b[1] - a[1]).slice(0, 3);
    const wallsSup = rows.filter((x) => x.PE)
      .map((x) => [x.strikePrice, x.PE.openInterest || 0, x.PE.changeinOpenInterest || 0])
      .sort((a, b) => b[1] - a[1]).slice(0, 3);

    // trading-time expectation to today's close
    const frac = Math.min(ist.minutesLeft / SESSION_MIN, 1);
    const TRem = frac / 252;
    const sigmaPts = (atmIv && TRem > 0) ? S * atmIv * Math.sqrt(TRem) : null;
    const pAbove = (K) => {
      if (!sigmaPts || !atmIv || TRem <= 0) return null;
      const d2 = (Math.log(S / K) + (RF - 0.5 * atmIv * atmIv) * TRem) / (atmIv * Math.sqrt(TRem));
      return r(ncdf(d2) * 100, 1);
    };
    const lvlHi = S > 25600 ? 25800 : Math.round(atm + 100);
    const lvlLo = S > 25600 ? 25600 : Math.round(atm - 100);
    const pHi = pAbove(lvlHi);
    const pLoAbove = pAbove(lvlLo);

    // per-strike OI deltas vs the browser's previous map
    const oiMap = {};
    for (const x of rows) {
      oiMap[x.strikePrice] = [(x.CE || {}).openInterest ?? null, (x.PE || {}).openInterest ?? null];
    }
    const near = [];
    for (const x of rows) {
      const K = x.strikePrice;
      if (Math.abs(K - atm) > 150) continue;
      const c = x.CE || {}, p = x.PE || {};
      let dce = null, dpe = null;
      if (prevOi && prevOi[K]) {
        const [pc, pp] = prevOi[K];
        if (c.openInterest != null && pc != null) dce = c.openInterest - pc;
        if (p.openInterest != null && pp != null) dpe = p.openInterest - pp;
      }
      near.push({
        strike: K, ce_oi: c.openInterest ?? null, pe_oi: p.openInterest ?? null,
        ce_delta: dce, pe_delta: dpe,
        ce_ltp: c.lastPrice ?? null, pe_ltp: p.lastPrice ?? null,
        ce_iv: c.impliedVolatility ?? null, pe_iv: p.impliedVolatility ?? null,
      });
    }
    let dCe = null, dPe = null;
    if (prevOi) {
      dCe = 0; dPe = 0;
      for (const K in oiMap) {
        if (!prevOi[K]) continue;
        const [c0, p0] = prevOi[K], [c1, p1] = oiMap[K];
        if (c0 != null && c1 != null) dCe += c1 - c0;
        if (p0 != null && p1 != null) dPe += p1 - p0;
      }
    }

    const out = {
      ok: true,
      collected_ts: ist.stamp,
      spot_ts: idx.timestamp,
      chain_ts: chainTs,
      expiry,
      spot: S,
      open: n50.open, high: n50.high, low: n50.low, prev_close: n50.previousClose,
      pct: n50.previousClose ? r((S - n50.previousClose) / n50.previousClose * 100, 2) : null,
      vix: vix ? vix.last : null,
      atm, ce_ltp: ce.lastPrice ?? null, pe_ltp: pe.lastPrice ?? null,
      ce_bid: ce.buyPrice1 ?? null, ce_ask: ce.sellPrice1 ?? null,
      straddle, atm_iv: atmIv ? r(atmIv * 100, 2) : null,
      ce_delta: (greeks(S, atm, T, civ, 1) || {}).delta ?? null,
      ce_gamma: (greeks(S, atm, T, civ, 1) || {}).gamma ?? null,
      ce_theta: (greeks(S, atm, T, civ, 1) || {}).theta ?? null,
      pcr: ceOi ? r(peOi / ceOi, 4) : null,
      max_pain: mpBest, pin, top5_gamma_pct: top5,
      walls_res: wallsRes, walls_sup: wallsSup,
      rem_min: Math.round(ist.minutesLeft),
      sigma_pts: sigmaPts ? Math.round(sigmaPts) : null,
      band: sigmaPts ? [Math.round(S - sigmaPts), Math.round(S + sigmaPts)] : null,
      p_hi: pHi,
      p_mid: (pHi != null && pLoAbove != null) ? r(pLoAbove - pHi, 1) : null,
      p_lo: pLoAbove != null ? r(100 - pLoAbove, 1) : null,
      lvl_hi: lvlHi, lvl_lo: lvlLo,
      strikes: rows.length,
      near, oi_map: oiMap,
      d_ce_oi: dCe, d_pe_oi: dPe,
      source: "NSE allIndices + option-chain-v3",
      rf_assumed: RF,
    };
    return { statusCode: 200, headers: cors, body: JSON.stringify(out) };
  } catch (err) {
    return {
      statusCode: 200,
      headers: cors,
      body: JSON.stringify({
        ok: false,
        error: `${err.name || "Error"}: ${err.message}`,
        hint: "If this says 403 or a timeout, NSE is refusing this server's IP. That is a hosting-location problem, not a code problem.",
        collected_ts: istParts().stamp,
      }),
    };
  }
};
