# Table index and notes

The page numbers refer to the January 1, 2027 working paper. Dollar amounts use USD. A dash means no observation. See [methods](METHODS.md) for definitions and [sensitivity tests](SENSITIVITY.md) for borrowing, trading, timing and sample choices.

## [Figure 1. Ten-year outcomes for a fixed set of twelve portfolios](figures/figure_1_decades.png)

Page 7

Notes. Each date starts a 120-month investment. Panel A subtracts BRK.A’s CAGR from the median of the twelve Table 2A portfolios and from the S&P 500 Total Return Index, in percentage points. Panel B counts portfolios, from 0 to 12, at each start. The solid line counts those earning at least BRK.A’s CAGR. The dashed line counts the subset whose maximum drawdown was also no deeper. Panel B excludes the index. For the January 2006 start (vertical line), five of twelve matched growth through December 2015. None met both tests.

Costs. Debt costs bills plus 100 bp at filing-based L1. Turnover and rebalancing incur a half-spread plus commission. I use Frey et al. for stock proxies and assume 0.35% monthly turnover for the index. Through 2006 I allocate half the French (2008, Table V) estimate to each side. I assume 5 bp in 2007–2009, 3 in 2010–2019 and 1 thereafter (Table F1).

[Cost formulas, assumptions and proxy sources](COSTS.md)

## [Figure 2. Financing estimates at each fiscal year-end](figures/figure_2_leverage.png)

Page 15

Notes. Each line connects 61 uncapped fiscal year-end estimates (305 observations). Horizontal lines mark 1× and the 3× trading cap. The vertical line marks the first dated report usable for trading. FY 2025 uses reported float of approximately $176 billion and first qualifies in April 2026, after the return sample ends. Sources include annual reports, archived statements, SEC filings and share prices.

[Annual observations and first eligible dates](data/annual_curves.csv)

## [Table 1 · Panel A. All portfolios available at the start of each period](tables/table_01.csv)

Page 2

Notes. Panel A counts portfolios whose compound annual growth rate (CAGR) equaled or exceeded Berkshire’s annualized per-share market return (BRK). Panel B reports CAGRs in percent. Years run from January to December. Each January I apply the preceding fiscal year’s L1, capped at 3×, and restore the target monthly. Mean L1 averages monthly targets. At 1× the portfolio uses only equity. Free waives all interest. Bills charges the one-month Treasury bill return. +100 and +300 add 100 and 300 annual basis points (bp) on debt. Unused cash earns bills. No trading costs enter this historical comparison.

Sources. Berkshire’s annual performance table, the French, Global-q, and AQR portfolios in Appendix A, and the annual accounts in Appendix B. The return formula is in Appendix F.

## [Table 1 · Panel B. The two exceptions with free loans, January 1970–December 1989](tables/table_02.csv)

Page 2

Notes. Panel A counts portfolios whose compound annual growth rate (CAGR) equaled or exceeded Berkshire’s annualized per-share market return (BRK). Panel B reports CAGRs in percent. Years run from January to December. Each January I apply the preceding fiscal year’s L1, capped at 3×, and restore the target monthly. Mean L1 averages monthly targets. At 1× the portfolio uses only equity. Free waives all interest. Bills charges the one-month Treasury bill return. +100 and +300 add 100 and 300 annual basis points (bp) on debt. Unused cash earns bills. No trading costs enter this historical comparison.

Sources. Berkshire’s annual performance table, the French, Global-q, and AQR portfolios in Appendix A, and the annual accounts in Appendix B. The return formula is in Appendix F.

## [Table 2A. Portfolios eligible before 2006, from entry through December 2025](tables/table_03.csv)

Page 3

Notes. Each row starts in the indicated month and ends in December 2025. M counts monthly returns. BRK.A is Berkshire’s Class A stock. The six return columns report annualized compound growth in percent. The final two columns show the worst peak-to-trough loss at monthly closes (MDD, %, including initial wealth) for L1 +100 and BRK.A. A less negative MDD is better.

1× uses no debt. Fixed targets reset monthly at bills plus 100 bp. L1 uses the latest eligible accounts, with +100 or +300 bp on debt. Idle cash earns bills. Each of the 29 portfolios incurs estimated trading costs, including at 1×. I price turnover and rebalancing using spread proxies from Frey et al. and the commission schedule in Table F1. BRK.A is held as observed. Appendix A defines the rules and dates. Appendices B and F give the equations. Tests use unrounded data.

