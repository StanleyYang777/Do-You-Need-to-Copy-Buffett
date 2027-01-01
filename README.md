# Do You Need to Copy Buffett?

Chih Chung Yang · Revised working paper · January 1, 2027 · Last return month December 2025

What can investors learn from Buffett if they cannot select stocks as he did? This study asks whether they could have matched Berkshire’s returns and drawdowns with published strategies or a broad index. The investor uses a financing ratio estimated from Berkshire’s latest eligible accounts, deducts both borrowing costs and estimated trading costs, and pays an annual spread of one percentage point over Treasury bills on debt. Insurance float and a callable margin loan have different risks.

The early record was exceptionally hard to match. Later comparisons depend on the cost of trading and on the year the sample ends. A more transferable lesson is to arrange financing that lets the investor withstand a large loss. The comparison cannot isolate the effects of company size, imitation or shifts in market leadership.

[Sensitivity tests and downloadable results](SENSITIVITY.md) cover all 29 portfolios, December endpoints, alternative financing ratios and publication samples.

## Read the evidence

| Question | Finding | Tables and data |
| --- | --- | --- |
| What if the investor knew all 29 rules in 1970? | At the bill rate, no strategy matched under any of five financing measures. With free loans, two matched at the 3× L1 cap and none at 2.5×. | [Historical results](data/hindsight.csv) · [Adjacent start years](data/early_dates.csv) |
| How many matched from their eligible dates? | Five of 29 matched growth at 1×. The same five and ten others matched at L1, which averaged 1.16× across the full disclosure period. Doubling estimated trading costs leaves seven matches at L1. Berkshire had a smaller drawdown in 22 comparisons. Only five met both tests. All five selected for low total or residual volatility. Four share the same 119 months. | [Table 2A](tables/table_03.csv) · [Table 2B](tables/table_04.csv) · [Trading costs](tables/table_30.csv) |
| Do dates matter? | Holding the same twelve rules fixed, the median number matching return moved from eight to seven across the two start groups. | [Fixed choices](data/fixed_menus.csv) · [Figure 1](figures/figure_1_decades.png) |
| Was borrowing necessary? | For the same six later starts, the S&P 500 matched 5/6 unlevered and 6/6 at L1 through 2025. Ending in 2022 gives 0/6 and 3/6. | [Table 4A](tables/table_07.csv) · [Market returns](tables/table_29.csv) |
| What if one held SPY? | Over all 276 decades, L1 raised return matches from 86 to 141 and lowered joint matches from 44 to 30. | [Table 5](tables/table_10.csv) · [All holding periods](tables/table_27.csv) |
| How close was the trust allocation? | From April 2014, 90% SPY and 10% bills earned 12.47% a year against 12.59% for BRK.A. Delaying entry one month reverses the ranking. The annualized gap through 2022 was −1.38 pp. | [Table 6A](tables/table_11.csv) · [Timing](tables/table_12.csv) |

[Every table with its notes](TABLES.md) · [Methods and equations](METHODS.md) · [Signal definitions](data/portfolio_key.csv) · [Filing sources](data/filing_sources.csv)

## How to read Figure 1

Each date begins a new ten-year investment. The top panel plots annualized return gaps in percentage points. The lower panel counts portfolios out of a fixed twelve. The solid line counts those matching or beating Berkshire’s CAGR. The dashed line counts the subset whose maximum drawdown was also no deeper. The index is excluded from the count. For January 2006 through December 2015 the two numbers are 5 and 0.

![Ten-year investments in a fixed set of twelve portfolios](figures/figure_1_decades.png)

The investor pays bills plus 100 bp on debt and a half-spread plus commission on turnover and rebalancing. The scaled index assumes monthly underlying turnover of 0.35%. See [Frey et al.](https://huggingface.co/datasets/tidy-finance/factor-library) for the proxies, [French (2008), Table V](https://doi.org/10.1111/j.1540-6261.2008.01368.x) for the inputs through 2006, and [cost calculations](COSTS.md) for the one-way commission assumptions of 5 bp in 2007–2009, 3 bp in 2010–2019 and 1 bp thereafter.

## Follow the dates

- [Dated premiums](data/dated_premiums.csv) gives each assigned issue date, the exact before and after intervals, each separate CAGR and the financed entry. A horizon of zero means full available history. PE has no pre-period.
- [Annual financing ratios](data/annual_curves.csv) includes all 61 fiscal years and five uncapped measures. [Figure 2](figures/figure_2_leverage.png) plots them. First use is recorded separately for each definition. Fiscal 2025 uses the annual report’s approximate $176 billion float. The report first qualifies in April 2026, beyond the sample.
- [All decades](data/all_decades.csv) retains 29 strategies, including six with zero complete decades. Each eligible month through January 2016 starts a new account that runs for 120 months. [The 4,164 distinct portfolio-window comparisons](data/matched_decades.csv) use 319 unique starts. [The five-year comparison](data/all_five_year.csv) includes the shorter histories.
- Different entry months, strategy overlap, and shared return observations prevent interpreting these frequencies as independent trials. Publication dates are conventions. Revised databases and hindsight in choosing the rules limit claims about actual historical availability.

## Reproduce

Run `python verify.py` with Python 3.10 or later for a quick offline check. It requires only the standard library. For a full rebuild, follow [DATA.md](DATA.md). The full procedure compares all 31 table panels at published precision, checks 305 annual financing estimates and all 4,164 paired windows, and regenerates both figures. A full rebuild requires separately obtained source data. Run `python check_costs.py` for the cost schedules and add `--f1` after rebuilding the monthly series.

The public tree excludes the manuscript, price histories, third-party return series, provider workbooks, and credentials. The author specified the research questions and comparisons. OpenAI’s ChatGPT assisted with implementation, English drafting, and verification. Claude Code used separate code to check all 31 panels and both figures’ data in the first review. It also sampled the FY 2024 accounts. A second review recomputed the four sensitivity tests and checked FY 1993–2025 filing dates and published year-end float against source documents. Both reviews had access to the results. The tests are historical comparisons with hypothetical borrowing terms.
