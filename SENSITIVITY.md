# What changes the comparison?

These checks vary specific assumptions of the January 1, 2027 working paper. They preserve the 29 strategies, monthly data vintage and original baseline. All comparisons use unrounded returns. A return match means the portfolio’s compound annual growth rate (CAGR) equals or exceeds Berkshire’s. A joint match also requires that the largest peak-to-trough loss at monthly closes be no deeper. Drawdowns include initial wealth.

## How much did the investor borrow?

From July 1989 through December 2025, the 438 monthly L1 targets based on eligible reports averaged 1.157× and peaked at 1.307×. The mean from March 2006 was 1.126×. March through December 2025 were the only months below 1×. During those ten months, the target was 0.881×, with the balance in bills. These are time averages of one target series. Each portfolio uses the dates available to it.

Five of 29 portfolios matched Berkshire’s compound return without borrowing. At L1 with bills plus 100 bp on debt, those five and another ten matched. Doubling estimated trading costs at L1 leaves seven. The counts compare the same portfolios on their original dates, with estimated trading costs also charged at 1×. A small increase in exposure can change a close ranking. The comparisons overlap and are descriptive. I report no standard errors.

## How much do trading estimates matter?

[Cost results for each portfolio](data/cost_sensitivity.csv) · [Cost construction](COSTS.md) · [Portfolio definitions](data/portfolio_key.csv)

Table 2 starts each portfolio in its own first eligible month and ends in December 2025. The 29 portfolios represent 12 distinct starts. Each path uses L1 after eligible reports and pays the one-month Treasury bill return plus an annual spread of 100 basis points on borrowing. Unused cash earns bills. Holding dates, positions, financing and drift fixed, I multiply the entire estimated trading charge by zero, one or two. This exercise differs from Table F1, which shows six accounts over the same 238 months beginning in March 2006.

| Trading assumption | Return, first 12 | Return, later 17 | Return, all 29 | Return and drawdown, all 29 |
|---|---:|---:|---:|---:|
| Zero estimated trading charges | 4 | 12 | 16 | 8 |
| Baseline | 4 | 11 | 15 | 5 |
| Twice estimated charges | 1 | 6 | 7 | 3 |
| Full commission estimate through 2006 only | 4 | 11 | 15 | 5 |

The first group enters before 2006. The second enters from 2006 onward. At twice the trading charge, MOM66, MOM, CAR4, IV1, VR1, TV1_20, IV1_20 and VR60 lose their return matches. The last row changes only the historical commission allocation. Under that scenario, MOM66 beats Berkshire by just 0.03 percentage points a year. It leaves half-spreads, turnover, the post-2006 commission schedule and borrowing unchanged.

**Volatility proxies.** TV1_20 and IV1_20 each invest half in each of the two lowest deciles. The baseline models trading with a bottom-quintile sort. The alternative uses turnover and half-spreads from the corresponding bottom decile, retaining the original two sets of holdings and their reset trades. Both are approximations. Neither measures actual executions for the two-decile mixture.

| March 2006 through December 2025 | Base CAGR | Alternative CAGR | Alternative drawdown |
|---|---:|---:|---:|
| TV1_20 | 12.51% | 11.92% | −40.65% |
| IV1_20 | 12.70% | 12.01% | −45.96% |
| BRK.A | 11.52% | 11.52% | −44.49% |

TV1_20 still passes both tests with the decile proxy. Its CAGR falls to 11.32% under the separate experiment that doubles all trading charges.

## What if the sample ended sooner?

[All eligible December endpoints](data/endpoint_sensitivity.csv) · [Original market comparisons](tables/table_29.csv)

For each December, keep the original Table 2 start dates and require at least 12 observations per path. The denominator for stocks counts portfolios. The denominator for the later S&P 500 Total Return Index counts unique starts from 2006 onward. The first complete set of six later starts is available in December 2020. A blank indicates no qualifying observations. The trust proxy always begins in April 2014.