## [Table 2B. Portfolios eligible from 2006 onward, through December 2025](tables/table_04.csv)

Page 4

Notes. Each row starts in the indicated month and ends in December 2025. M counts monthly returns. BRK.A is Berkshire’s Class A stock. The six return columns report annualized compound growth in percent. The final two columns show the worst peak-to-trough loss at monthly closes (MDD, %, including initial wealth) for L1 +100 and BRK.A. A less negative MDD is better.

1× uses no debt. Fixed targets reset monthly at bills plus 100 bp. L1 uses the latest eligible accounts, with +100 or +300 bp on debt. Idle cash earns bills. Each of the 29 portfolios incurs estimated trading costs, including at 1×. I price turnover and rebalancing using spread proxies from Frey et al. and the commission schedule in Table F1. BRK.A is held as observed. Appendix A defines the rules and dates. Appendices B and F give the equations. Tests use unrounded data.

## [Table 3 · Panel A. Every ten-year start available to each individual portfolio](tables/table_05.csv)

Page 5

Notes. Panel A counts portfolio–start pairs. A rule is short if it has fewer than 120 eligible monthly returns by December 2025. N is the number of complete windows, with minimum and maximum among qualifying rules. Table C1 gives every row. Panel B begins when all twelve Table 2A portfolios can trade. Each of the 226 starts has exactly twelve outcomes. Return and Both are the median counts matching BRK.A’s CAGR and, for Both, also matching or improving its maximum drawdown. Zero joint counts starts with zero joint matches.

For each start I take the cross-sectional median of portfolio CAGR minus BRK.A CAGR. Gap is the time-series median of those medians in percentage points (pp). All rules use L1, bills plus 100 bp, and trading costs. The split reproduces the Table 2 boundary by entry month. Adjacent observations share 119 returns. Counts describe this sample and do not provide independent trials.

## [Table 3 · Panel B. Twelve portfolios held fixed from April 1997](tables/table_06.csv)

Page 5

Notes. Panel A counts portfolio–start pairs. A rule is short if it has fewer than 120 eligible monthly returns by December 2025. N is the number of complete windows, with minimum and maximum among qualifying rules. Table C1 gives every row. Panel B begins when all twelve Table 2A portfolios can trade. Each of the 226 starts has exactly twelve outcomes. Return and Both are the median counts matching BRK.A’s CAGR and, for Both, also matching or improving its maximum drawdown. Zero joint counts starts with zero joint matches.

For each start I take the cross-sectional median of portfolio CAGR minus BRK.A CAGR. Gap is the time-series median of those medians in percentage points (pp). All rules use L1, bills plus 100 bp, and trading costs. The split reproduces the Table 2 boundary by entry month. Adjacent observations share 119 returns. Counts describe this sample and do not provide independent trials.

## [Table 4 · Panel A. Matched entry dates through December 2025](tables/table_07.csv)

Page 6

Notes. BRK is the CAGR of BRK.A. Each Table 2 rule faces Berkshire once. Each S&P 500 index policy faces it once per distinct start, at 1× or at L1. The final column counts stock rules strictly beating the index at the same L1 and over identical dates. L1 borrowing costs bills plus 100 bp, with trading charges based on each asset’s turnover. Table E1 gives all twelve dates and returns.

## [Table 4 · Panel B. Buying SPY for three consecutive decades](tables/table_08.csv)

Page 6

Notes. Panels B and C report CAGRs (%) for SPY, an S&P 500 fund, from January to December. The last row spans both final decades. Panel B shows 1× and monthly targets of 1.10×, 1.20×, realized mean L1, and variable L1. Mean L1 is a multiple. Its fixed counterpart uses future information. Loans cost bills plus 100 bp annually.

Panel C varies the spread on L1 borrowing from 0 to 500 bp. Parity is the annual spread at equal terminal wealth. Below bills means even zero spread fell short. DD is maximum drawdown at monthly closes (%) at +100 bp or for BRK.A. Adjusted SPY prices include distributions. Appendix F specifies costs and the parity calculation.

## [Table 4 · Panel C. The price of financing SPY and the drawdown incurred](tables/table_09.csv)

Page 6

