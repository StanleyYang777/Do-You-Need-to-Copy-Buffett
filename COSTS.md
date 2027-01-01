# From monthly trades to Table F1

Table F1 compares six accounts over the same 238 months, March 2006 through December 2025. Figure 1 uses the same rules over each of its 226 rolling windows. Financing and trading are separate. No investor in F1 borrows for free, even in the column with zero modeled trading costs. The 1970–1989 exercise in Table 1 is a separate experiment with no trading charges.

## What the inputs measure

The [Tidy Finance Factor Library](https://huggingface.co/datasets/tidy-finance/factor-library) supplies monthly turnover and spread-cost estimates for related long–short portfolios. The [grid](https://huggingface.co/datasets/tidy-finance/factor-library-grid) identifies the sorts. [proxies.csv](inputs/proxies.csv) maps proxy codes to 22 grid IDs, sorting variables, lags, frequencies and files. [tidy_sources.csv](inputs/tidy_sources.csv) gives the archive URLs and file hashes. SIZE2 is retained for provenance and is unused in the baseline. Use turnover and cost_hierarchy_spread from the costs files. The archived monthly extract calls the second field hierarchy. These proxies do not supply the paper’s investment returns.

The hierarchy measure uses quotes when available and a composite spread otherwise. Trades inside the quoted spread can cost less than this measure implies.

Assume the two legs trade equal amounts and face equal costs. Reported turnover is half the sum of absolute trades on the two legs. Under that assumption it gives purchases plus sales per dollar of one leg, u. Allocate half of the reported spread cost to that leg. The one-way half-spread is that allocation divided by u. For a mixture, first average turnover and allocated spread costs with the specified weights, then divide the second average by the first. Averaging the half-spreads themselves generally changes the answer.

## Choice of proxy

- PE, BETA, DP, BM, SIZE, CF, MOM, AG and GPA use the corresponding names in the grid key. For example, BETA uses an annual five-group beta sort. DP uses payout yield as a proxy for dividend yield.
- SMB_L uses SIZE. HML_L, RMW_L and CMA_L use HML, RMW and CMA. QUAL uses RMW. BMXOP splits the allocation between BM5 and OP5. FF3 averages MKT, SIZE and HML. CAR4 adds MOM at equal weight. FF5 uses MKT, SIZE, HML, RMW and CMA at equal weight.
- MOM66 replaces one of six cohorts each month, so purchases plus sales are 2/6 of exposure. Keep the unit spread from the monthly six-month momentum decile sort.
- TV1 and IV1 use TV10 and IV10. The corresponding _20 portfolios use TV5 and IV5. For 60-day portfolios, give half the weight to that monthly proxy and half to ALT10 or ALT5. VR1 and VR60 average their respective total and residual volatility proxies.
- I treat the French broad market (MKT) as a stock portfolio in Table D1 even at 1×. MKT assumes 2.1% annual turnover on one side, or 0.021 × 2 / 12 = 0.0035 per month for purchases plus sales. The half-spread is the monthly median across PE, BM, CF, AG, BETA and DP. Scaled indices and funds use this allowance. It may duplicate costs already embedded in fund prices. Unlevered funds and indices receive no additional charge. The 0.35% measures traded dollars per dollar held. The charge equals that fraction times the estimated cost per dollar traded. Long-only stock sorts pay the modeled cost even at 1× in the publication experiment.

## Commission schedule

For 1989–2006 use Kenneth R. French, [The Cost of Active Investing](https://doi.org/10.1111/j.1540-6261.2008.01368.x), [Table V](https://mba.tuck.dartmouth.edu/bespeneckbo/default/AFA611-Eckbo%20web%20site/AFA611-S2C-French-CostofActiveInvest-JF08.pdf#page=17). Multiply revenue per dollar of trading volume by the share of trading revenue attributable to exchange and OTC commissions. [Appendix, Section E, p. 1572](https://mba.tuck.dartmouth.edu/bespeneckbo/default/AFA611-Eckbo%20web%20site/AFA611-S2C-French-CostofActiveInvest-JF08.pdf#page=36) describes why a transfer typically enters NYSE or Amex volume once even though there are two sides. I allocate half the aggregate commission estimate to the buyer and half to the seller. The equal split is my assumption. French adjusts legacy Nasdaq volume when computing turnover for Figure 1. Table V does not state whether it uses the same adjustment. Counting a trade twice in the denominator could understate the charge per dollar traded. In 2006, 0.5 × 11 × (12.2 + 13.7) / 32.1 gives 4.44 bp per dollar traded.

From 2007 onward the one-way commission is an assumption. It is 5 bp in 2007–2009, 3 bp in 2010–2019 and 1 bp in 2020–2025. These round amounts are scenarios, without a claim to reproduce retail fills. Divide bp by 10,000 for the decimal rate. The historical proxies are used to estimate expenses after the fact. They do not set portfolio weights.

An alternative charges the full Table V estimate to each side through 2006 while keeping spreads and later commissions unchanged. The 29 eligible-date portfolios still yield 15 return and five joint matches. The change affects 17 portfolios. For MOM66 from April 1993, annualized growth falls to 13.2977%, only 0.0272 percentage points above Berkshire’s 13.2705%. This test uses Table 2 dates. Doubling all estimated trading costs instead gives seven return and three joint matches. The comparison uses filing-based L1 and bills plus 100 bp throughout.

## What the investor pays

For each month, h is the sum of the estimated half-spread and one-way commission. L is the exposure target and w the equity share. D is the sum of absolute adjustments in traded components after price drift. Its first value is zero at each fresh entry. Use the previous month’s return after interest and before transaction costs in computing drift.

```
financing = max(L - 1, 0) * (bill_return + 0.01 / 12)
g = L * portfolio_return + max(1 - L, 0) * bill_return - financing
D = sum(abs(target - previous_target * (1 + previous_component_return) / (1 + previous_g)))
trading = h * (L * w * u + D)
net_return = g - multiplier * trading
annual_bp = 120000 * mean(monthly_decimal_charge)
CAGR_pct = 100 * (product(1 + net_return) ** (12 / months) - 1)
```

F1 uses multipliers 0, 1 and 2. Size, dates, borrowing rates and drift trades stay fixed within each row. Annualized charges are arithmetic means. CAGR compounds each monthly path, so the change in CAGR need not equal the annualized fee.

For IV1, gross monthly turnover averaged 133.39%. At L1, the annual charge comprises 124.29 bp of underlying spread cost, 49.67 bp of commissions and 1.12 bp for exposure adjustments, totaling 175.08 bp. The separate interest charge is 25.84 bp. For SPY, turnover contributes 0.31 bp and rebalancing adds 0.73 bp. The common L1 path gives the same 25.84 bp interest charge. Figures may differ by 0.01 bp when rounded. Initial purchases, taxes, market impact, margin calls and refinancing fees are excluded.

## Other cost assumptions

The TV1_20 and IV1_20 return portfolios each average the two lowest deciles. TV5 and IV5 approximate their trading with a single quintile. To test this choice I substitute the corresponding TV10 or IV10 bottom-decile estimates of turnover and spread. I leave holdings, drift, financing and commissions fixed. These estimates do not measure the exact turnover of the mixture. See the [four sensitivity calculations](SENSITIVITY.md) for returns and drawdowns.

## Reproduce the checks

Run `python check_costs.py` to test the archived schedules, common fees and benchmark assumptions. After rebuilding the monthly accounts, run `python check_costs.py --f1` to reconstruct all six rows and print the breakdown from the monthly inputs. The calculation uses a separate implementation of drift and compounding.

The optional `--sources` check needs two additional CSV files in inputs. The private package includes both. The public repository supplies the grid IDs, links and prepared cost inputs. To use the optional check with your own copies, assemble proxy_months.csv with code, id, month (YYYY-MM), turnover and hierarchy for the 22 IDs from July 1989 through December 2025. Enter French’s 1989–2006 values in french_2008.csv with year, exchange_USDbn, OTC_USDbn, total_USDbn and revenue_per_volume_bp. This test traces all 13,140 rule-month observations to those extracts. It cannot verify source transcription or the investor’s actual execution prices.
