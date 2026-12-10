*==============================================================
* gold_pilot.do
* Does gold protect Pakistani savers?
* A rupee extension of "Economic Drivers of Gold"
* Muhammad Murtaza Shahid, December 2026
*
* Files needed in the same folder:
*   returns_monthly.csv  (monthly returns)
*   levels_monthly.csv   (monthly prices, for the chart)
*==============================================================

clear all
set more off

* Change this to the folder where you saved the files
cd "C:\Users\YourName\Documents\gold-pilot"

log using gold_pilot_log.txt, text replace


*==============================================================
* STEP 1: Load the data
*==============================================================
import delimited "returns_monthly.csv", clear

* The date comes in as text like "2022-01-31".
* Turn it into a monthly Stata date like 2022m1.
gen month = mofd(date(date, "YMD"))
format month %tm

* Tell Stata this is monthly time-series data
tsset month

* What the variables mean (all are monthly log returns, 0.01 = about 1%):
*   gold      = return on gold, in U.S. dollars
*   dxy       = return on the U.S. dollar index (positive = dollar got stronger)
*   spx       = return on the S&P 500
*   fx        = change in rupees per dollar (positive = rupee got weaker)
*   gold_pkr  = return on gold in rupees (= gold + fx)
*   d_real10y = change in the 10-year real interest rate (percentage points)
*   d_nom10y  = change in the 10-year Treasury yield (percentage points)

summarize gold dxy spx fx gold_pkr d_real10y d_nom10y


*==============================================================
* STEP 2: Rebuild the paper's main result (in U.S. dollars)
*==============================================================

* 2a. Correlations of gold with each variable
*     Paper: correlation of gold with the dollar index is about -0.35
pwcorr gold dxy spx d_nom10y d_real10y, sig

* 2b. Regress gold on the dollar index.
*     regress gives the slope and R-squared.
*     Paper: slope = -0.71, R-squared = 14%   (expect here: about -0.95 and 20%)
regress gold dxy

*     newey gives the same slope but with Newey-West standard errors,
*     which correct for autocorrelation over time (the paper uses these).
*     lag(3) = allow correlation up to 3 months apart.
newey gold dxy, lag(3)

* 2c. Compare with the other possible drivers
regress gold spx
regress gold d_nom10y
regress gold d_real10y


*==============================================================
* STEP 3: Is the effect asymmetric?
*         Does gold fall more when the dollar rises
*         than it gains when the dollar falls?
*==============================================================

* Split the dollar return into two parts:
*   dxy_up   = the dollar return in months it rose (0 otherwise)
*   dxy_down = the dollar return in months it fell (0 otherwise)
gen dxy_up = 0
replace dxy_up = dxy if dxy > 0

gen dxy_down = 0
replace dxy_down = dxy if dxy < 0

* If gold reacts more to dollar rises, the dxy_up slope
* should be more negative than the dxy_down slope.
* (expect: dxy_up about -1.12, dxy_down about -0.78)
newey gold dxy_up dxy_down, lag(3)

* Test whether the two slopes are equal (expect p about 0.46)
test dxy_up = dxy_down


*==============================================================
* STEP 4: The same question in rupees
*==============================================================

* The rupee data start in 2004, so keep only months that have them
keep if fx != .

* 4a. Gold in dollars vs gold in rupees, both on the dollar index
*     (expect slopes about -1.02 and -0.98)
regress gold dxy
regress gold_pkr dxy
newey gold_pkr dxy, lag(3)

* 4b. Does the rupee move with the global dollar? (expect slope about 0.03)
regress fx dxy
newey fx dxy, lag(3)

* 4c. Is the dollar price of gold related to the rupee's moves? (expect about 0)
pwcorr gold fx, sig


*==============================================================
* STEP 5: The 2022-23 crisis
*==============================================================

* Crisis = January 2022 to September 2023
gen crisis = 0
replace crisis = 1 if month >= tm(2022m1) & month <= tm(2023m9)

* Interaction: lets the dollar effect be different during the crisis
gen dxy_crisis = dxy * crisis

newey gold_pkr dxy crisis dxy_crisis, lag(3)


*==============================================================
* STEP 6: Total % change during each devaluation
*         (adding up monthly log returns gives the total log return;
*          100*(exp(total)-1) turns it into a normal % change)
*==============================================================

* --- 2022-23 crisis ---
* Gold in dollars (expect about +2%)
summarize gold if crisis == 1
display 100*(exp(r(sum))-1)

* Rupee depreciation (expect about +62%)
summarize fx if crisis == 1
display 100*(exp(r(sum))-1)