Notes. Panels B and C report CAGRs (%) for SPY, an S&P 500 fund, from January to December. The last row spans both final decades. Panel B shows 1× and monthly targets of 1.10×, 1.20×, realized mean L1, and variable L1. Mean L1 is a multiple. Its fixed counterpart uses future information. Loans cost bills plus 100 bp annually.

Panel C varies the spread on L1 borrowing from 0 to 500 bp. Parity is the annual spread at equal terminal wealth. Below bills means even zero spread fell short. DD is maximum drawdown at monthly closes (%) at +100 bp or for BRK.A. Adjusted SPY prices include distributions. Appendix F specifies costs and the parity calculation.

## [Table 5. All 276 ten-year investments in SPY, February 1993–December 2025](tables/table_10.csv)

Page 7

Notes. SPY permits 276 starts from February 1993 through January 2016. Each rate divides the count to its left by 276. ΔCAGR and ΔMDD are median SPY less BRK.A differences in pp. Positive ΔMDD means a shallower loss. Fixed targets pay bills plus 100 bp. Scaled funds incur modeled trading costs (Table F1).

## [Table 6 · Panel A. Investing $10,000 from April 2014 through December 2025](tables/table_11.csv)

Page 8

Notes. The 141 monthly observations include reinvested distributions. Gap equals CAGR less BRK.A CAGR. MDD is maximum drawdown at month-end. Wealth is in U.S. dollars before investor taxes. Index means the S&P 500 Total Return Index. The first four rows use no borrowing. The last two apply L1 to the entire policy, charging bills plus 100 bp and trading costs. Those rows are separate experiments beyond Buffett’s instructions.

## [Table 6 · Panel B. Adjacent starting months, all ending in December 2025](tables/table_12.csv)

Page 8

Notes. Returns are unlevered CAGRs (%). Here 90/10 uses SPY and bills. The March return requires a purchase at the February close, before the letter appeared. April is the main comparison. Differences use unrounded returns.

## [Table 7 · Panel A. The same 216 months, January 2008–December 2025](tables/table_13.csv)

Page 9

Notes. CAGRs and maximum month-end drawdowns (DD) are percentages. BRK.A earned 9.74% with a −44.49% DD. Fixed 1.20× and L1 DD use bills plus 100 bp. L1 +300 adds 300 bp instead. The global series is MSCI ACWI All Cap, gross, USD. SPY and QQQ track the S&P 500 and Nasdaq-100. The 90/10 mix resets each January. Levered returns include modeled trading costs. All series begin at the first common month.

## [Table 7 · Panel B. QQQ with no borrowing](tables/table_14.csv)

Page 9

Notes. The first three numeric columns are CAGRs (%). The last three are maximum drawdown at monthly closes (%). The first row uses the full adjusted QQQ price history available for complete monthly returns. All three maximum losses for 2016–2025 are fully captured in the 2022 row.

## [Table 8. The cost of financing an investment in SPY](tables/table_15.csv)

Page 10

Notes. January 2006–December 2025. Mean L averages 240 monthly targets. Interest and Trading are annualized basis points of equity, or 120,000 times the mean monthly decimal charge. Only debt incurs interest. Trading includes estimated turnover and rebalancing (Table F1). Wealth starts at $10,000. BRK.A ended at $85,173 with an 11.31% CAGR and a −44.49% maximum month-end drawdown (MDD).

## [Table A1. Unlevered return premiums before and after each reference study](tables/table_16.csv)

Page 11

Notes. Δ pre and Δ post are percentage points per year. Each equals the portfolio’s gross, unlevered CAGR minus the French U.S. market CAGR for exactly the months shown. I add the bill return to the published market excess return. I compound both series separately. The issue month belongs to Before. A year without a month ends in December. The July–August 1960 issue for PE implies September 1960 eligibility. The common series begins in January 1968, so PE has a post-period premium only and is excluded from paired averages.

Entry is the later of the first month after the issue and July 1989. It applies to Tables 2A and 2B. Each financed return then uses only the latest usable L1 observation. Tables A3–A4 link each code to its source and signal. Date ranges are monthly. All differences are calculated before rounding.

## [Table A2. Matched horizons and the composition of the sample](tables/table_17.csv)

Page 12

Notes. Pre and Post average the portfolio-minus-market premiums in Table A1 with equal weight per rule, in pp. Change equals Post less Pre. Lower Δ counts declines in the premium. Lower R counts declines in the portfolio’s own gross CAGR. Full uses each side’s entire available history. Five and ten years use exactly 60 and 120 months immediately before and from the event, respectively. The event is the first month after Issue. Both sides must be complete. N counts rules, including related versions of the same idea.

