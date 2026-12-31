# Do You Need to Copy Buffett?

**Can investors match Berkshire Hathaway without copying Warren Buffett’s stock selections?** This repository accompanies Chih Chung Yang’s research on long-only portfolios, financing and drawdowns. The last observation is December 2025.

## Start with the numbers

| Test | Result | Evidence |
| --- | --- | --- |
| All 29 rules available in 1970, bills + 100 bp | None matched Berkshire in 1970–1989. Two did with free loans. | [Hindsight](data/hindsight.csv) |
| Enter each rule after its assigned study | 4 of 12 earlier and 11 of 17 later portfolios matched Berkshire at L1. | [All 29 portfolios](data/main_portfolios.csv) |
| Change the benchmark | Only 5 of 17 later portfolios beat the S&P 500 under identical financing. | [Later portfolios](tables/table_06.csv) |
| Three separate decades in SPY | Borrowing helped in 2006–2015. Unlevered SPY already led in 2016–2025. | [Decades](tables/table_07.csv) · [Loan costs](tables/table_08.csv) |
| Approximate Buffett’s trust instructions | From April 2014, 90% SPY and 10% bills earned 12.47% annually vs. 12.59% for BRK.A. Moving the start to May reverses the ordering. | [Trust](tables/table_10.csv) · [Adjacent starts](tables/table_11.csv) |

L1 estimates financing from reported float, parent debt, cash and market equity. It can fall below 1. The baseline charges one-month Treasury bills plus 100 basis points per year on borrowing. All percentages in the table files are in percentage units. A match requires at least Berkshire’s compound return. The stricter test also requires no deeper drawdown.

## Verify in two stages

1. **Offline arithmetic.** Download or clone the repository and run `python verify.py` with Python 3.10 or later. No API key or third-party package is required. It checks the data manifest, dates, cohort counts, publication comparisons and wealth arithmetic. It cannot establish the accuracy of the original quotes.
2. **Monthly reconstruction.** Follow [DATA.md](DATA.md) to obtain the underlying files from the publishers, run the backtest, compare all 25 tables cell by cell and check the 90/10 portfolio with an independent share ledger. The source files need to be supplied locally. Financial Modeling Prep and MSCI access may be required.

[Table index](tables/map.csv) · [Research rules and source links](inputs/strategies.csv) · [Accounting sources](data/filing_sources.csv) · [Research assumptions](METHODS.md)

## A review for a human or an AI assistant

> Start with verify.py and independently recalculate the cohort counts. Look for any comparison that uses a different first month for Berkshire and the test portfolio. Trace the 2014 trust result from terminal wealth. Inspect how one month of delay affects the conclusion. Then review publication timing, the definition of leverage, trading and financing costs, overlapping windows, and whether the evidence supports the interpretation. State which checks used underlying monthly returns and which used only the published tables. Never request an API key in chat.

The portfolios and dates are research choices. The subsequent performance of technology stocks cannot identify why Berkshire’s relative performance changed. Nothing here is a recommendation to incur debt. The paper draft, third-party raw data and credentials are excluded. The author designed the comparisons with assistance from OpenAI’s ChatGPT in implementation, drafting and verification.
