# Gold pilot results

Sample: Sep 2000 to Dec 2025, 304 monthly returns (paper: Jan 1990 to Jan 2025, 419 months).

## A. Rebuilding the paper's gold-dollar facts (in U.S. dollars)

| Driver | Correlation | Slope | HAC p-value | R-squared | Paper slope / R-squared |
| --- | --- | --- | --- | --- | --- |
| dxy | -0.45 | -0.95 | 0.000 | 20% | -0.71 / 14% |
| spx | 0.06 | 0.07 | 0.326 | 0% | 0.03 / 0% |
| d_nom10y | -0.28 | -0.05 | 0.000 | 8% | -3.59 / 4% |
| d_real10y | -0.44 | -0.09 | 0.000 | 20% | n/a |

**Asymmetry, regression form.** Gold return on dollar return, with separate slopes for months the dollar rose and months it fell.

- Slope when the dollar rises: -1.12 (p = 0.000)
- Slope when the dollar falls: -0.78 (p = 0.001)
- Test that the two slopes are equal: p = 0.460

**Asymmetry, Ang-Chen exceedance test** (gold vs a short dollar position).

- H- (joint down moves): 0.454  |  paper: 0.381
- H+ (joint up moves): 0.104  |  paper: 0.040
- Bootstrap p-value for H- > H+ being chance: 0.073  |  paper: 0.005

## B. The same question in rupees

Rupee sample: Jan 2004 to Dec 2025, 264 months. Crisis window: Jan 2022 to Sep 2023.

| Regression of gold return on dollar index return | Slope | p-value | R-squared |
| --- | --- | --- | --- |
| Gold in dollars | -1.02 | 0.000 | 21% |
| Gold in rupees | -0.98 | 0.000 | 16% |
| Rupee depreciation (not gold) | 0.03 | 0.620 | 0% |

**Crisis interaction** (gold in rupees on dollar return, crisis dummy and their product):

- dxy: -0.934 (p = 0.000)
- crisis: 0.017 (p = 0.195)
- dxy_x_crisis: -0.647 (p = 0.318)

**Where rupee gold returns came from** (cumulative, %):

| Period | Gold in dollars | Rupee depreciation | Gold in rupees | Dollar index |
| --- | --- | --- | --- | --- |
| Crisis window | 2 | 62 | 65 | 11 |
| Whole rupee sample | 955 | 388 | 5054 | 13 |

**Worst 20% of months for the rupee** (53 months, rupee fell at least 1.4% in the month): average gold return in dollars 0.0%, in rupees 3.9%, Pakistani-saver view: rupee depreciation 3.9%.
