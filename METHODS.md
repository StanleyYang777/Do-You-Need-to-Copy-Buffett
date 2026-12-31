# How to read the tests

## A portfolio’s first month

Event is the month after the assigned paper or January after a publication recorded only by year. Start is the later of event and July 1989 when the trading schedule begins. Revisions to databases and earlier working papers can make these dates imperfect. Trial portfolios are long-only versions of research ideas, with retrospectively specified combinations.

The 1970–1989 comparison deliberately gives all rules advance availability. It applies prior year-end financing in January and omits trading charges. The publication comparison starts the two portfolios and the market on the same date. Its before/after premium calculation uses gross, unlevered portfolio CAGR minus the broad U.S. market CAGR. The matched five- and ten-year tests require enough months on both sides.

## Financing and costs

L1 equals one plus the sum of insurance float and identifiable parent debt less parent and insurer cash, divided by market equity. The baseline waits until the first full month after a usable filing. Missing disclosures keep the previous value. The ratio falls below one when cash exceeds the two sources of financing. Unused cash earns the bill return. Each monthly target is capped at three times equity.

Monthly return equals the exposure times the portfolio return, plus interest on unused cash, less interest on borrowed amounts and estimated trading charges. A spread in annual basis points is divided by 120,000. Free waives all borrowing interest. Bills charges the bill rate. Base and High add 100 and 300 bp. Fixed 1.10× and 1.20× reset monthly.

The trading schedule is a model. Charges combine a one-way half-spread and commission applied to underlying turnover and changes in exposure after drift. The initial exposure has no reset charge. Unlevered fund and index series use the published return, while long-only stock sorts also pay implementation costs without borrowing. The scaled index assumption is 0.35% turnover per month plus exposure adjustments. Taxes, market impact, funding interruptions and investor-specific loan terms are outside the test.

## Trust proxy

The [2013 Berkshire letter, PDF p. 19](https://www.berkshirehathaway.com/letters/2013ltr.pdf#page=19) recommended a low-cost S&P 500 fund and short-term government bonds for the trust. It [became public on March 1, 2014](https://www.berkshirehathaway.com/news/feb2714.pdf). The test begins in April. March requires the previous close, before publication. May delays entry another month. SPY, one-month bills and January rebalancing are research choices. The actual trust comparison has no borrowing. L1 and fixed leverage in data/trust.csv are separate experiments.

## Data and audit boundaries

- [Annual return table](https://www.berkshirehathaway.com/2025ar/2025ar.pdf#page=23), [annual reports](https://www.berkshirehathaway.com/reports.html) and [SEC filings](https://www.sec.gov/edgar/browse/?CIK=1067983) support the accounting and annual inputs. Class A prices before 1980 are estimates from rounded annual returns. The calculation adjusts the Class B share basis for the split. Annual and monthly Berkshire CAGRs can differ by one basis point because of rounding.
- Values in accounting inputs are USD millions except share prices, share counts and ratios. A, B, C and D use January, the filing-based date, July and the second January respectively. L2 is group net financing, L3 gross group financing, L4 adjusted group liabilities and L5 uses book equity. L1H, L1I and L1N test an alternative financing perimeter or deferred taxes.
- Six start dates underlie each group of 12 or 17 portfolios. They end in the same month. Ten-year windows share up to 119 months. Counts are descriptive. Historical comparisons cannot identify a causal effect of publication, size, or investment style.
- Reference tables are rounded for readers. In machine-readable files, CAGR and drawdown are percentage values, gap is in percentage points and financial inputs such as monthly returns and fees are decimals. Drawdowns include initial wealth. A less negative drawdown is shallower.
