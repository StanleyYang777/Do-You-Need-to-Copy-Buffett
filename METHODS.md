# How to read the tests

## A portfolio’s first month

Event is the month after the assigned paper or January after a publication recorded only by year. Start is the later of event and July 1989 when the trading schedule begins. Revisions to databases and earlier working papers can make these dates imperfect. Trial portfolios are long-only versions of research ideas, with retrospectively specified combinations.

The 1970–1989 comparison deliberately gives all rules advance availability. It applies prior year-end financing in January and omits trading charges. The publication comparison starts the two portfolios and the market on the same date. Its before/after premium calculation uses gross, unlevered portfolio CAGR minus the broad U.S. market CAGR. The matched five- and ten-year tests require enough months on both sides.

## Financing and costs

L1 equals one plus the sum of insurance float and identifiable parent debt less parent and insurer cash, divided by market equity. The baseline waits until the first full month after a usable filing. Missing disclosures keep the previous value. The ratio falls below one when cash exceeds the two sources of financing. Unused cash earns the bill return. Each monthly target is capped at three times equity.

Monthly return equals the exposure times the portfolio return, plus interest on unused cash, less interest on borrowed amounts and estimated trading charges. A spread in annual basis points is divided by 120,000. Free waives all borrowing interest. Bills charges the bill rate. Base and High add 100 and 300 bp. Fixed 1.10× and 1.20× reset monthly.

See [cost sources, assumptions and a worked example](COSTS.md). The trading schedule is a model. Charges combine a one-way half-spread and commission applied to underlying turnover and changes in exposure after drift. The initial exposure has no reset charge. Unlevered fund and index series use the published return, while long-only stock sorts also pay implementation costs without borrowing. The scaled index assumption is 0.35% turnover per month plus exposure adjustments. Taxes, market impact, funding interruptions and investor-specific loan terms are outside the test.

## Trust proxy

