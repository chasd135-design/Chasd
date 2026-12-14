# Token Due-Diligence Agent

**CoinGecko × Superteam "Long Tail" Hackathon — AI Agents track**

Give the agent a Solana token — a mint address, a symbol, or a name — and it
produces a short **due-diligence memo** in Markdown. Every number in the memo
is traced to a specific API response in a *Data Provenance* section
(endpoint + fetch timestamp), so a reader can verify each figure instead of
trusting the agent.

> Research tool only. Nothing in the memo is financial advice.

## What the memo contains

| Section | Data | Source |
|---|---|---|
| Market snapshot | Price, market cap, FDV, 24h volume, 24h/7d/30d change, supply, ATH distance | CoinGecko API `/coins/{id}` |
| Price history | 30 days of daily closes → return, range, daily-return volatility, max drawdown | CoinGecko API `/coins/{id}/market_chart` |
| Liquidity | Total tracked DEX liquidity, largest pools, pool concentration, pool age | GeckoTerminal API `/networks/solana/tokens/{address}/pools` |
| Holder concentration | Holder count + distribution (top 10 / 11–20 / 21–40 / rest) | GeckoTerminal API `/networks/solana/tokens/{address}/info` |
| Security flags | Mint authority, freeze authority, honeypot flag, GT Score — each cross-checked against the chain | GeckoTerminal `/info` + Solana JSON-RPC `getAccountInfo` |
| On-chain cross-checks | Total supply (`getTokenSupply`), largest accounts (`getTokenLargestAccounts`) | Solana JSON-RPC |
| Risk flags | Data-derived 🟢/🟡/🔴 flags with stated thresholds and the exact figure behind each | Computed from the data above |
| Peer comparison | 3 Solana-ecosystem tokens closest in market cap (stablecoins excluded) | CoinGecko API `/coins/markets?category=solana-ecosystem` |
| Data provenance | One row per figure group: source, endpoint, fetch time, status | Logged during the run |

## How CoinGecko and Solana are used

**CoinGecko is the core data source.** Market data, price history and the
peer universe come from the CoinGecko REST API; on-chain market data
(liquidity pools, holder distribution, GT Score, mint/freeze authority
reporting) comes from CoinGecko's on-chain product, the GeckoTerminal API.

**Solana is used substantively, not as a label:**

- The subject assets are Solana-ecosystem tokens, resolved to their Solana
  mint addresses (via CoinGecko `platforms` / GeckoTerminal).
- Liquidity is measured on real Solana DEX pools (Raydium, Orca, Meteora…)
  through GeckoTerminal.
- Mint authorities, freeze authorities and total supply are verified
  directly against the Solana blockchain through the public JSON-RPC —
  the chain itself is the ground truth when sources disagree.
- Holder concentration from GeckoTerminal is cross-checked against the
  chain's largest token accounts when the public RPC allows it.

## Quick start

Requirements: **Python 3.10+** (standard library only — nothing to install).

```bash
# 1. Get the code
git clone <this-repo> && cd long-tail-hackathon

# 2. (Optional) add a free CoinGecko Demo key for higher rate limits
cp .env.example .env   # then edit in your key — or skip, it runs keyless

# 3. Run it: symbol, name, or Solana mint address
python3 agent.py SOL
python3 agent.py JUP
python3 agent.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263   # BONK by address

# Options
python3 agent.py bonk --out memos/   # choose output directory
python3 agent.py bonk --fresh        # bypass the 10-minute response cache
```

The memo is printed to stdout and saved to `<out>/memo-<symbol>.md`.
Sample outputs are in [`samples/`](samples/) (`memo-sol.md`, `memo-jup.md`,
`memo-bonk.md`).

Exit codes: `0` success (sections that a data source refused are marked
⚠️ in the memo), `2` the token could not be resolved.

## API keys and rate limits

The agent runs **keyless** out of the box:

| Source | Access | Published limit |
|---|---|---|
| CoinGecko public API | Keyless, shared per-IP pool | ~5–15 calls/min (CoinGecko Support) |
| CoinGecko Demo plan (optional) | Free key, `x_cg_demo_api_key` | 30 calls/min, 10,000 calls/month (CoinGecko pricing page) |
| GeckoTerminal API | Keyless | 30 calls/min (CoinGecko Support / GT FAQ) |
| Solana public RPC | Keyless | Best-effort; `getTokenLargestAccounts` is frequently 429'd |

To use a key, set environment variables (see `.env.example`):

```bash
export COINGECKO_API_KEY="CG-..."        # Demo key (or Pro key)
export COINGECKO_API_PLAN="demo"         # "demo" (default) or "pro"
export SOLANA_RPC_URL="https://..."      # optional custom RPC endpoint
```

**Never commit a real key.** Keys are read from the environment only, and
the provenance log strips key parameters from every URL it records.

The client paces requests per host, honours `Retry-After`, retries 429/5xx
with exponential backoff, and caches GET responses on disk for 10 minutes
(`.cache/`, git-ignored) so repeated runs are cheap and polite.

### Graceful degradation

If a source fails, the memo is still produced and the affected section is
marked unavailable with the reason in the provenance table:

- **No CoinGecko key / keyless 429s:** pacing + backoff + cache normally
  carry a run through; the Demo key removes most pressure.
- **Solana public RPC `getTokenLargestAccounts`:** rate-limited so often on
  the free endpoint that the memo treats GeckoTerminal's holder
  distribution as primary and the RPC largest-accounts check as an
  optional cross-check (it succeeds intermittently; a custom
  `SOLANA_RPC_URL` fixes it).
- **GeckoTerminal `total_reserve_in_usd`** is unreliable for wrapped
  native assets, so liquidity is always computed by summing pool reserves.

## Project layout

```
agent.py          the whole agent (stdlib-only, ~1 file by design)
samples/          three sample memos (SOL, JUP, BONK) from live runs
memos/            default output directory
.env.example      documented environment variables (no real keys)
BUILD_LOG.md      design decisions, API findings, test results
```

## Roadmap

- [x] Stage 1 — CLI agent, live data, provenance, sample memos
- [ ] Stage 2 — Demo video (≤ 3 min) walking through a live memo
- [ ] Stage 3 — Screenshots/GIFs for this README; final packaging

## Data sources & docs

- CoinGecko API: https://www.coingecko.com/en/api · https://docs.coingecko.com
- GeckoTerminal API: https://apiguide.geckoterminal.com ·
  https://support.coingecko.com/articles/6867086195-does-geckoterminal-have-an-api
- Solana JSON-RPC: https://solana.com/docs/rpc

*Built for the CoinGecko × Superteam "Long Tail" hackathon (build window
2026-12-01 → 2026-12-15). Data provided by CoinGecko.*
