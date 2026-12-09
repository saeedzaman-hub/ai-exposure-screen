# AI Exposure Screen

**Find the AI risk hiding in "safe" stocks.** Some utilities and industrials trade like AI stocks: when AI chip stocks sell off, they fall too, even though standard sector labels and risk reports call them low-risk. This tool scores every S&P 500 stock on that exposure and shows which positions in a portfolio carry it.

**[Open the live tool](https://saeedzaman-hub.github.io/ai-exposure-screen/)**

![The tool](docs/screenshot.png)

## Result

On 32 AI sell-off days since 2024, we ranked S&P 500 stocks not labelled AI into ten equal groups by AI score, using only scores known before each day:

- Returns fall steadily from **+1.4%** (bottom 10%) to **-2.1%** (top 10%).
- The top 10% did worse than the bottom 10% on **31 of 32** days.
- On 15 ordinary sell-offs with no AI news, the pattern mostly disappears. The score picks up AI risk, not general riskiness.
- A regression controlling for market beta, Nasdaq beta, size, momentum, volatility and industry gives t ≈ -7.

![Proof](docs/proof.png)

## Who it is for

Portfolio managers and risk teams. Paste holdings and weights to see:
- the share of the portfolio in High AI exposure stocks outside tech
- which positions they are
- how those positions did on every AI sell-off, compared with the rest of the portfolio

## How it works

1. **Score:** a 250-day regression of each stock's daily return on the S&P 500 and an equal-weight basket of six AI chip stocks (NVDA, AVGO, AMD, MU, ANET, MRVL). The basket coefficient is the AI exposure score.
2. **AI-labelled:** a fixed rule covering the GICS Information Technology sector, US members of the Nasdaq CTA AI Index, plus Amazon, Alphabet, Meta, Microsoft and Oracle.
3. **AI sell-off days:** any day since 2024 when the chip basket fell at least 3.5% more than the market explains (32 days). There is no hand-picking.
4. **Test:** only scores estimated before each day are used, and ordinary sell-offs serve as the control.

## Code (run in this order)

| Step | Script | What it does |
|---|---|---|
| 1 | `prep.py` | Builds daily return and market-cap panels from Compustat |
| 2 | `sectors.py` | GICS sector and industry groups |
| 3 | `fm.py` | Scores, event days, Fama-MacBeth cross-sections |
| 4 | `rob2.py`, `nqintel.py` | Robustness checks (exclusions, cutoffs, placebo, Nasdaq AI index basket) |
| 5 | `capex.py`, `guid_code.py`, `guid_reg.py` | Hyperscaler capex guidance test (supporting evidence) |
| 6 | `step45.py`, `buckets.py`, `scen.py` | Out-of-sample check, group returns, scenario replays |
| 7 | `charts.py`, `charts_deck.py`, `results_xlsx.py` | Charts and results workbook |
| 8 | `tool_data.py`, `tool_export.py`, `tool_proof.py` | Builds `data.json` for the tool |

Data: Compustat daily security files via WRDS (licensed, not included). Place the CSV extracts in `raw/` to rerun.

## Team

Simon Business School, University of Rochester. FIN 465 Applied Finance Project, Group 4: Md Saeed Zaman, Aditya Nair, Jugal Chawla, Adarshini, Yashvi Gandhi. Advisors: Prof. Daniel Burnside and Derek Mohr.

*A research project, not investment advice.*
