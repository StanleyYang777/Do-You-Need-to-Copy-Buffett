# Rebuilding the monthly results

The reference files under data and tables are already calculated. To audit the underlying monthly returns, follow the steps below. Run commands in the repository root. Python 3.12 was used for the reference build. Do not run Python with assertions disabled.

## 1. Local setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
```

On Windows, activate the virtual environment with `.venv\Scripts\Activate.ps1`. Keep credentials in a local secret manager. Keep raw files in the ignored raw directory. The public Git history should contain neither.

## 2. Research portfolios

```bash
python fetch_research.py
python prepare_factors.py
```

The downloader requests the files listed in [strategies.csv](inputs/strategies.csv) and the monthly workbook linked by [Amit Goyal](https://sites.google.com/view/agoyal145). If a provider requires a browser, obtain the original file directly from that provider and save it with the same filename in raw. Only use data you are permitted to access.

- [French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) supplies value-weighted sorts, the market and bills. The first monthly return block in each archive is used.
- [Global-q](https://global-q.org/testingportfolios.html) supplies mom_monthly_2025.zip, fric_monthly_2025.zip and prof_monthly_2025.zip. For the last file the importer selects portf_gpa_monthly_2025.csv and rank 10. Alternatively, provide raw/GPA.csv with columns month,GPA containing monthly decimal returns for the highest value-weighted gross-profit-to-assets decile from 1968-01 to 2025-12. No other sort is substituted.
- [AQR](https://www.aqr.com/Insights/Datasets/Quality-Minus-Junk-Factors-Monthly) supplies the six size and quality portfolios and the RF worksheet of the factors file. Add back AQR’s own bill return once when forming QUAL. Use French’s RF for cash and borrowing.
- Goyal.xlsx uses the 2025 edition of the Monthly worksheet. The ret column contains the historical S&P portfolio return.

The reference audit rebuilt 28 of 29 portfolios from fresh publisher downloads. The profitability archive returned a browser verification page. The audit reused the matching GPA column from the existing research snapshot for that series. Subsequent data editions may differ. If a workbook changes, inspect it before changing the parser.

A separate check of the previous draft subsequently obtained the Global-q archive, including GPA. The archived GPA portfolio matched all 696 observations of that extract. The public repository omits provider downloads.

## 3. Prices

```bash
python prepare_prices.py
```

Set FMP_API_KEY in your own environment before running. The loader sends the key only as a header to financialmodelingprep.com. A plan with sufficient historical coverage is needed. A cached run with `python prepare_prices.py --cached` reads prior JSON responses from raw. Do not post credentials or the underlying feed.

[Financial Modeling Prep end-of-day prices](https://site.financialmodelingprep.com/developer/docs/stable/historical-price-eod-full) supply BRK-A, BRK-B and ^SP500TR closes and QQQ volumes. [Dividend-adjusted prices](https://site.financialmodelingprep.com/developer/docs/stable/historical-price-eod-dividend-adjusted) supply SPY, QQQ, BIL and VOO. BRK.A prices start in March 1980. The monthly financing comparisons begin in July 1989. SPY and QQQ first have full months in February 1993 and April 1999.

## 4. Optional global comparison and full run

Obtain the original [MSCI](https://www.msci.com/indexes) History Index workbook for ACWI ALL CAP, Gross, USD. Use month-end levels, 2007-12 through 2025-12, and save it locally in raw. The relevant worksheet is History Index. A standard ACWI ETF, MSCI World or price-only index changes the experiment.

```bash
python reproduce.py --msci raw/historyIndex.xls
python checks.py --msci raw/historyIndex.xls
python comparisons.py
python sensitivity.py
python audit.py
python check_costs.py --f1
python rebuild_tables.py
python figures.py
```

Without MSCI, `python reproduce.py` builds the other calculations in results_without_msci. With the workbook it builds results. The complete table comparison expects the full run and stops on the first differing row. Rebuilt tables are written separately. The verification uses CSV cells at published precision. The independent checks recalculate returns and drawdowns from underlying prices, the two early interest-free exceptions and the 90/10 share ledger.

This revision was checked using archived monthly research inputs, the original MSCI export, independent recursions, and all 31 table comparisons. The earlier download audit is described above. This is a portfolio-level reconstruction. It starts from prepared accounting observations, fiscal-year assignments and modeled trading inputs. Those inputs are provided here. See [cost inputs and assumptions](COSTS.md) for the checks available before and after rebuilding the monthly accounts. The release contains no raw market price history, provider workbooks, API keys or private manuscript.

For the controls that do not require the global series, run `python comparisons.py --folder results_without_msci` and `python sensitivity.py --folder results_without_msci` after the reduced rebuild. This regenerates the dated premiums, paired windows, fixed cohorts and annual ratios. The complete display comparison needs all assets, including the original global benchmark.

A table or assertion mismatch can signal a different vendor revision. Compare the input date ranges and definitions before drawing a substantive conclusion. The public CSVs under data are derived results. The release does not carry an archival license for the vendor feeds.


[The sensitivity guide](SENSITIVITY.md) describes the four additional CSVs. The cost and endpoint tests recalculate growth from monthly inputs, preserving the original entry dates. The historical test varies the ceiling and financing ratio. The publication check groups paired changes by study and tests the influence of BMXOP.
