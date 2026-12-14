#!/usr/bin/env python3
"""
Token Due-Diligence Agent — CoinGecko "Long Tail" Hackathon (AI Agents track).

Input : a Solana token (mint address, symbol, or name)
Output: a short due-diligence memo (Markdown) in which EVERY number is
        traced to a CoinGecko API response (CoinGecko REST API or
        CoinGecko's GeckoTerminal on-chain API), cross-checked against
        the Solana JSON-RPC where noted.

Design rules:
  * CoinGecko data is the core data source. Solana is used substantively:
    the subject tokens are Solana-ecosystem assets, liquidity comes from
    Solana DEX pools (GeckoTerminal), and mint authorities / supply are
    verified directly against the Solana blockchain via JSON-RPC.
  * Runs keyless against the public APIs. An optional Demo/Pro key can be
    supplied via the COINGECKO_API_KEY environment variable (never commit
    a real key — see .env.example).
  * Pure Python standard library: no pip installs needed.

Usage:
  python3 agent.py SOL
  python3 agent.py JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN
  python3 agent.py bonk --out memos/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

CG_PUBLIC_BASE = "https://api.coingecko.com/api/v3"
CG_PRO_BASE = "https://pro-api.coingecko.com/api/v3"
GT_BASE = "https://api.geckoterminal.com/api/v2"
DEFAULT_RPC = "https://api.mainnet-beta.solana.com"

CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache")
CACHE_TTL_SECONDS = 600

USER_AGENT = "long-tail-diligence-agent/1.0 (hackathon demo)"

# Minimum seconds between calls to the same host (public rate limits:
# CoinGecko public ~5-15/min shared, GeckoTerminal 30/min per IP).
PACING = {"api.coingecko.com": 4.0, "pro-api.coingecko.com": 1.5,
          "api.geckoterminal.com": 2.2, "solana-rpc": 1.0}
_last_call: dict[str, float] = {}

STABLECOINS = {"USDT", "USDC", "DAI", "FDUSD", "TUSD", "USDE", "PYUSD",
               "USDH", "UXD", "USDS", "BUSD", "FRAX", "LUSD", "GUSD"}

BASE58_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")

# Native assets have no contract address on CoinGecko; their canonical
# SPL representation is used for the on-chain sections.
NATIVE_MINTS = {
    "solana": "So11111111111111111111111111111111111111112",  # Wrapped SOL
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def strip_secrets(url: str) -> str:
    """Remove API-key query params so provenance logs never leak a key."""
    parts = urllib.parse.urlsplit(url)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query)
         if "api_key" not in k]
    return urllib.parse.urlunsplit(
        (parts.scheme, parts.netloc, parts.path,
         urllib.parse.urlencode(q), parts.fragment))


# --------------------------------------------------------------------------
# HTTP layer: pacing, retry/backoff on 429/5xx, on-disk response cache
# --------------------------------------------------------------------------

class FetchResult:
    def __init__(self, ok: bool, data, url: str, fetched_at: str,
                 error: str | None = None):
        self.ok = ok
        self.data = data
        self.url = url
        self.fetched_at = fetched_at
        self.error = error


def _pace(host_key: str) -> None:
    wait = PACING.get(host_key, 0.5)
    last = _last_call.get(host_key, 0.0)
    delta = time.time() - last
    if delta < wait:
        time.sleep(wait - delta)
    _last_call[host_key] = time.time()


def _cache_path(url: str) -> str:
    h = hashlib.sha256(url.encode()).hexdigest()[:24]
    return os.path.join(CACHE_DIR, h + ".json")


def http_json(url: str, host_key: str, method: str = "GET",
              body: dict | None = None, use_cache: bool = True,
              max_retries: int = 4) -> FetchResult:
    """GET/POST JSON with cache, pacing and exponential backoff."""
    cache_key_url = url if body is None else url + json.dumps(body, sort_keys=True)
    if use_cache and method == "GET":
        path = _cache_path(cache_key_url)
        if os.path.exists(path):
            age = time.time() - os.path.getmtime(path)
            if age < CACHE_TTL_SECONDS:
                with open(path, encoding="utf-8") as fh:
                    blob = json.load(fh)
                return FetchResult(True, blob["data"], strip_secrets(url),
                                   blob["fetched_at"])
    payload = None
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body is not None:
        payload = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    delay = 5.0
    last_err = "unknown error"
    for attempt in range(max_retries + 1):
        _pace(host_key)
        req = urllib.request.Request(url, data=payload, headers=headers,
                                     method=method)
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            fetched = utc_now()
            if method == "GET":
                os.makedirs(CACHE_DIR, exist_ok=True)
                with open(_cache_path(cache_key_url), "w",
                          encoding="utf-8") as fh:
                    json.dump({"data": data, "fetched_at": fetched}, fh)
            return FetchResult(True, data, strip_secrets(url), fetched)
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code}"
            if exc.code == 429 or exc.code >= 500:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                sleep_for = float(retry_after) if retry_after else delay
                if attempt < max_retries:
                    time.sleep(min(sleep_for, 60.0))
                    delay *= 2
                    continue
            return FetchResult(False, None, strip_secrets(url), utc_now(),
                               last_err)
        except Exception as exc:  # network errors, timeouts, bad JSON
            last_err = f"{type(exc).__name__}: {exc}"
            if attempt < max_retries:
                time.sleep(delay)
                delay *= 2
                continue
            return FetchResult(False, None, strip_secrets(url), utc_now(),
                               last_err)
    return FetchResult(False, None, strip_secrets(url), utc_now(), last_err)


# --------------------------------------------------------------------------
# Data-source clients (each returns FetchResult; provenance kept by caller)
# --------------------------------------------------------------------------

class Sources:
    """Thin wrappers over the three data sources, with provenance log."""

    def __init__(self, use_cache: bool = True):
        self.use_cache = use_cache
        self.provenance: list[dict] = []
        self.api_key = os.environ.get("COINGECKO_API_KEY", "").strip()
        self.api_plan = os.environ.get("COINGECKO_API_PLAN", "demo").lower()
        self.rpc_url = os.environ.get("SOLANA_RPC_URL", DEFAULT_RPC).strip()

    # -- internal -----------------------------------------------------------
    def _cg_url(self, path: str, params: dict) -> tuple[str, str]:
        if self.api_key and self.api_plan == "pro":
            params = dict(params, x_cg_pro_api_key=self.api_key)
            return f"{CG_PRO_BASE}{path}", "pro-api.coingecko.com"
        if self.api_key:
            params = dict(params, x_cg_demo_api_key=self.api_key)
        return f"{CG_PUBLIC_BASE}{path}", "api.coingecko.com"

    def _log(self, figure: str, result: FetchResult, source_name: str) -> None:
        self.provenance.append({
            "figure": figure, "source": source_name,
            "endpoint": result.url, "fetched_at": result.fetched_at,
            "ok": result.ok, "error": result.error,
        })

    # -- CoinGecko REST API ---------------------------------------------------
    def cg_search(self, query: str) -> FetchResult:
        url, host = self._cg_url("/search", {"query": query})
        url += "?" + urllib.parse.urlencode({"query": query})
        if self.api_key:
            key_param = ("x_cg_pro_api_key" if self.api_plan == "pro"
                         else "x_cg_demo_api_key")
            url += f"&{key_param}={self.api_key}"
        res = http_json(url, host, use_cache=self.use_cache)
        self._log(f"search '{query}'", res, "CoinGecko API")
        return res

    def cg_coin(self, coin_id: str) -> FetchResult:
        params = {"localization": "false", "tickers": "false",
                  "market_data": "true", "community_data": "false",
                  "developer_data": "false"}
        url, host = self._cg_url(f"/coins/{coin_id}", params)
        url += "?" + urllib.parse.urlencode(params)
        if self.api_key:
            key_param = ("x_cg_pro_api_key" if self.api_plan == "pro"
                         else "x_cg_demo_api_key")
            url += f"&{key_param}={self.api_key}"
        res = http_json(url, host, use_cache=self.use_cache)
        self._log(f"coin detail {coin_id}", res, "CoinGecko API")
        return res

    def cg_market_chart(self, coin_id: str, days: int = 30) -> FetchResult:
        params = {"vs_currency": "usd", "days": str(days)}
        url, host = self._cg_url(f"/coins/{coin_id}/market_chart", params)
        url += "?" + urllib.parse.urlencode(params)
        if self.api_key:
            key_param = ("x_cg_pro_api_key" if self.api_plan == "pro"
                         else "x_cg_demo_api_key")
            url += f"&{key_param}={self.api_key}"
        res = http_json(url, host, use_cache=self.use_cache)
        self._log(f"{days}d price history {coin_id}", res, "CoinGecko API")
        return res

    def cg_solana_markets(self) -> FetchResult:
        params = {"vs_currency": "usd", "category": "solana-ecosystem",
                  "order": "market_cap_desc", "per_page": "100", "page": "1",
                  "price_change_percentage": "7d,30d"}
        url, host = self._cg_url("/coins/markets", params)
        url += "?" + urllib.parse.urlencode(params)
        if self.api_key:
            key_param = ("x_cg_pro_api_key" if self.api_plan == "pro"
                         else "x_cg_demo_api_key")
            url += f"&{key_param}={self.api_key}"
        res = http_json(url, host, use_cache=self.use_cache)
        self._log("Solana-ecosystem market list (peer selection)", res,
                  "CoinGecko API")
        return res

    # -- GeckoTerminal (CoinGecko on-chain API) ------------------------------
    def gt_token(self, address: str) -> FetchResult:
        url = f"{GT_BASE}/networks/solana/tokens/{address}"
        res = http_json(url, "api.geckoterminal.com", use_cache=self.use_cache)
        self._log("on-chain token data (GeckoTerminal)", res,
                  "CoinGecko GeckoTerminal API")
        return res

    def gt_token_info(self, address: str) -> FetchResult:
        url = f"{GT_BASE}/networks/solana/tokens/{address}/info"
        res = http_json(url, "api.geckoterminal.com", use_cache=self.use_cache)
        self._log("holder distribution, GT score, mint/freeze authority "
                  "(GeckoTerminal)", res, "CoinGecko GeckoTerminal API")
        return res

    def gt_pools(self, address: str) -> FetchResult:
        url = f"{GT_BASE}/networks/solana/tokens/{address}/pools?page=1"
        res = http_json(url, "api.geckoterminal.com", use_cache=self.use_cache)
        self._log("Solana DEX pool liquidity (GeckoTerminal)", res,
                  "CoinGecko GeckoTerminal API")
        return res

    # -- Solana JSON-RPC ------------------------------------------------------
    def rpc(self, method: str, params: list, figure: str) -> FetchResult:
        body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        res = http_json(self.rpc_url, "solana-rpc", method="POST", body=body,
                        use_cache=False, max_retries=3)
        if res.ok and isinstance(res.data, dict) and res.data.get("error"):
            res = FetchResult(False, None, res.url, res.fetched_at,
                              f"RPC error: {res.data['error']}")
        self._log(figure, res, "Solana JSON-RPC (on-chain cross-check)")
        return res


# --------------------------------------------------------------------------
# Token resolution
# --------------------------------------------------------------------------

class ResolutionError(Exception):
    pass


def resolve(src: Sources, query: str) -> dict:
    """Return {coin_id, name, symbol, address} for a Solana token."""
    q = query.strip()
    if BASE58_RE.match(q):
        # Input is a Solana mint address: go on-chain first.
        gt = src.gt_token(q)
        if not gt.ok or not gt.data or not gt.data.get("data"):
            raise ResolutionError(
                f"No Solana token found on GeckoTerminal for address {q} "
                f"({gt.error}). Check the address and try again.")
        attrs = gt.data["data"]["attributes"]
        return {"coin_id": attrs.get("coingecko_coin_id"),
                "name": attrs.get("name"), "symbol": attrs.get("symbol"),
                "address": q}
    # Symbol / name: resolve through CoinGecko search.
    res = src.cg_search(q)
    if not res.ok or not res.data:
        raise ResolutionError(
            f"CoinGecko search failed for '{q}' ({res.error}). "
            "Try the token's Solana mint address instead.")
    coins = res.data.get("coins") or []
    if not coins:
        raise ResolutionError(f"No token matches '{q}' on CoinGecko.")
    qu = q.upper()
    exact = [c for c in coins if (c.get("symbol") or "").upper() == qu]
    pool = exact if exact else coins
    pool.sort(key=lambda c: (c.get("market_cap_rank") is None,
                             c.get("market_cap_rank") or 10**9))
    for cand in pool[:5]:
        detail = src.cg_coin(cand["id"])
        if not detail.ok or not detail.data:
            continue
        platforms = detail.data.get("platforms") or {}
        address = platforms.get("solana") or NATIVE_MINTS.get(cand["id"])
        if address:
            return {"coin_id": cand["id"], "name": detail.data.get("name"),
                    "symbol": (detail.data.get("symbol") or "").upper(),
                    "address": address}
    raise ResolutionError(
        f"'{q}' resolved to {pool[0].get('name')} but it has no Solana "
        "mint address on CoinGecko — this agent only covers "
        "Solana-ecosystem tokens.")


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------

def fmt_usd(v, digits=2):
    if v is None:
        return "n/a"
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "n/a"
    if v == 0:
        return "$0"
    if abs(v) >= 1_000_000:
        return f"${v:,.0f}"
    if abs(v) >= 1:
        s = f"{v:,.{digits}f}"
        if "." in s:
            head, _, frac = s.partition(".")
            frac = frac.rstrip("0")
            if len(frac) < 2:
                frac = frac.ljust(2, "0")
            s = f"{head}.{frac}"
        return f"${s}"
    if abs(v) >= 0.0001:
        s = f"{v:.6f}".rstrip("0").rstrip(".")
        return f"${s}"
    # Tiny prices: decimal notation with ~3 significant figures
    # (e.g. 0.00000203 instead of 2.03e-06).
    decimals = -math.floor(math.log10(abs(v))) + 2
    return f"${v:.{decimals}f}"


def fmt_pct(v, digits=2):
    if v is None:
        return "n/a"
    try:
        return f"{float(v):+.{digits}f}%"
    except (TypeError, ValueError):
        return "n/a"


def fmt_num(v):
    if v is None:
        return "n/a"
    try:
        return f"{float(v):,.0f}"
    except (TypeError, ValueError):
        return "n/a"


def norm_authority(v):
    """GeckoTerminal returns 'yes'/'no'/'unknown' strings for authority
    and honeypot fields; Solana RPC returns an address or null.
    Normalise to: address/True = active, None = revoked/none,
    'unknown' = could not be determined."""
    if v is None or v is False:
        return None
    if isinstance(v, str):
        low = v.strip().lower()
        if low in ("no", "none", ""):
            return None
        if low == "unknown":
            return "unknown"
        if low == "yes":
            return True
        return v  # an address string
    return v


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------
# Analysis
# --------------------------------------------------------------------------

def analyse_history(prices: list[list[float]]) -> dict:
    """Daily-close stats from a CoinGecko market_chart payload."""
    if not prices or len(prices) < 3:
        return {}
    daily: dict[str, float] = {}
    for ts, price in prices:
        day = datetime.fromtimestamp(ts / 1000, timezone.utc).strftime("%Y-%m-%d")
        daily[day] = price  # last point of the day wins (close)
    closes = [daily[d] for d in sorted(daily)]
    if len(closes) < 3:
        return {}
    rets = [math.log(closes[i] / closes[i - 1])
            for i in range(1, len(closes)) if closes[i - 1] > 0]
    vol_daily = statistics.pstdev(rets) * 100 if len(rets) > 1 else None
    peak, max_dd = closes[0], 0.0
    for p in closes:
        peak = max(peak, p)
        if peak > 0:
            max_dd = min(max_dd, (p - peak) / peak * 100)
    return {
        "days": len(closes),
        "start": closes[0], "end": closes[-1],
        "return_pct": (closes[-1] / closes[0] - 1) * 100 if closes[0] else None,
        "high": max(closes), "low": min(closes),
        "vol_daily_pct": vol_daily,
        "max_drawdown_pct": max_dd,
    }


def build_flags(f: dict) -> list[tuple[str, str, str]]:
    """Data-derived risk flags: (level, title, detail). Levels: OK/WARN/HIGH."""
    flags: list[tuple[str, str, str]] = []

    def add(level, title, detail):
        flags.append((level, title, detail))

    if f.get("mint_authority") not in (None, "unknown"):
        if f["mint_authority"]:
            add("HIGH", "Mint authority is ACTIVE",
                "The mint authority has not been revoked — new supply can "
                "still be created by the authority holder.")
        else:
            add("OK", "Mint authority revoked",
                "No one can mint additional supply.")
    if f.get("freeze_authority") not in (None, "unknown"):
        if f["freeze_authority"]:
            add("WARN", "Freeze authority is ACTIVE",
                "The freeze authority can freeze token accounts.")
        else:
            add("OK", "Freeze authority revoked",
                "Token accounts cannot be frozen by an authority.")
    if f.get("is_honeypot") is not None:
        if f["is_honeypot"]:
            add("HIGH", "Honeypot flag set on GeckoTerminal", "")
        else:
            add("OK", "No honeypot flag on GeckoTerminal", "")
    top10 = f.get("holders_top10_pct")
    if top10 is not None:
        if top10 >= 50:
            add("HIGH", "Holder concentration is high",
                f"Top 10 holders control {top10:.1f}% of supply.")
        elif top10 >= 30:
            add("WARN", "Holder concentration is elevated",
                f"Top 10 holders control {top10:.1f}% of supply.")
        else:
            add("OK", "Holder concentration is moderate",
                f"Top 10 holders control {top10:.1f}% of supply.")
    dev = f.get("developer_holding_pct")
    if dev is not None and dev >= 5:
        add("WARN", "Developer holding is material",
            f"Developer-associated wallets hold {dev:.1f}% of supply.")
    liq, mcap = f.get("total_liquidity_usd"), f.get("market_cap_usd")
    if liq is not None and mcap:
        ratio = liq / mcap * 100
        if ratio < 1:
            add("HIGH", "Liquidity is thin vs. market cap",
                f"Tracked DEX liquidity is {ratio:.2f}% of market cap.")
        elif ratio < 5:
            add("WARN", "Liquidity is modest vs. market cap",
                f"Tracked DEX liquidity is {ratio:.2f}% of market cap.")
        else:
            add("OK", "Liquidity depth is reasonable",
                f"Tracked DEX liquidity is {ratio:.2f}% of market cap.")
    share = f.get("top_pool_share_pct")
    if share is not None:
        if share >= 80:
            add("WARN", "Liquidity concentrated in one pool",
                f"The largest pool holds {share:.1f}% of tracked liquidity.")
        else:
            add("OK", "Liquidity spread across pools",
                f"The largest pool holds {share:.1f}% of tracked liquidity.")
    vol = f.get("vol_daily_pct")
    if vol is not None:
        if vol >= 10:
            add("HIGH", "Extreme 30d volatility",
                f"Daily-return volatility is {vol:.1f}% per day.")
        elif vol >= 5:
            add("WARN", "High 30d volatility",
                f"Daily-return volatility is {vol:.1f}% per day.")
        else:
            add("OK", "30d volatility is contained",
                f"Daily-return volatility is {vol:.1f}% per day.")
    circ, total = f.get("circulating_supply"), f.get("total_supply")
    if circ and total and total > 0:
        unlocked = circ / total * 100
        if unlocked < 50:
            add("WARN", "Less than half the supply is circulating",
                f"Only {unlocked:.1f}% of total supply is in circulation — "
                "future unlocks can dilute holders.")
    ath_chg = f.get("ath_change_pct")
    if ath_chg is not None and ath_chg <= -90:
        add("WARN", "Far below all-time high",
            f"Price is {ath_chg:.1f}% from its all-time high.")
    age = f.get("top_pool_age_days")
    if age is not None and age < 30:
        add("WARN", "Main pool is new",
            f"The largest liquidity pool was created {age:.0f} days ago.")
    return flags


# --------------------------------------------------------------------------
# Collection + memo rendering
# --------------------------------------------------------------------------

def collect(src: Sources, ident: dict) -> dict:
    f: dict = {"name": ident["name"], "symbol": ident["symbol"],
               "address": ident["address"], "coin_id": ident["coin_id"]}
    coin_id, address = ident["coin_id"], ident["address"]

    # --- CoinGecko coin detail (primary market data) -----------------------
    if coin_id:
        res = src.cg_coin(coin_id)
        if res.ok and res.data:
            md = res.data.get("market_data") or {}
            if res.data.get("symbol"):
                f["symbol"] = res.data["symbol"].upper()
            if res.data.get("name"):
                f["name"] = res.data["name"]
            f["price_usd"] = (md.get("current_price") or {}).get("usd")
            f["market_cap_usd"] = (md.get("market_cap") or {}).get("usd")
            f["fdv_usd"] = (md.get("fully_diluted_valuation") or {}).get("usd")
            f["volume_24h_usd"] = (md.get("total_volume") or {}).get("usd")
            f["chg_24h"] = md.get("price_change_percentage_24h")
            f["chg_7d"] = md.get("price_change_percentage_7d")
            f["chg_30d"] = md.get("price_change_percentage_30d")
            f["circulating_supply"] = md.get("circulating_supply")
            f["total_supply"] = md.get("total_supply")
            f["ath_usd"] = (md.get("ath") or {}).get("usd")
            f["ath_change_pct"] = (md.get("ath_change_percentage") or {}).get("usd")
            f["market_cap_rank"] = res.data.get("market_cap_rank")
        chart = src.cg_market_chart(coin_id, days=30)
        if chart.ok and chart.data:
            hist = analyse_history(chart.data.get("prices") or [])
            f.update({f"hist_{k}": v for k, v in hist.items()})
            f["vol_daily_pct"] = hist.get("vol_daily_pct")

    # --- GeckoTerminal token + info (holders, security, scores) ------------
    if address:
        gt = src.gt_token(address)
        if gt.ok and gt.data and gt.data.get("data"):
            a = gt.data["data"]["attributes"]
            f.setdefault("price_usd", fnum(a.get("price_usd")))
            f["gt_price_usd"] = fnum(a.get("price_usd"))
            f["gt_volume_24h_usd"] = fnum((a.get("volume_usd") or {}).get("h24"))
            if not f.get("total_supply"):
                f["total_supply"] = fnum(a.get("normalized_total_supply"))
        info = src.gt_token_info(address)
        if info.ok and info.data and info.data.get("data"):
            a = info.data["data"]["attributes"]
            holders = a.get("holders") or {}
            dist = holders.get("distribution_percentage") or {}
            f["holders_count"] = holders.get("count")
            f["holders_top10_pct"] = fnum(dist.get("top_10"))
            f["holders_11_20_pct"] = fnum(dist.get("11_20"))
            f["holders_21_40_pct"] = fnum(dist.get("21_40"))
            f["holders_rest_pct"] = fnum(dist.get("rest"))
            f["gt_score"] = fnum(a.get("gt_score"))
            f["mint_authority"] = norm_authority(a.get("mint_authority"))
            f["freeze_authority"] = norm_authority(a.get("freeze_authority"))
            hp = norm_authority(a.get("is_honeypot"))
            f["is_honeypot"] = True if hp is True else (
                False if hp is None and a.get("is_honeypot") is not None
                and str(a.get("is_honeypot")).lower() == "no" else None)
            f["developer_holding_pct"] = fnum(a.get("developer_holding_percentage"))
            f["has_website"] = bool(a.get("websites"))
            f["has_socials"] = bool(a.get("twitter_handle") or a.get("discord_url")
                                    or a.get("telegram_handle"))

        # --- GeckoTerminal pools (Solana DEX liquidity) ---------------------
        pools = src.gt_pools(address)
        if pools.ok and pools.data:
            rows = []
            for p in (pools.data.get("data") or []):
                a = p.get("attributes") or {}
                rows.append({
                    "name": a.get("name"),
                    "address": a.get("address"),
                    "reserve_usd": fnum(a.get("reserve_in_usd")),
                    "volume_24h": fnum((a.get("volume_usd") or {}).get("h24")),
                    "created_at": a.get("pool_created_at"),
                    "tx_h24": (a.get("transactions") or {}).get("h24") or {},
                })
            rows = [r for r in rows if r["reserve_usd"] is not None]
            rows.sort(key=lambda r: r["reserve_usd"], reverse=True)
            if rows:
                total_liq = sum(r["reserve_usd"] for r in rows)
                f["total_liquidity_usd"] = total_liq
                f["pool_count_tracked"] = len(rows)
                f["top_pool"] = rows[0]
                f["top_pool_share_pct"] = rows[0]["reserve_usd"] / total_liq * 100
                if rows[0]["created_at"]:
                    try:
                        created = datetime.fromisoformat(
                            rows[0]["created_at"].replace("Z", "+00:00"))
                        f["top_pool_age_days"] = (
                            datetime.now(timezone.utc) - created).days
                    except ValueError:
                        pass
                f["pools"] = rows[:5]

        # --- Solana RPC cross-checks ----------------------------------------
        supply = src.rpc("getTokenSupply", [address], "on-chain total supply")
        if supply.ok:
            val = ((supply.data or {}).get("result") or {}).get("value") or {}
            f["rpc_supply_ui"] = val.get("uiAmount")
            f["rpc_decimals"] = val.get("decimals")
        acct = src.rpc("getAccountInfo",
                       [address, {"encoding": "jsonParsed"}],
                       "on-chain mint authorities")
        if acct.ok:
            parsed = ((((acct.data or {}).get("result") or {}).get("value")
                       or {}).get("data") or {}).get("parsed") or {}
            info = parsed.get("info") or {}
            if "mintAuthority" in info:
                f["rpc_mint_authority"] = info.get("mintAuthority")
                # RPC is ground truth for authorities; let it win conflicts.
                f["mint_authority"] = info.get("mintAuthority")
            if "freezeAuthority" in info:
                f["rpc_freeze_authority"] = info.get("freezeAuthority")
                f["freeze_authority"] = info.get("freezeAuthority")
        largest = src.rpc("getTokenLargestAccounts", [address],
                          "on-chain largest accounts (top-20)")
        if largest.ok and f.get("rpc_supply_ui"):
            accounts = (((largest.data or {}).get("result") or {})
                        .get("value") or [])
            amounts = [fnum(a.get("uiAmount")) or 0 for a in accounts]
            supply_ui = f["rpc_supply_ui"]
            if supply_ui:
                f["rpc_top1_pct"] = amounts[0] / supply_ui * 100 if amounts else None
                f["rpc_top10_pct"] = sum(amounts[:10]) / supply_ui * 100
                f["rpc_top20_pct"] = sum(amounts) / supply_ui * 100

    # --- Peer comparison ------------------------------------------------------
    markets = src.cg_solana_markets()
    f["peers"] = []
    if markets.ok and markets.data:
        cands = [m for m in markets.data
                 if m.get("market_cap") and (m.get("symbol") or "").upper()
                 not in STABLECOINS and m.get("id") != coin_id]
        target_mcap = f.get("market_cap_usd")
        if target_mcap:
            cands.sort(key=lambda m: abs(math.log(m["market_cap"] / target_mcap)))
        else:
            cands.sort(key=lambda m: -m["market_cap"])
        for m in cands[:3]:
            f["peers"].append({
                "name": m.get("name"), "symbol": (m.get("symbol") or "").upper(),
                "price": m.get("current_price"),
                "market_cap": m.get("market_cap"),
                "volume_24h": m.get("total_volume"),
                "chg_24h": m.get("price_change_percentage_24h"),
                "chg_7d": m.get("price_change_percentage_7d_in_currency"),
                "chg_30d": m.get("price_change_percentage_30d_in_currency"),
            })
    return f


LEVEL_ICON = {"OK": "🟢", "WARN": "🟡", "HIGH": "🔴"}


def render_memo(f: dict, src: Sources, generated_at: str) -> str:
    flags = build_flags(f)
    counts = {lvl: sum(1 for x in flags if x[0] == lvl)
              for lvl in ("OK", "WARN", "HIGH")}
    lines: list[str] = []
    lines.append(f"# Due-Diligence Memo — {f.get('name')} "
                 f"({f.get('symbol')})")
    lines.append("")
    lines.append(f"- **Solana mint address:** `{f.get('address')}`")
    lines.append(f"- **CoinGecko ID:** {f.get('coin_id') or 'n/a'}"
                 + (f" · market-cap rank #{f['market_cap_rank']}"
                    if f.get("market_cap_rank") else ""))
    lines.append(f"- **Generated:** {generated_at}")
    lines.append(f"- **Risk flags:** {counts['HIGH']} high · "
                 f"{counts['WARN']} warnings · {counts['OK']} clear "
                 "(data-derived only — see Security & Risk Flags)")
    lines.append("")
    lines.append("> Research summary generated from public market and "
                 "on-chain data. **Not financial advice.** Every figure "
                 "below is traced in the Data Provenance section.")
    lines.append("")
    lines.append("## Market Snapshot (CoinGecko)")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Price | {fmt_usd(f.get('price_usd'), 6)} |")
    lines.append(f"| Market cap | {fmt_usd(f.get('market_cap_usd'))} |")
    lines.append(f"| Fully diluted valuation | {fmt_usd(f.get('fdv_usd'))} |")
    lines.append(f"| 24h trading volume | {fmt_usd(f.get('volume_24h_usd'))} |")
    lines.append(f"| Price change 24h / 7d / 30d | {fmt_pct(f.get('chg_24h'))} / "
                 f"{fmt_pct(f.get('chg_7d'))} / {fmt_pct(f.get('chg_30d'))} |")
    lines.append(f"| Circulating / total supply | "
                 f"{fmt_num(f.get('circulating_supply'))} / "
                 f"{fmt_num(f.get('total_supply'))} |")
    lines.append(f"| All-time high | {fmt_usd(f.get('ath_usd'), 6)} "
                 f"({fmt_pct(f.get('ath_change_pct'), 1)} from ATH) |")
    if f.get("gt_price_usd"):
        lines.append(f"| GeckoTerminal on-chain price (cross-check) | "
                     f"{fmt_usd(f.get('gt_price_usd'), 6)} |")
    lines.append("")
    if f.get("hist_days"):
        lines.append("## Price History — Last 30 Days (CoinGecko market_chart)")
        lines.append("")
        lines.append(f"- Window: {f['hist_days']} daily closes, "
                     f"{fmt_usd(f.get('hist_start'), 6)} → "
                     f"{fmt_usd(f.get('hist_end'), 6)} "
                     f"({fmt_pct(f.get('hist_return_pct'))})")
        lines.append(f"- Range: low {fmt_usd(f.get('hist_low'), 6)} · "
                     f"high {fmt_usd(f.get('hist_high'), 6)}")
        lines.append(f"- Daily-return volatility: "
                     f"{f['hist_vol_daily_pct']:.2f}% per day"
                     if f.get("hist_vol_daily_pct") is not None else
                     "- Daily-return volatility: n/a")
        lines.append(f"- Max drawdown inside window: "
                     f"{fmt_pct(f.get('hist_max_drawdown_pct'), 1)}")
        lines.append("")
    lines.append("## Liquidity — Solana DEX Pools (GeckoTerminal)")
    lines.append("")
    if f.get("total_liquidity_usd") is not None:
        lines.append(f"- **Total tracked liquidity:** "
                     f"{fmt_usd(f['total_liquidity_usd'])} across "
                     f"{f.get('pool_count_tracked')} pools (top page)")
        top = f.get("top_pool") or {}
        lines.append(f"- **Largest pool:** {top.get('name')} — "
                     f"{fmt_usd(top.get('reserve_usd'))} "
                     f"({f.get('top_pool_share_pct', 0):.1f}% of tracked "
                     f"liquidity), 24h volume {fmt_usd(top.get('volume_24h'))}"
                     + (f", created {str(top.get('created_at'))[:10]}"
                        if top.get("created_at") else ""))
        lines.append("")
        lines.append("| Pool | Liquidity | 24h volume |")
        lines.append("|---|---|---|")
        for p in f.get("pools") or []:
            lines.append(f"| {p['name']} | {fmt_usd(p['reserve_usd'])} | "
                         f"{fmt_usd(p['volume_24h'])} |")
        lines.append("")
    else:
        lines.append("- ⚠️ Pool data unavailable (GeckoTerminal request "
                     "failed or no pools tracked).")
        lines.append("")
    lines.append("## Holder Concentration")
    lines.append("")
    if f.get("holders_count") is not None:
        lines.append(f"- **Holders:** {fmt_num(f['holders_count'])} "
                     "(GeckoTerminal)")
        lines.append(f"- **Distribution:** top 10 hold "
                     f"{f.get('holders_top10_pct', 0):.1f}% · holders 11–20 "
                     f"hold {f.get('holders_11_20_pct', 0):.1f}% · holders "
                     f"21–40 hold {f.get('holders_21_40_pct', 0):.1f}% · "
                     f"everyone else {f.get('holders_rest_pct', 0):.1f}% "
                     "(largest accounts typically include exchange, bridge "
                     "and liquidity-pool wallets)")
    else:
        lines.append("- ⚠️ Holder distribution unavailable from "
                     "GeckoTerminal for this token.")
    if f.get("rpc_top10_pct") is not None:
        lines.append(f"- **On-chain cross-check (Solana RPC):** largest "
                     f"account holds {f['rpc_top1_pct']:.1f}% of supply; "
                     f"top 10 accounts hold {f['rpc_top10_pct']:.1f}%; "
                     f"top 20 hold {f['rpc_top20_pct']:.1f}% (largest "
                     "accounts include exchange/pool wallets).")
    elif f.get("address"):
        lines.append("- On-chain largest-account cross-check unavailable "
                     "this run (public RPC rate limit) — GeckoTerminal "
                     "distribution above is the primary source.")
    lines.append("")
    lines.append("## Security & Risk Flags")
    lines.append("")
    if f.get("gt_score") is not None:
        lines.append(f"- **GeckoTerminal GT Score:** {f['gt_score']:.1f} / 100")
    def auth_str(v):
        if v == "unknown":
            return "unknown (not reported by data sources)"
        return f"ACTIVE — {v}" if v else "revoked / none"

    lines.append(f"- **Mint authority:** {auth_str(f.get('mint_authority'))}")
    lines.append(f"- **Freeze authority:** "
                 f"{auth_str(f.get('freeze_authority'))}")
    lines.append(f"- **Project presence:** website "
                 f"{'listed' if f.get('has_website') else 'not listed'}, "
                 f"socials {'listed' if f.get('has_socials') else 'not listed'} "
                 "(GeckoTerminal token info)")
    lines.append("")
    if flags:
        lines.append("| Level | Flag | Basis |")
        lines.append("|---|---|---|")
        for level, title, detail in flags:
            lines.append(f"| {LEVEL_ICON[level]} {level} | {title} | "
                         f"{detail} |")
        lines.append("")
    lines.append("## Peer Comparison — Solana Ecosystem (CoinGecko)")
    lines.append("")
    if f.get("peers"):
        lines.append("Peers are the Solana-ecosystem tokens closest in "
                     "market cap (stablecoins excluded), selected from "
                     "CoinGecko's category market list.")
        lines.append("")
        lines.append("| Token | Price | Market cap | 24h vol | 24h | 7d | 30d |")
        lines.append("|---|---|---|---|---|---|---|")
        lines.append(f"| **{f.get('name')} ({f.get('symbol')})** | "
                     f"{fmt_usd(f.get('price_usd'), 6)} | "
                     f"{fmt_usd(f.get('market_cap_usd'))} | "
                     f"{fmt_usd(f.get('volume_24h_usd'))} | "
                     f"{fmt_pct(f.get('chg_24h'), 1)} | "
                     f"{fmt_pct(f.get('chg_7d'), 1)} | "
                     f"{fmt_pct(f.get('chg_30d'), 1)} |")
        for p in f["peers"]:
            lines.append(f"| {p['name']} ({p['symbol']}) | "
                         f"{fmt_usd(p['price'], 6)} | "
                         f"{fmt_usd(p['market_cap'])} | "
                         f"{fmt_usd(p['volume_24h'])} | "
                         f"{fmt_pct(p['chg_24h'], 1)} | "
                         f"{fmt_pct(p['chg_7d'], 1)} | "
                         f"{fmt_pct(p['chg_30d'], 1)} |")
        lines.append("")
    else:
        lines.append("- ⚠️ Peer list unavailable (CoinGecko category "
                     "request failed).")
        lines.append("")
    lines.append("## Data Provenance")
    lines.append("")
    lines.append("Every figure above comes from one of these responses, "
                 "fetched during this run (cache TTL "
                 f"{CACHE_TTL_SECONDS}s; key parameters are never logged):")
    lines.append("")
    lines.append("| Data | Source | Endpoint | Fetched at (UTC) | Status |")
    lines.append("|---|---|---|---|---|")
    seen_prov: set[tuple[str, str]] = set()
    for row in src.provenance:
        key = (row["figure"], row["endpoint"])
        if key in seen_prov:
            continue
        seen_prov.add(key)
        status = "ok" if row["ok"] else f"FAILED ({row['error']})"
        lines.append(f"| {row['figure']} | {row['source']} | "
                     f"`{row['endpoint']}` | {row['fetched_at']} | "
                     f"{status} |")
    lines.append("")
    lines.append("---")
    lines.append("*Generated by the Token Due-Diligence Agent for the "
                 "CoinGecko × Superteam “Long Tail” hackathon. Data: "
                 "CoinGecko API + CoinGecko GeckoTerminal API + Solana "
                 "JSON-RPC. Not financial advice.*")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a CoinGecko-data due-diligence memo for a "
                    "Solana token.")
    parser.add_argument("token", help="Solana mint address, symbol, or name "
                                      "(e.g. SOL, JUP, or a base58 address)")
    parser.add_argument("--out", default="memos",
                        help="directory for the memo file (default: memos/)")
    parser.add_argument("--fresh", action="store_true",
                        help="ignore the local response cache")
    args = parser.parse_args(argv)

    src = Sources(use_cache=not args.fresh)
    try:
        ident = resolve(src, args.token)
    except ResolutionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    facts = collect(src, ident)
    memo = render_memo(facts, src, utc_now())

    os.makedirs(args.out, exist_ok=True)
    slug = (facts.get("symbol") or "token").lower()
    path = os.path.join(args.out, f"memo-{slug}.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(memo)
    print(memo)
    print(f"\n[memo saved to {path}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
