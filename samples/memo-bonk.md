# Due-Diligence Memo — Bonk (BONK)

- **Solana mint address:** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- **CoinGecko ID:** bonk · market-cap rank #159
- **Generated:** 2026-12-04 05:00:59 UTC
- **Risk flags:** 1 high · 2 warnings · 2 clear (data-derived only — see Security & Risk Flags)

> Research summary generated from public market and on-chain data. **Not financial advice.** Every figure below is traced in the Data Provenance section.

## Market Snapshot (CoinGecko)

| Metric | Value |
|---|---|
| Price | $0.00000203 |
| Market cap | $178,233,756 |
| Fully diluted valuation | $178,233,756 |
| 24h trading volume | $34,520,899 |
| Price change 24h / 7d / 30d | -5.02% / -7.60% / -28.09% |
| Circulating / total supply | 87,994,263,572,814 / 87,994,263,585,992 |
| All-time high | $0.0000582 (-96.5% from ATH) |
| GeckoTerminal on-chain price (cross-check) | $0.00000202 |

## Price History — Last 30 Days (CoinGecko market_chart)

- Window: 31 daily closes, $0.00000307 → $0.00000202 (-34.06%)
- Range: low $0.00000202 · high $0.00000307
- Daily-return volatility: 4.64% per day
- Max drawdown inside window: -34.1%

## Liquidity — Solana DEX Pools (GeckoTerminal)

- **Total tracked liquidity:** $783,638.50 across 20 pools (top page)
- **Largest pool:** Bonk / SOL — $201,318.75 (25.7% of tracked liquidity), 24h volume $342,920.31, created 2026-05-01

| Pool | Liquidity | 24h volume |
|---|---|---|
| Bonk / SOL | $201,318.75 | $342,920.31 |
| Bonk / USDC | $188,737.76 | $539,985.78 |
| Bonk / SOL | $88,241.71 | $1,384.63 |
| Bonk / USDC | $63,021.70 | $46,384.52 |
| Bonk / SOL | $51,696.29 | $9,716.27 |

## Holder Concentration

- **Holders:** 1,021,296 (GeckoTerminal)
- **Distribution:** top 10 hold 40.6% · holders 11–20 hold 9.9% · holders 21–40 hold 11.7% · everyone else 37.8% (largest accounts typically include exchange, bridge and liquidity-pool wallets)
- On-chain largest-account cross-check unavailable this run (public RPC rate limit) — GeckoTerminal distribution above is the primary source.

## Security & Risk Flags

- **GeckoTerminal GT Score:** 62.4 / 100
- **Mint authority:** revoked / none
- **Freeze authority:** revoked / none
- **Project presence:** website listed, socials listed (GeckoTerminal token info)

| Level | Flag | Basis |
|---|---|---|
| 🟡 WARN | Holder concentration is elevated | Top 10 holders control 40.6% of supply. |
| 🔴 HIGH | Liquidity is thin vs. market cap | Tracked DEX liquidity is 0.44% of market cap. |
| 🟢 OK | Liquidity spread across pools | The largest pool holds 25.7% of tracked liquidity. |
| 🟢 OK | 30d volatility is contained | Daily-return volatility is 4.6% per day. |
| 🟡 WARN | Far below all-time high | Price is -96.5% from its all-time high. |

## Peer Comparison — Solana Ecosystem (CoinGecko)

Peers are the Solana-ecosystem tokens closest in market cap (stablecoins excluded), selected from CoinGecko's category market list.

| Token | Price | Market cap | 24h vol | 24h | 7d | 30d |
|---|---|---|---|---|---|---|
| **Bonk (BONK)** | $0.00000203 | $178,233,756 | $34,520,899 | -5.0% | -7.6% | -28.1% |
| Backpack (BP) | $0.711469 | $177,918,918 | $7,268,754 | -5.6% | -8.6% | -20.9% |
| Gate Wrapped BTC (GTBTC) | $51,956.00 | $179,961,459 | $116,684.00 | -11.8% | -14.4% | -31.2% |
| EUR CoinVertible (EURCV) | $1.08 | $184,680,012 | $185,170,827 | -0.1% | -1.6% | -4.0% |

## Data Provenance

Every figure above comes from one of these responses, fetched during this run (cache TTL 600s; key parameters are never logged):

| Data | Source | Endpoint | Fetched at (UTC) | Status |
|---|---|---|---|---|
| on-chain token data (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` | 2026-12-04 04:56:26 UTC | ok |
| coin detail bonk | CoinGecko API | `https://api.coingecko.com/api/v3/coins/bonk?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false` | 2026-12-04 04:56:27 UTC | ok |
| 30d price history bonk | CoinGecko API | `https://api.coingecko.com/api/v3/coins/bonk/market_chart?vs_currency=usd&days=30` | 2026-12-04 04:56:31 UTC | ok |
| holder distribution, GT score, mint/freeze authority (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info` | 2026-12-04 04:56:32 UTC | ok |
| Solana DEX pool liquidity (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/pools?page=1` | 2026-12-04 04:56:34 UTC | ok |
| on-chain total supply | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 05:00:26 UTC | ok |
| on-chain mint authorities | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 05:00:26 UTC | ok |
| on-chain largest accounts (top-20) | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 05:00:59 UTC | FAILED (HTTP 429) |
| Solana-ecosystem market list (peer selection) | CoinGecko API | `https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=solana-ecosystem&order=market_cap_desc&per_page=100&page=1&price_change_percentage=7d%2C30d` | 2026-12-04 04:54:07 UTC | ok |

---
*Generated by the Token Due-Diligence Agent for the CoinGecko × Superteam “Long Tail” hackathon. Data: CoinGecko API + CoinGecko GeckoTerminal API + Solana JSON-RPC. Not financial advice.*
