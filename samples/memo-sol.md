# Due-Diligence Memo — Solana (SOL)

- **Solana mint address:** `So11111111111111111111111111111111111111112`
- **CoinGecko ID:** solana · market-cap rank #7
- **Generated:** 2026-12-04 04:59:51 UTC
- **Risk flags:** 1 high · 1 warnings · 3 clear (data-derived only — see Security & Risk Flags)

> Research summary generated from public market and on-chain data. **Not financial advice.** Every figure below is traced in the Data Provenance section.

## Market Snapshot (CoinGecko)

| Metric | Value |
|---|---|
| Price | $67.50 |
| Market cap | $40,026,846,584 |
| Fully diluted valuation | $43,111,989,663 |
| 24h trading volume | $9,697,990,110 |
| Price change 24h / 7d / 30d | -4.51% / -7.10% / -25.77% |
| Circulating / total supply | 592,947,368 / 638,649,881 |
| All-time high | $293.31 (-77.0% from ATH) |
| GeckoTerminal on-chain price (cross-check) | $68.393279 |

## Price History — Last 30 Days (CoinGecko market_chart)

- Window: 31 daily closes, $95.960387 → $67.550836 (-29.61%)
- Range: low $67.550836 · high $95.960387
- Daily-return volatility: 3.24% per day
- Max drawdown inside window: -29.6%

## Liquidity — Solana DEX Pools (GeckoTerminal)

- **Total tracked liquidity:** $10,529,919,904 across 20 pools (top page)
- **Largest pool:** XMR / SOL — $2,194,711,847 (20.8% of tracked liquidity), 24h volume $1,748,110, created 2026-12-03

| Pool | Liquidity | 24h volume |
|---|---|---|
| XMR / SOL | $2,194,711,847 | $1,748,110 |
| MONERO / SOL | $2,194,610,115 | $2,084,563 |
| MONERO / SOL | $2,190,675,765 | $2,757,019 |
| MONERO / SOL | $2,135,581,339 | $2,724,010 |
| XRP / SOL | $755,186,505 | $1,733,404 |

## Holder Concentration

- **Holders:** 4,350,103 (GeckoTerminal)
- **Distribution:** top 10 hold 60.4% · holders 11–20 hold 4.3% · holders 21–40 hold 3.6% · everyone else 31.7% (largest accounts typically include exchange, bridge and liquidity-pool wallets)
- On-chain largest-account cross-check unavailable this run (public RPC rate limit) — GeckoTerminal distribution above is the primary source.

## Security & Risk Flags

- **GeckoTerminal GT Score:** 89.6 / 100
- **Mint authority:** revoked / none
- **Freeze authority:** revoked / none
- **Project presence:** website listed, socials listed (GeckoTerminal token info)

| Level | Flag | Basis |
|---|---|---|
| 🔴 HIGH | Holder concentration is high | Top 10 holders control 60.4% of supply. |
| 🟢 OK | Liquidity depth is reasonable | Tracked DEX liquidity is 26.31% of market cap. |
| 🟢 OK | Liquidity spread across pools | The largest pool holds 20.8% of tracked liquidity. |
| 🟢 OK | 30d volatility is contained | Daily-return volatility is 3.2% per day. |
| 🟡 WARN | Main pool is new | The largest liquidity pool was created 0 days ago. |

## Peer Comparison — Solana Ecosystem (CoinGecko)

Peers are the Solana-ecosystem tokens closest in market cap (stablecoins excluded), selected from CoinGecko's category market list.

| Token | Price | Market cap | 24h vol | 24h | 7d | 30d |
|---|---|---|---|---|---|---|
| **Solana (SOL)** | $67.50 | $40,026,846,584 | $9,697,990,110 | -4.5% | -7.1% | -25.8% |
| Chainlink (LINK) | $8.51 | $6,529,271,461 | $603,747,135 | -3.6% | -9.5% | -20.2% |
| Wrapped Bitcoin (WBTC) | $51,943.00 | $6,092,508,019 | $1,035,236,963 | -11.6% | -14.8% | -31.5% |
| Coinbase Wrapped BTC (CBBTC) | $51,685.00 | $5,636,113,926 | $1,267,718,734 | -11.8% | -15.0% | -31.7% |

## Data Provenance

Every figure above comes from one of these responses, fetched during this run (cache TTL 600s; key parameters are never logged):

| Data | Source | Endpoint | Fetched at (UTC) | Status |
|---|---|---|---|---|
| search 'SOL' | CoinGecko API | `https://api.coingecko.com/api/v3/search?query=SOL` | 2026-12-04 04:53:14 UTC | ok |
| coin detail solana | CoinGecko API | `https://api.coingecko.com/api/v3/coins/solana?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false` | 2026-12-04 04:53:18 UTC | ok |
| 30d price history solana | CoinGecko API | `https://api.coingecko.com/api/v3/coins/solana/market_chart?vs_currency=usd&days=30` | 2026-12-04 04:53:28 UTC | ok |
| on-chain token data (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/So11111111111111111111111111111111111111112` | 2026-12-04 04:53:28 UTC | ok |
| holder distribution, GT score, mint/freeze authority (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/So11111111111111111111111111111111111111112/info` | 2026-12-04 04:53:30 UTC | ok |
| Solana DEX pool liquidity (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/So11111111111111111111111111111111111111112/pools?page=1` | 2026-12-04 04:53:32 UTC | ok |
| on-chain total supply | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 04:59:18 UTC | ok |
| on-chain mint authorities | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 04:59:19 UTC | ok |
| on-chain largest accounts (top-20) | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 04:59:51 UTC | FAILED (HTTP 429) |
| Solana-ecosystem market list (peer selection) | CoinGecko API | `https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=solana-ecosystem&order=market_cap_desc&per_page=100&page=1&price_change_percentage=7d%2C30d` | 2026-12-04 04:54:07 UTC | ok |

---
*Generated by the Token Due-Diligence Agent for the CoinGecko × Superteam “Long Tail” hackathon. Data: CoinGecko API + CoinGecko GeckoTerminal API + Solana JSON-RPC. Not financial advice.*