## [Table A3. The first twelve portfolios in Table 2A](tables/table_18.csv)

Page 13

Notes. History is the first month of the underlying series in the research inventory, before the common January 1968 floor. Issue and Entry are in Table A1. Source portfolios are from French except MOM66 from Global-q. The reference studies motivate the choices. Composite weights and the long-only interpretations are mine.

## [Table A4. The seventeen portfolios in Table 2B](tables/table_19.csv)

Page 14

Notes. History is the start of the source return series. The date rules in Table A1 determine when the portfolio enters the financed test. The volatility and profitability portfolios come from Global-q, French, and AQR as identified in the descriptions. Mixtures reset to equal weights monthly. For QUAL I average two high-quality excess returns and add AQR’s bill return once. I use French’s bill return for all cash and borrowing, including QUAL.

## [Table B1. Moving the effective month of L1 for SPY](tables/table_20.csv)

Page 16

Notes. January 2006–December 2025. Each SPY account targets the indicated monthly exposure capped at 3×. Mean L averages targets. Interest is annualized bp of equity on debt at bills plus 100 bp. CAGRs include financing and trading costs. MDD is maximum month-end drawdown. BRK.A earned 11.31% with a −44.49% MDD. Appendix F gives the equations.

## [Table B2. Adjacent twenty-year periods with all 29 rules known in advance](tables/table_21.csv)

Page 17

Notes. Calendar years begin in January. BRK and both leader CAGRs are annualized percentages. Top identifies the highest-return code under each rate. Match counts portfolios earning at least BRK. As in Table 1, all portfolios receive the prior fiscal year’s L1 in January, capped at 3×, and pay zero trading costs. +100 means bills plus 100 bp. Free sets all borrowing interest to zero. Adjacent periods share nineteen years.

## [Table B3. Financing definitions on a historical index and a traded fund](tables/table_22.csv)

Page 17

Notes. Early is the S&P portfolio including dividends from Goyal, January 1970–December 1989, using A with no trading costs. Late is SPY, January 2006–December 2025, using B with costs. Rates are percentages, mean L is a multiple, and both periods charge bills plus 100 bp. Early and late BRK CAGRs are 30.39% and 11.31% on annual and monthly data, respectively. The historical series lacks a comparable early tax schedule.

## [Table C1. All ten-year windows for the 29 long-only portfolios](tables/table_23.csv)

Page 18

Notes. Entry is the first eligible month in Table 2. Ret. counts windows matching or beating BRK.A’s CAGR. Both also requires maximum drawdown at monthly closes at least as high as BRK.A’s in signed terms. Rates divide counts by N. ±1 counts absolute CAGR gaps no greater than one percentage point. > S&P counts strict wins against the S&P 500 Total Return Index over exactly the same windows. Gap is the median portfolio-minus-BRK.A CAGR in pp.

Stocks and the index use the same dated L1 path and bills plus 100 bp, with asset-specific trading charges. Each first month excludes the previous account’s reset trade. Sources are Tables A3–A4 and Appendix F. An em dash denotes an unavailable statistic. The 4,164 pairs share 319 distinct start dates. Consecutive starts overlap by 119 months.

## [Table C2. Five-year windows from each rule’s first eligible month](tables/table_24.csv)

Page 19

Notes. Read down each half. Entry through January 2021 gives N = M − 59 complete 60-month investments ending by December 2025. Ret. counts CAGRs at least as high as BRK.A’s. Both also requires a shallower or equal drawdown. Gap is the median signed CAGR difference in pp. Every rule uses the dated L1 target, pays bills plus 100 bp on debt and incurs trading costs. These windows overlap by 59 months. Definitions are in Appendix A.

## [Table C3. The 22 complete decades after the trustee letter](tables/table_25.csv)

Page 19

Notes. Each 120-month investment starts between April 2014 and January 2016. Return and Both use the criteria in Table C1. ≥ −1 includes any outperformance and a shortfall up to 1 pp a year. ±1 excludes outperformance above 1 pp. Gap is the median signed difference to BRK.A. The 90/10 portfolios begin with 90% SPY or the S&P 500 Total Return Index and 10% bills, resetting each January. Only the top three rows are unlevered. L1 scales the entire mix with bills plus 100 bp on borrowing and estimated trading costs. See Table 6.