The [2013 Berkshire letter, PDF p. 19](https://www.berkshirehathaway.com/letters/2013ltr.pdf#page=19) recommended a low-cost S&P 500 fund and short-term government bonds for the trust. It [became public on March 1, 2014](https://www.berkshirehathaway.com/news/feb2714.pdf). The test begins in April. March requires the previous close, before publication. May delays entry another month. SPY, one-month bills and January rebalancing are research choices. The actual trust comparison has no borrowing. L1 and fixed leverage in data/trust.csv are separate experiments.

## Data and audit boundaries

- [Annual return table](https://www.berkshirehathaway.com/2025ar/2025ar.pdf#page=23), [annual reports](https://www.berkshirehathaway.com/reports.html) and [SEC filings](https://www.sec.gov/edgar/browse/?CIK=1067983) support the accounting and annual inputs. Class A prices before 1980 are estimates from rounded annual returns. The calculation adjusts the Class B share basis for the split. Annual and monthly Berkshire CAGRs can differ by one basis point because of rounding.
- Values in accounting inputs are USD millions except share prices, share counts and ratios. A, B, C and D use January, the filing-based date, July and the second January respectively. L2 is group net financing, L3 gross group financing, L4 adjusted group liabilities and L5 uses book equity. L1H, L1I and L1N test an alternative financing perimeter or deferred taxes.
- Six start dates underlie each group of 12 or 17 portfolios. They end in the same month. Ten-year windows share up to 119 months. Counts are descriptive. Historical comparisons cannot identify a causal effect of publication, size, or investment style.
- Reference tables are rounded for readers. In machine-readable files, CAGR and drawdown are percentage values, gap is in percentage points and financial inputs such as monthly returns and fees are decimals. Drawdowns include initial wealth. A less negative drawdown is shallower.

## Exact expressions and fields

All monthly inputs are decimals. The market return in the publication test is the French market excess return plus RF. For M months, compound each series separately using 100 times the quantity `product(1 + r) ** (12/M) - 1`. The premium is the difference between these percentage rates. The post period includes the first month after the assigned publication. Equal windows take the nearest 60 or 120 observations on either side. The [portfolio key](data/portfolio_key.csv) describes holdings, while [prepare_factors.py](prepare_factors.py) specifies the provider columns and combination weights. The original studies motivate the choices. Some links lead to bibliographies or earlier working versions.

### Annual balance sheet

Use the field names in [accounts.csv](inputs/accounts.csv). Amounts are USD millions except market prices and shares. Before 1996 only Class A enters market equity. From 1996, use the split-adjusted Class B price times 1500 divided by the conversion ratio. For pre-1980 Class A prices the reconstruction is approximate.

```
E  = (PA * A_out + PB * B_out) / 1e6
Z  = F_signal + DP_min - pool_cash_hi
L1 = 1 + Z / E
L2 = 1 + (F_signal + D - C0) / E
L3 = 1 + (F_signal + D) / E
L4 = 1 + (assets_L4 - BE0 - nci - S - cash_L4) / E
L5 = 1 + Z / BE0
L1H = 1 + (F_signal + DP_max - pool_cash_lo) / E
L1I = L1 + I / E
L1N = L1 + N / E
```

The annual F_signal series uses the reconstructed underwriting balance for 1967–1986, a prior-year comparative for 1987, and contemporaneous company observations thereafter. D is consolidated borrowing. C0 is group liquidity, S unsettled bill purchases, nci minority interests, and BE0 attributable book equity. L4 uses the adjusted liability perimeter. I and N add investment and net deferred taxes separately. The paper uses L1 as the baseline.

[Disclosures](inputs/disclosures.csv) and [fiscal years used](inputs/fiscal_year_used.csv) translate annual ratios to monthly targets. For A, B, C and D the changes take effect in the next January, the first full month after a suitable report, the next July or the second January. The first archived B observation is a receipt-date proxy. Carry forward the last usable ratio. For B, L1 and L5 omit fiscal 1989, 1990, 1992 and 2001–2003. L2–L4 omit 1990. Apply the 3× ceiling only when assigning the return month.

### Returns, drift and trading charges

For target L, equity share w, underlying portfolio return r, bill return b, spread s in annual basis points, turnover u, one-way charge h, and component targets x, use

```
interest = max(L-1,0) * (b + s/120000)
g = L*r + max(1-L,0)*b - interest
D = sum(abs(x[j] - prior_x[j]*(1+prior_r[j])/(1+prior_g)) for traded components j)
cost = h * (L*w*u + D)
R = g - cost
wealth = prior_wealth * (1 + R)
DD = 100 * min(wealth / running_max_including_initial_wealth - 1)
```

For Free set interest to zero. For Bills set s to zero. For a single asset x equals L. For component weights multiply each by L. Charge turnover but set D to zero at entry. A fresh 90/10 window sets w to 0.90. At each January reset it to 0.90. In other months set w to the value of the equity position divided by the combined post-return value of equities and bills. Its traded target is L times w. Fixed 1.10 and 1.20 use a 100 bp spread unless labeled otherwise. Unlevered index and fund policies have no extra trading fee. Unlevered stock sorts, including MKT, pay estimated charges. Mean monthly charges times 120,000 give annual bp of equity. The reported 0× and 2× cost cases use g and g minus two costs, respectively.

### Window definitions

For a holding length H in months, count `max(0, M-H+1)` episodes. Each uses the same BRK.A dates. Define delta as portfolio CAGR less Berkshire CAGR in pp, and dd_delta as portfolio signed maximum drawdown less Berkshire signed maximum drawdown. Return matches require delta at least zero. Both requires both differences at least zero. The one-point allowance requires delta at least −1. The symmetric range requires absolute delta at most one. In matched_decades.csv sp_delta is the financed S&P return gap to BRK.A, while vs_sp is the rule’s gap to that financed index. The main test never pools the same portfolio and start from different minimum-date controls. Figure 1 fixes the first twelve rules at their latest entry. In Figure 1, panel B counts portfolios from 0 to 12, excluding the index. A start in January 2006 yields five return matches and zero joint matches through December 2015. Appendix D compares common calendars. Appendix E compares the index, SPY and the trust allocation from the same eligible dates.

For spread parity, bisect 0–2,500 bp for 42 steps against final Berkshire wealth. The annual comparison uses year-end drawdowns. See [the notes](TABLES.md) for each table’s dates, units, and treatment of exceptional cases.