* Gold in rupees (expect about +65%)
summarize gold_pkr if crisis == 1
display 100*(exp(r(sum))-1)

* Dollar index (expect about +11%)
summarize dxy if crisis == 1
display 100*(exp(r(sum))-1)

* --- 2018-19 devaluation, Dec 2017 to Jun 2019 ---
* (expect about +11%, +57%, +74% and +3%)
gen deval1819 = 0
replace deval1819 = 1 if month >= tm(2017m12) & month <= tm(2019m6)

summarize gold if deval1819 == 1
display 100*(exp(r(sum))-1)

summarize fx if deval1819 == 1
display 100*(exp(r(sum))-1)

summarize gold_pkr if deval1819 == 1
display 100*(exp(r(sum))-1)

summarize dxy if deval1819 == 1
display 100*(exp(r(sum))-1)


*==============================================================
* STEP 7: The rupee's worst months
*==============================================================

* Find the cut-off for the worst 20% of months for the rupee
_pctile fx, p(80)
display r(r1)

* Average returns in those months
* (expect: gold in $ about 0%, gold in rupees about 3.9%, rupee fall about 3.9%)
summarize gold gold_pkr fx if fx >= r(r1)


*==============================================================
* STEP 8: Figure 1 - the 2022-23 crisis, indexed to 100 in Dec 2021
*==============================================================
import delimited "levels_monthly.csv", clear

gen month = mofd(date(date, "YMD"))
format month %tm

* Keep December 2021 to September 2023
keep if month >= tm(2021m12) & month <= tm(2023m9)
sort month

* Gold price in rupees = gold price in dollars x rupees per dollar
gen gold_pkr_price = gold_usd * usdpkr

* Index each series so that December 2021 = 100
gen index_gold_pkr = 100 * gold_pkr_price / gold_pkr_price[1]
gen index_usdpkr   = 100 * usdpkr / usdpkr[1]
gen index_gold_usd = 100 * gold_usd / gold_usd[1]

twoway (line index_gold_pkr month) ///
       (line index_usdpkr month, lpattern(dash)) ///
       (line index_gold_usd month), ///
       ytitle("Index, Dec 2021 = 100") xtitle("") ///
       legend(order(1 "Gold in rupees" 2 "U.S. dollar in rupees" 3 "Gold in U.S. dollars"))

graph export "figure1.png", replace

* End values (expect about 165, 162 and 102)
list month index_gold_pkr index_usdpkr index_gold_usd if month == tm(2023m9)


*==============================================================
* STEP 9: Export the main regressions to a Word table (Table 1)
*==============================================================

* outreg2 is a free add-on. Install it once (needs internet):
ssc install outreg2, replace

* Reload the returns and rebuild the variables we need
import delimited "returns_monthly.csv", clear
gen month = mofd(date(date, "YMD"))
format month %tm
tsset month

gen dxy_up = 0
replace dxy_up = dxy if dxy > 0
gen dxy_down = 0
replace dxy_down = dxy if dxy < 0

gen crisis = 0
replace crisis = 1 if month >= tm(2022m1) & month <= tm(2023m9)
gen dxy_crisis = dxy * crisis

* Column 1: gold on the dollar index, 2000-2025
* "replace" starts a new file; every later column uses "append".
newey gold dxy, lag(3)
outreg2 using results_table.doc, replace word ctitle("Gold ($)") ///
    title("Table 1. Gold, the U.S. dollar and the rupee (Newey-West, 3 lags)") dec(2)

* Column 2: asymmetry - separate slopes for dollar-up and dollar-down months
newey gold dxy_up dxy_down, lag(3)
outreg2 using results_table.doc, append word ctitle("Gold ($), up/down") dec(2)

* Columns 3 to 5 use only months with rupee data (2004 onward)
keep if fx != .

* Column 3: gold in rupees on the dollar index
newey gold_pkr dxy, lag(3)
outreg2 using results_table.doc, append word ctitle("Gold (PKR)") dec(2)

* Column 4: the rupee itself on the dollar index
newey fx dxy, lag(3)
outreg2 using results_table.doc, append word ctitle("Rupee fall") dec(2)

* Column 5: gold in rupees, with the 2022-23 crisis
newey gold_pkr dxy crisis dxy_crisis, lag(3)
outreg2 using results_table.doc, append word ctitle("Gold (PKR), crisis") dec(2)

* Stata now shows a link to results_table.doc. Open it in Word and
* copy the table into the note where it says [PASTE STATA TABLE HERE].

log close
