# Do You Need to Copy Buffett?

Chih Chung Yang · January 1, 2027 working paper · Last return month December 2025

Could investors have kept pace with Berkshire Hathaway using strategies they could read about at the time, with exposure based on the most recent usable Berkshire report? The simulation charges the investor a market borrowing rate. It does not assume that investors had access to insurance float.

## Read the evidence

| Question | Finding | Tables and data |
| --- | --- | --- |
| What if the investor knew all 29 rules in 1970? | No rule matched Berkshire in 1970–1989 at bills plus 100 bp. With free funding, two value rules did. | [Historical results](data/hindsight.csv) · [Adjacent start years](data/early_dates.csv) |
| How many matched from their eligible dates? | 15 of 29 matched the CAGR, 5 also matched drawdown, and 4 of those 5 had less than ten years. | [Table 2A](tables/table_03.csv) · [Table 2B](tables/table_04.csv) · [Charges](tables/table_33.csv) |
| Do dates matter? | Holding the same twelve rules fixed, the median number matching return moved from eight to seven across the two start groups. | [Fixed choices](data/fixed_menus.csv) · [Figure 1](figures/figure_1_decades.png) |
| Was borrowing necessary? | At the six later start dates, the S&P 500 matched five times unlevered and six times at L1. | [Table 4A](tables/table_07.csv) · [Market returns](tables/table_29.csv) |
| What if one held SPY? | Over all 276 decades, L1 raised return matches from 86 to 141 and lowered joint matches from 44 to 30. | [Table 5](tables/table_10.csv) · [All holding periods](tables/table_27.csv) |
| How close was the trust allocation? | From April 2014, 90% SPY and 10% bills earned 12.47% a year against 12.59% for BRK.A. One month later the ordering reverses. | [Table 6A](tables/table_11.csv) · [Timing](tables/table_12.csv) |

[Every table with its notes](TABLES.md) · [Methods and equations](METHODS.md) · [Signal definitions](data/portfolio_key.csv) · [Filing sources](data/filing_sources.csv)

## Follow the dates

- [Dated premiums](data/dated_premiums.csv) gives each assigned issue date, the exact before and after intervals, each separate CAGR and the financed entry. A horizon of zero means full available history. PE has no pre-period.
- [Annual financing ratios](data/annual_curves.csv) includes all 61 fiscal years and five uncapped measures. [Figure 2](figures/figure_2_leverage.png) plots them. First use is recorded separately for each definition. Fiscal 2025 contributes no sample return.
- [All decades](data/all_decades.csv) retains 29 strategies, including six with zero complete decades. Each eligible month through January 2016 starts a new account that runs for 120 months. [The 4,164 distinct portfolio-window comparisons](data/matched_decades.csv) use 319 unique starts. [The five-year comparison](data/all_five_year.csv) includes the shorter histories.
- Different entry months, strategy overlap, and shared return observations prevent interpreting these frequencies as independent trials. Publication dates are conventions. Revised databases and hindsight in choosing the rules limit claims about actual historical availability.

## Reproduce

Run `python verify.py` with Python 3.10 or later for a quick offline check. It requires only the standard library. For a full rebuild, follow [DATA.md](DATA.md). The full procedure compares all 34 table panels at published precision, checks 305 annual financing estimates and all 4,164 paired windows, and regenerates both figures. Source data access may be required.

The public tree excludes the manuscript, price histories, third-party return series, provider workbooks, and credentials. The author specified the research questions and comparisons. OpenAI’s ChatGPT assisted with implementation, English drafting, and verification. The tests are historical comparisons with hypothetical borrowing terms.