## [Table D1. One common period and 119 common ten-year starts](tables/table_26.csv)

Page 20

Notes. CAGR and maximum drawdown at month-ends (DD) are percentages for March 2006–December 2025. BRK.A earned 11.52% with a −44.49% DD. Ret. counts 120-month windows equaling or exceeding BRK.A’s CAGR. Both requires an equal or shallower drawdown as well. Every count has a denominator of 119, with consecutive starts from March 2006 through January 2016. At 1× there is no borrowing. L1 and 1.20× use bills plus 100 bp and trading costs. Equity sorts pay trading costs even at 1×. See Appendix F.

SPY 90/10 resets to 90% SPY and 10% bills each January. I treat French’s U.S. market (MKT) as a stock portfolio with assumed monthly turnover of 0.35% even at 1×. SPY, QQQ and S&P TR incur no extra charge at 1×. See Tables A3–A4 for the stock rules.

## [Table D2. Every complete SPY holding period from February 1993](tables/table_27.csv)

Page 21

Notes. Last entry is the final starting month for a complete investment ending by December 2025. N = 395 − 12 × Years + 1. Return counts SPY CAGRs at least as high as BRK.A. ≥ −1 permits a one-point shortfall. Both requires a return match and an equal or shallower maximum drawdown. Differences are medians of window-level SPY less BRK.A in pp. SPY uses L1 with bills plus 100 bp and estimated trading costs.

## [Table D3. Expanding the set of portfolios while holding dates fixed within rows](tables/table_28.csv)

Page 21

Notes. Each row uses the first indicated number of strategies in Tables 2A–2B, starting when every member is eligible. First entry through January 2016 supplies N ten-year windows. The next three columns are median numbers of portfolios per start matching BRK.A’s CAGR, matching return and drawdown, or strictly beating the index CAGR. Index R and Index B count windows where the S&P 500 Total Return Index itself matched BRK.A on return or both criteria. All use L1, bills plus 100 bp, and estimated trading charges.

## [Table E1. Same-date alternatives through December 2025](tables/table_29.csv)

Page 22

Notes. K is the number of Table 2 rules with this first eligible month. M counts monthly returns. Mean L is average exposure under the filing-based L1. Other numeric entries are CAGRs (%). Index is the S&P 500 Total Return Index. SPY uses adjusted fund prices. The 90/10 mix holds SPY and bills, resetting in January. At L1, the whole position is scaled, with bills plus 100 bp on borrowing and trading costs. At 1× these benchmarks bear no additional trading charge. A dash denotes absent fund history. See Appendix F.

## [Table F1. Trading-cost sensitivity on a common sample](tables/table_30.csv)

Page 24

Notes. March 2006–December 2025, 238 months. BRK.A earned 11.52% annually. Interest and Trading are annualized bp of equity (monthly mean × 120,000). Net CAGRs (%) vary estimated trading costs (TC) at fixed borrowing costs of bills plus 100 bp. SPY’s embedded expenses remain. Starting each of the 29 portfolios on its Table 2 date, I find that the 0×, 1× and 2× tests at L1 and bills plus 100 bp give 16, 15 and 7 return matches and 8, 5 and 3 joint matches.

Turnover and spreads. I assign half of the long–short spread cost from Frey et al. to the long side, assuming equal trading on both legs. Reported turnover already halves gross trades across both legs. I use it as purchases plus sales per dollar on one leg. Dividing allocated cost by that turnover gives the one-way half-spread.

Commissions. Through 2006 I multiply revenue per traded dollar by the commission share of revenue (French 2008, Table V). NYSE volume generally counts a transfer once (Appendix, Section E). French adjusts Nasdaq volume to compute turnover in his Figure 1. Table V does not specify whether he used the same adjustment. Double counting could understate unit costs. I assume buyer and seller split commissions equally. For 2006, ½ × 11 × (12.2 + 13.7)/32.1 = 4.44 bp per side. I assume 5 bp in 2007–2009, 3 in 2010–2019 and 1 in 2020–2025. Cost inputs and assumptions.

## [Table G1. The observations behind the comparisons](tables/table_31.csv)

Page 25

Notes. All return months use the previous close as the starting value. For price levels P, the monthly return is the current P divided by the preceding P, less one. TR means total return. The research and financial statement panels have different lengths. The common end date for investment performance is December 2025.

