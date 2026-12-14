# Due-Diligence Memo — Jupiter (JUP)

- **Solana mint address:** `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- **CoinGecko ID:** jupiter-exchange-solana · market-cap rank #76
- **Generated:** 2026-12-04 05:00:25 UTC
- **Risk flags:** 2 high · 2 warnings · 1 clear (data-derived only — see Security & Risk Flags)

> Research summary generated from public market and on-chain data. **Not financial advice.** Every figure below is traced in the Data Provenance section.

## Market Snapshot (CoinGecko)

| Metric | Value |
|---|---|
| Price | $0.231561 |
| Market cap | $768,444,596 |
| Fully diluted valuation | $1,588,455,854 |
| 24h trading volume | $72,198,497 |
| Price change 24h / 7d / 30d | -0.22% / -6.43% / -3.91% |
| Circulating / total supply | 3,319,369,204 / 6,861,485,487 |
| All-time high | $2.00 (-88.4% from ATH) |
| GeckoTerminal on-chain price (cross-check) | $0.233379 |

## Price History — Last 30 Days (CoinGecko market_chart)

- Window: 31 daily closes, $0.263658 → $0.23155 (-12.18%)
- Range: low $0.217189 · high $0.266585
- Daily-return volatility: 5.00% per day
- Max drawdown inside window: -18.5%

## Liquidity — Solana DEX Pools (GeckoTerminal)

- **Total tracked liquidity:** $3,505,769 across 20 pools (top page)
- **Largest pool:** JUP / SOL — $1,585,813 (45.2% of tracked liquidity), 24h volume $2,662,259, created 2024-03-19

| Pool | Liquidity | 24h volume |
|---|---|---|
| JUP / SOL | $1,585,813 | $2,662,259 |
| JUP / SOL | $464,344.81 | $2,372,321 |
| JUP / JitoSOL | $341,016.03 | $157,979.31 |
| JUP / USDC | $196,599.66 | $533,412.23 |
| JUP / bSOL | $179,354.81 | $44,739.78 |

## Holder Concentration

- **Holders:** 825,254 (GeckoTerminal)
- **Distribution:** top 10 hold 64.6% · holders 11–20 hold 6.4% · holders 21–40 hold 5.7% · everyone else 23.3% (largest accounts typically include exchange, bridge and liquidity-pool wallets)
- On-chain largest-account cross-check unavailable this run (public RPC rate limit) — GeckoTerminal distribution above is the primary source.

## Security & Risk Flags

- **GeckoTerminal GT Score:** 89.6 / 100
- **Mint authority:** revoked / none
- **Freeze authority:** revoked / none
- **Project presence:** website not listed, socials listed (GeckoTerminal token info)

| Level | Flag | Basis |
|---|---|---|
| 🔴 HIGH | Holder concentration is high | Top 10 holders control 64.6% of supply. |
| 🔴 HIGH | Liquidity is thin vs. market cap | Tracked DEX liquidity is 0.46% of market cap. |
| 🟢 OK | Liquidity spread across pools | The largest pool holds 45.2% of tracked liquidity. |
| 🟡 WARN | High 30d volatility | Daily-return volatility is 5.0% per day. |
| 🟡 WARN | Less than half the supply is circulating | Only 48.4% of total supply is in circulation — future unlocks can dilute holders. |

## Peer Comparison — Solana Ecosystem (CoinGecko)

Peers are the Solana-ecosystem tokens closest in market cap (stablecoins excluded), selected from CoinGecko's category market list.

| Token | Price | Market cap | 24h vol | 24h | 7d | 30d |
|---|---|---|---|---|---|---|
| **Jupiter (JUP)** | $0.231561 | $768,444,596 | $72,198,497 | -0.2% | -6.4% | -3.9% |
| Jito Staked SOL (JITOSOL) | $88.65 | $679,225,823 | $38,975,037 | -4.4% | -5.7% | -24.9% |
| Render (RENDER) | $1.22 | $677,019,337 | $65,731,405 | -4.0% | -9.6% | -16.6% |
| Invesco Short Duration US Government Securities Fund (USTB) | $11.30 | $667,343,318 | $0 | +0.0% | +0.1% | +0.3% |

## Data Provenance

Every figure above comes from one of these responses, fetched during this run (cache TTL 600s; key parameters are never logged):

| Data | Source | Endpoint | Fetched at (UTC) | Status |
|---|---|---|---|---|
| search 'JUP' | CoinGecko API | `https://api.coingecko.com/api/v3/search?query=JUP` | 2026-12-04 04:55:39 UTC | ok |
| coin detail jupiter-exchange-solana | CoinGecko API | `https://api.coingecko.com/api/v3/coins/jupiter-exchange-solana?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false` | 2026-12-04 04:55:43 UTC | ok |
| 30d price history jupiter-exchange-solana | CoinGecko API | `https://api.coingecko.com/api/v3/coins/jupiter-exchange-solana/market_chart?vs_currency=usd&days=30` | 2026-12-04 04:55:47 UTC | ok |
| on-chain token data (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN` | 2026-12-04 04:55:47 UTC | ok |
| holder distribution, GT score, mint/freeze authority (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info` | 2026-12-04 04:55:50 UTC | ok |
| Solana DEX pool liquidity (GeckoTerminal) | CoinGecko GeckoTerminal API | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools?page=1` | 2026-12-04 04:55:52 UTC | ok |
| on-chain total supply | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 04:59:52 UTC | ok |
| on-chain mint authorities | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 04:59:53 UTC | ok |
| on-chain largest accounts (top-20) | Solana JSON-RPC (on-chain cross-check) | `https://api.mainnet-beta.solana.com` | 2026-12-04 05:00:25 UTC | FAILED (HTTP 429) |
| Solana-ecosystem market list (peer selection) | CoinGecko API | `https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=solana-ecosystem&order=market_cap_desc&per_page=100&page=1&price_change_percentage=7d%2C30d` | 2026-12-04 04:54:07 UTC | ok |

---
*Generated by the Token Due-Diligence Agent for the CoinGecko × Superteam “Long Tail” hackathon. Data: CoinGecko API + CoinGecko GeckoTerminal API + Solana JSON-RPC. Not financial advice.*