| Year-end | L1 rules matching BRK.A | Unlevered index, later starts | L1 index, later starts | 90% SPY and 10% bills less BRK.A, annualized pp |
|---|---:|---:|---:|---:|
| 2020 | 20/29 | 5/6 | 6/6 | +2.22 |
| 2021 | 20/29 | 5/6 | 6/6 | +1.55 |
| 2022 | 16/29 | 0/6 | 3/6 | −1.38 |
| 2023 | 18/29 | 5/6 | 6/6 | −0.46 |
| 2024 | 16/29 | 5/6 | 6/6 | −0.64 |
| 2025 | 15/29 | 5/6 | 6/6 | −0.12 |

One year can change several rankings because the paths share returns. The [rolling ten-year tests](data/matched_decades.csv) address a different question by fixing the holding period and varying the start.

## What determines the two early exceptions?

[Historical tests](data/early_sensitivity.csv) · [Annual financing measures](data/annual_curves.csv)

All 29 rules are assumed known in January 1970. Each January through 1989 I apply the previous fiscal year’s ratio, subject to the stated exposure ceiling. Returns are monthly, with no trading charges. Berkshire’s comparison return compounds the annual performance table. Free waives interest on debt. Bills charges the bill rate. Base adds an annual percentage point to that rate. Idle funds earn bills in all three cases.

At a 3× cap and free borrowing, L1 through L5 yield 2, 2, 4, 7 and 0 matches. Each yields zero at the bill rate and at bills plus 100 bp. At the 3× cap, L1H, a separate estimate using higher parent debt and lower pool liquidity, gives the same counts as L1. A 2.5× or 2× L1 ceiling eliminates both free-loan matches. Only the 1975 and 1976 targets change when the ceiling falls from 3× to 2.5×. The maximum disclosure-based L1 used in the later test is 1.307×. None of these caps changes that test.

## Do premiums decline after publication?

[Publication comparisons](data/publication_sensitivity.csv) · [Exact dates for each rule](data/dated_premiums.csv)

The premium is the gross unlevered portfolio CAGR less the U.S. market CAGR over identical months. Each change is the post-publication premium less the earlier premium, in percentage points per year. A horizon of zero uses all available months on each side. Five and ten years take 60 or 120 adjacent observations per side. Missing pairs drop out. PE has no pre-period. The study-level calculation groups eligible rules by the reference-study field, averages within each study and gives every study equal weight.

Across 28 pairs the full-history mean change is −2.69 pp. Without BMXOP it is −2.02 pp. Fourteen of 15 study averages fall. For matched decades the 20-rule mean change is −0.23 pp, while the 19 remaining after excluding BMXOP average +1.09 pp. The corresponding 20-rule cross-sectional medians are 0.84 pp before and 2.50 pp after. The median of paired changes is a separate statistic, +1.71 pp. The sensitivity to the horizon and to one concentrated portfolio limits what these results can say about imitation.

## Reproduce

Run `python sensitivity.py` after `python reproduce.py --msci path/to/historyIndex.xls`. For a reduced run without the workbook, use `python reproduce.py` followed by `python sensitivity.py --folder results_without_msci`. The script uses the archived portfolio inputs and a separate monthly calculation. It compares the baseline with the main output before writing four CSVs to the selected results folder. Units are percent for compound returns and drawdowns, percentage points for gaps, and annualized basis points of equity for costs. A one in a match field marks success. Full source requirements are in [the data instructions](DATA.md).

## Review scope

Claude Code used separate code to check all 31 panels and both figures’ data in the first review. It also sampled the FY 2024 accounts. A second review recomputed the four sensitivity tests and checked FY 1993–2025 filing dates and published year-end float against source documents. Both reviews had access to the results. The first review covered [d33dde2](https://github.com/StanleyYang777/Do-You-Need-to-Copy-Buffett/commit/d33dde24518aae672648484b4945f9f45f988039) and the second covered [e8162ac](https://github.com/StanleyYang777/Do-You-Need-to-Copy-Buffett/commit/e8162ac691df7fe5618426e553aea750a5b3551f), each with the associated private inputs. These checks do not establish that investors could trade at the assumed prices or renew loans during a decline.
