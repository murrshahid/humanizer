*==============================================================
* gold_pilot.do
* Does gold protect Pakistani savers?
* A rupee extension of "Economic Drivers of Gold"
* Muhammad Murtaza Shahid, December 2026
*
* Data files (same folder):
*   us_markets_monthly.csv : month-end gold price (US$), dollar index,
*                            S&P 500, 10-yr real yield, 10-yr Treasury yield
*   pkr_monthly.csv        : month-end rupees per U.S. dollar
*
* Outputs:
*   gold_pilot_log.txt     : everything Stata prints
*   summary_stats.doc      : summary statistics table (outreg2)
*   results_table.doc      : main regression table (outreg2)
*   fig1_scatter.png, fig2_crisis.png, fig3_bars.png, fig4_worst.png
*==============================================================

clear all
set more off

* Change this to your folder
cd "C:\Users\YourName\Documents\gold-pilot"

capture log close
log using gold_pilot_log.txt, text replace

* outreg2 makes Word tables. Install once (needs internet).
ssc install outreg2, replace


*==============================================================
* STEP 1: Import and clean the rupee data, save as .dta
*==============================================================
import delimited "pkr_monthly.csv", clear

* date comes in as text "2022-01-31": make a monthly date 2022m1
gen month = mofd(date(date, "YMD"))
format month %tm
drop date

rename usdpkr pkr_per_usd
label variable pkr_per_usd "Rupees per U.S. dollar"

* drop months with no exchange rate
drop if pkr_per_usd == .

* check for duplicate months before merging
duplicates report month

sort month
save "pkr_monthly.dta", replace


*==============================================================
* STEP 2: Import and clean the U.S. market data
*==============================================================
import delimited "us_markets_monthly.csv", clear

gen month = mofd(date(date, "YMD"))
format month %tm
drop date

label variable gold_usd "Gold price (US$ per ounce)"
label variable dxy      "U.S. dollar index"
label variable spx      "S&P 500 index"
label variable real10y  "10-yr real (TIPS) yield, %"
label variable nom10y   "10-yr Treasury yield, %"

duplicates report month
sort month


*==============================================================
* STEP 3: Merge the two datasets by month
*==============================================================
merge 1:1 month using "pkr_monthly.dta"

* _merge = 3: month in both files; 1: only U.S. data (before rupee data start)
tab _merge
drop if _merge == 2
drop _merge

* tell Stata the data are monthly time series
tsset month

summarize


*==============================================================
* STEP 4: Make monthly returns
*   log return = ln(price this month) - ln(price last month)
*   L. means "last month's value"
*==============================================================
gen gold = ln(gold_usd) - ln(L.gold_usd)
label variable gold "Gold return (US$)"

gen dxy_ret = ln(dxy) - ln(L.dxy)
label variable dxy_ret "Dollar index return"

gen spx_ret = ln(spx) - ln(L.spx)
label variable spx_ret "S&P 500 return"

* change in yields (percentage points)
gen d_real10y = real10y - L.real10y
label variable d_real10y "Change in 10-yr real yield"

gen d_nom10y = nom10y - L.nom10y
label variable d_nom10y "Change in 10-yr Treasury yield"

* rupee depreciation: positive = rupee got weaker
gen fx = ln(pkr_per_usd) - ln(L.pkr_per_usd)
label variable fx "Rupee depreciation"

* gold priced in rupees = gold in US$ x rupees per US$, so in logs:
gen gold_pkr = gold + fx
label variable gold_pkr "Gold return (PKR)"

* drop the first month (no return yet)
drop if gold == .

* summary statistics table to Word
summarize gold dxy_ret spx_ret fx gold_pkr d_real10y d_nom10y
outreg2 using summary_stats.doc, replace sum(log) ///
    keep(gold dxy_ret spx_ret fx gold_pkr d_real10y d_nom10y) ///
    title("Summary statistics, monthly log returns") label


*==============================================================
* STEP 5: Rebuild the paper's main result (in U.S. dollars)
*   Paper: slope -0.71, R-squared 14% (1990-2025)
*==============================================================

* correlations (paper: about -0.35)
pwcorr gold dxy_ret spx_ret d_nom10y d_real10y, sig

* simple regression: gold on the dollar index
regress gold dxy_ret

* same slope with Newey-West standard errors (paper uses these), 3 lags
newey gold dxy_ret, lag(3)
outreg2 using results_table.doc, replace word dec(2) label ///
    ctitle("Gold (US$)") ///
    title("Table 1. Gold, the U.S. dollar and the rupee (Newey-West, 3 lags)")

* other drivers, for comparison
regress gold spx_ret
regress gold d_nom10y
regress gold d_real10y

* Graph 1: scatter with fitted line
twoway (scatter gold dxy_ret, msize(small)) (lfit gold dxy_ret), ///
    title("Gold vs the U.S. dollar index, monthly") ///
    ytitle("Gold return (US$)") xtitle("Dollar index return") ///
    legend(order(1 "Months" 2 "Fitted line"))
graph export "fig1_scatter.png", replace


*==============================================================
* STEP 6: Asymmetry - does gold fall more when the dollar rises
*         than it gains when the dollar falls?
*==============================================================
gen dxy_up = 0
replace dxy_up = dxy_ret if dxy_ret > 0
label variable dxy_up "Dollar return, up months"

gen dxy_down = 0
replace dxy_down = dxy_ret if dxy_ret < 0
label variable dxy_down "Dollar return, down months"

newey gold dxy_up dxy_down, lag(3)
outreg2 using results_table.doc, append word dec(2) label ctitle("Gold (US$), up/down")

* are the two slopes equal?
test dxy_up = dxy_down


*==============================================================
* STEP 7: The same question in rupees (rupee data start 2004)
*==============================================================
preserve
keep if fx != .

newey gold_pkr dxy_ret, lag(3)
outreg2 using results_table.doc, append word dec(2) label ctitle("Gold (PKR)")

* does the rupee move with the global dollar?
newey fx dxy_ret, lag(3)
outreg2 using results_table.doc, append word dec(2) label ctitle("Rupee depreciation")

pwcorr gold fx, sig


*==============================================================
* STEP 8: The 2022-23 crisis
*==============================================================
gen crisis = 0
replace crisis = 1 if month >= tm(2022m1) & month <= tm(2023m9)
label variable crisis "Crisis, Jan 2022-Sep 2023"

gen dxy_crisis = dxy_ret * crisis
label variable dxy_crisis "Dollar return x crisis"

newey gold_pkr dxy_ret crisis dxy_crisis, lag(3)
outreg2 using results_table.doc, append word dec(2) label ctitle("Gold (PKR), crisis")


*==============================================================
* STEP 9: Total % change in each devaluation
*   egen total() adds up the monthly log returns in each group;
*   100*(exp(total)-1) turns a total log return into a % change
*==============================================================
gen deval1819 = 0
replace deval1819 = 1 if month >= tm(2017m12) & month <= tm(2019m6)

egen tot_gold_c  = total(gold)     if crisis == 1
egen tot_fx_c    = total(fx)       if crisis == 1
egen tot_pkr_c   = total(gold_pkr) if crisis == 1
egen tot_dxy_c   = total(dxy_ret)  if crisis == 1

egen tot_gold_d  = total(gold)     if deval1819 == 1
egen tot_fx_d    = total(fx)       if deval1819 == 1
egen tot_pkr_d   = total(gold_pkr) if deval1819 == 1
egen tot_dxy_d   = total(dxy_ret)  if deval1819 == 1

foreach v of varlist tot_* {
    replace `v' = 100*(exp(`v')-1)
}

* 2022-23: expect about +2 (gold US$), +62 (rupee), +65 (gold PKR), +11 (dollar)
summarize tot_gold_c tot_fx_c tot_pkr_c tot_dxy_c
* 2018-19: expect about +11, +57, +74, +3
summarize tot_gold_d tot_fx_d tot_pkr_d tot_dxy_d

* Graph 2: bar chart of the two devaluations
gen period = ""
replace period = "2018-19" if deval1819 == 1
replace period = "2022-23" if crisis == 1

gen pct_gold = .
replace pct_gold = tot_gold_d if deval1819 == 1
replace pct_gold = tot_gold_c if crisis == 1
gen pct_fx = .
replace pct_fx = tot_fx_d if deval1819 == 1
replace pct_fx = tot_fx_c if crisis == 1
gen pct_pkr = .
replace pct_pkr = tot_pkr_d if deval1819 == 1
replace pct_pkr = tot_pkr_c if crisis == 1

graph bar (mean) pct_gold pct_fx pct_pkr if period != "", over(period) ///
    title("Total % change during the two devaluations") ///
    ytitle("% change") ///
    legend(order(1 "Gold in US$" 2 "Rupee depreciation" 3 "Gold in rupees")) ///
    blabel(bar, format(%4.0f))
graph export "fig3_bars.png", replace


*==============================================================
* STEP 10: The rupee's worst 20% of months
*==============================================================
_pctile fx, p(80)
gen worst = (fx >= r(r1))
label variable worst "Rupee's worst 20% of months"

* expect: gold US$ about 0, gold PKR about 0.039, rupee about 0.039
tabstat gold gold_pkr fx, by(worst) statistics(mean n)

graph bar (mean) gold gold_pkr fx, over(worst, relabel(1 "Other months" 2 "Worst 20%")) ///
    title("Average monthly returns: rupee's worst months vs others") ///
    ytitle("Average monthly log return") ///
    legend(order(1 "Gold in US$" 2 "Gold in rupees" 3 "Rupee depreciation"))
graph export "fig4_worst.png", replace

restore


*==============================================================
* STEP 11: Figure - the 2022-23 crisis, indexed to 100 in Dec 2021
*==============================================================
keep if month >= tm(2021m12) & month <= tm(2023m9)
sort month

gen gold_pkr_price = gold_usd * pkr_per_usd

gen index_gold_pkr = 100 * gold_pkr_price / gold_pkr_price[1]
gen index_usdpkr   = 100 * pkr_per_usd / pkr_per_usd[1]
gen index_gold_usd = 100 * gold_usd / gold_usd[1]

twoway (line index_gold_pkr month) ///
       (line index_usdpkr month, lpattern(dash)) ///
       (line index_gold_usd month), ///
       title("Gold and the rupee in the 2022-23 devaluation") ///
       subtitle("Index, December 2021 = 100") ///
       ytitle("Index") xtitle("") ///
       legend(order(1 "Gold in rupees" 2 "U.S. dollar in rupees" 3 "Gold in U.S. dollars"))
graph export "fig2_crisis.png", replace

* end values: expect about 165, 162, 102
list month index_gold_pkr index_usdpkr index_gold_usd if month == tm(2023m9)

log close
