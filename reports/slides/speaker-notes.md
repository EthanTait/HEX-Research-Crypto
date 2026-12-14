# Speaker notes

Main slides 1–20. Appendices are unnumbered.

## 1. Forecasting Solana’s BTC-relative return

- Our project asks whether information from Bitcoin helps us predict Solana’s return after adjusting for its usual relationship with Bitcoin.
- We start with a simple linear model, test whether BTC-related inputs add information, and then use the forecast to decide when to buy SOL.
- The prediction is BTC-adjusted, but the trading position is SOL alone. Keeping those two ideas separate is important throughout the presentation.
- We will show the prediction evidence first, then the trading results, costs, and limitations.

## 2. Can BTC information improve SOL forecasts?

- Notes
- We start with information from SOL itself and additional signals related to BTC.
- The model forecasts SOL’s next five-minute return after adjusting for BTC. We compare seven inputs with a two-input SOL baseline.
- The trading application uses that forecast to decide when to buy SOL. It holds SOL alone, with no BTC position.
- Sources
- HEX research thesis and presentation Notebooks 1–3. The diagram summarizes the selected forecast and long-SOL application.

## 3. One-minute data; five-minute forecasts

- We use one-minute Binance perpetual-futures data for SOL and BTC. The inputs include best quotes, trades, and order-book snapshots.
- The source data are one minute apart, but each forecast covers the following five minutes.
- We use mid-prices for returns and bid and ask quotes to estimate trading costs. We exclude carried-forward prices and the affected following return, and shift book snapshots one minute before use.
- The 2023 history supplies setup and initial training. The results shown here cover 2024, with models fitted on past data one week at a time.
- We repeatedly reviewed 2024 during development, so these results are development evidence.

## 4. What does “BTC-relative return” mean?

- Notes
- The bars show the BTC adjustment in a one-minute example.
- SOL rises zero point three percent. With beta one point three and BTC up zero point two percent, the BTC-related part is zero point two six percent.
- Subtracting the BTC-related part leaves a positive relative return of zero point zero four percent.
- For the forecast target, we add the next five adjusted returns and divide by current adjusted-return volatility. Beta uses the past seven days.
- Sources
- HEX target definition, docs/THESIS.md and presentation Notebook 1. Bar heights are proportional to the stated illustrative returns; these are not measured market observations.

## 5. Seven features used by the full model

- This is the complete seven-feature specification used by our main model. We number the inputs here so the later feature slides and plots are easier to follow.
- The first three describe BTC momentum and SOL’s recent performance after BTC adjustment. The next two describe SOL’s own momentum and trading flow.
- The final two compare SOL and BTC trading flow and describe BTC volatility. All inputs use information available at the prediction time.
- The two highlighted rows are the entire SOL-only baseline: SOL momentum and SOL trading flow. The full model uses those two inputs plus the other five.
- The abbreviation mom. in the plots means momentum, and relative flow means SOL’s smoothed flow minus BTC’s. Notebook 1 builds these columns, and notebook 2 defines which model receives them.

## 6. What is the SOL-only baseline?

- Notes
- The baseline uses just two inputs: feature four, SOL momentum, and feature five, SOL trading flow.
- The full model keeps those same two inputs and adds the other five. The numbered circles refer to the seven-feature table.
- Both models predict the same five-minute BTC-adjusted SOL return. Ridge, training windows, scaling, eligible data and trading rules stay the same.
- This comparison tests whether the five additional inputs improve forecasts beyond SOL’s own history.
- Sources
- Presentation Notebook 2, MODELS definitions and matched forecast evaluation. Feature numbers follow the complete input list on slide 5.

## 7. Price inputs: features 1–3

- The first three inputs describe BTC momentum and SOL’s recent performance relative to BTC.
- BTC momentum is the difference between a fast and a slow moving average of BTC returns. These averages put more weight on recent observations and use spans of three and fifteen minutes.
- The fifteen-minute and sixty-minute gaps add up SOL’s recent BTC-adjusted returns over those windows.
- A negative gap means SOL has recently underperformed its estimated BTC relationship. The model tests whether that gap tends to reverse, rather than assuming every BTC move predicts a delayed SOL move.

## 8. Momentum, flow and volatility: features 4–7

- The remaining four inputs describe SOL’s own momentum, trading flow, relative trading flow, and BTC volatility.
- SOL momentum is a short moving average of SOL returns. It helps us account for simple continuation or reversal in SOL itself.
- Trading flow measures buy volume minus sell volume, divided by their sum, and is smoothed over recent minutes. Relative flow subtracts BTC’s smoothed flow from SOL’s.
- BTC volatility gives the model information about market conditions. We use its logarithm to compress the scale.
- Flow is bounded between minus one and one, and relative flow between minus two and two. Returns and gaps have no fixed bounds. We scale all inputs using training data only.

## 9. Input correlations and the five-minute target

- This heatmap includes the seven model inputs and the five-minute BTC-adjusted target. The outlined bottom row and right-hand column show each input’s association with the future outcome.
- We use one common sample of about eighty-five thousand pre-evaluation minutes. Every forward outcome finishes before 2024, and the target uses the same volatility scaling as the model.
- The individual correlations with the target are small. The strongest negative relationship is SOL flow at about minus 0.036, followed by SOL momentum and the relative gaps.
- These are pooled rank correlations across minutes, not the daily IC of a fitted forecast. An input’s individual correlation can differ from its weight after the model accounts for the other inputs.
- The feature-to-feature part of the matrix still shows overlap between SOL momentum and flow. The later model comparisons test whether combining the inputs improves predictions.
- Notebook 1 creates this plot directly from the seven feature columns and the forward target. The outlined target row uses the same complete pre-evaluation sample for every input.

## 10. Sliding windows: 60 days train, 7 days test

- Notes
- The first row trains on the previous sixty calendar days, from November second through December thirty-first. We exclude the final five minutes so training labels finish before testing.
- We then freeze the fitted coefficients and feature scales for January first through seventh.
- The next fit shifts the entire window forward seven days. It uses November ninth through January seventh, with the same purge, and predicts January eighth through fourteenth.
- The oldest week drops out. Completed test weeks can enter later training once their outcomes are known. The thin purge segment is enlarged so we can see it.
- Sources
- Presentation Notebook 2 and python/notset/presentation.py: fit_weekly. Dates illustrate the unchanged 60-calendar-day lookback, five-minute purge and seven-day refits starting January 1, 2024.

## 11. 2024: BTC inputs improve prediction ranking

- This table isolates the contribution of BTC-related inputs by holding the target, data rows, and fitting procedure constant.
- The SOL-only baseline uses SOL momentum and flow. Its median daily IC is about 0.0229.
- Adding BTC momentum raises that figure to about 0.0342. Adding the relative gaps, relative flow, and BTC volatility raises it further to about 0.0522.
- Both additions improve the day-by-day comparison, with confidence intervals above zero on this development sample.
- This supports the usefulness of the added groups of inputs. It does not tell us that every individual input is necessary.

## 12. 2024: better ranking, little gain in error size

- The main improvement is in ranking outcomes. The seven-input model has median daily IC of 0.0522, compared with 0.0229 for the SOL-only baseline.
- When we compare the models day by day, the median IC gain is about 0.0267. Its 95 percent confidence interval runs from about 0.0185 to 0.0360, above zero.
- The lower panel measures improvement in squared prediction error. That interval includes zero, so evidence for predicting the exact return size is weaker.
- The panels use different scales, so their line lengths should not be compared. We calculate uncertainty using seven-day blocks to allow for dependence across nearby days.
- The model has positive IC on 81.3 percent of evaluated days. That means positive prediction ranking on those days, not an 81.3 percent trade win rate.
- The two panels come from notebook 2’s day-by-day comparison of the seven-input model against the two-input SOL-only baseline. Positive values favor the seven-input model.

## 13. Use the forecast to decide when to buy SOL

- Notes
- We first divide the forecast by its past seven-day standard deviation to form a score.
- A score above three allows a SOL purchase. The position increases with the score up to the one-hundred-thousand-dollar cap. Otherwise, we do not trade.
- After the decision, we wait one minute and buy at the ask. We hold for ten minutes and sell at the bid.
- We check every five minutes and allow one open SOL trade at a time, with no BTC hedge. Each fill pays five basis points in fees, in addition to the observed spread.
- Sources
- Presentation Notebook 3, fixed trading rules and python/notset/eval/single_asset.py. The diagram describes the selected policy and entry/exit timing, without changing any setting.

## 14. 2024 development earns $14.4k after costs

- Under those fixed rules, the BTC-relative model generates 233 trades and earns about fourteen thousand four hundred dollars after modeled costs.
- Profit is positive in both calendar halves: about sixty-six hundred dollars from January through June, and seventy-eight hundred from July through December.
- The SOL-only baseline earns about ten thousand three hundred dollars overall, although it loses money in the second half. The chart compares the two strategies under the same trading rules.
- The one-hundred-thousand-dollar figure is a cap on trade value, not a fully specified investment account. We therefore report dollar profit rather than treating it as an account return.
- The result is promising as an illustration, but the profit confidence interval includes zero. The next slides show why we interpret it cautiously.
- Notebooks 3 and 4 generate and summarize these two trading schedules from the newly fitted forecasts. Both curves use the same position cap, costs, delay and holding rule.

## 15. 2024 trading costs reduce gross profit

- The relative model earns about twenty-four thousand three hundred dollars before costs. Spreads and fees take roughly ninety-nine hundred dollars, leaving fourteen thousand four hundred net.
- Its largest decline in cumulative daily profit is about eighty-one hundred dollars. This uses daily marks and can miss larger losses within a day.
- Adding another 0.02 percent of cost on each buy or sell still leaves about ten thousand seven hundred dollars in modeled profit. That is a cost sensitivity, not proof that these fills are achievable.
- The unadjusted-return model earns more dollars, but it predicts a different outcome and trades more often. Our research question concerns information beyond BTC exposure, so that higher profit is not our primary forecast result.
- The relative model’s profit advantage over the SOL-only baseline remains statistically uncertain, and both strategies retain market exposure.

## 16. 2024 profit depends on five trades

- The largest weakness is dependence on a small number of winning trades.
- The five biggest winners contribute about nineteen thousand nine hundred dollars, which is more than the entire net profit. The other trades together lose about fifty-five hundred dollars.
- Removing winners is not a forecast of future performance. It is a way to show how sensitive the result is to a few large opportunities.
- The profit confidence interval includes zero, so this sample does not establish reliable profitability.
- This led us to ask whether trading more frequently could spread profit across more opportunities.
- Notebook 4 groups the seven-input strategy’s net trade profits into all trades, its five largest winners and the remaining trades. The chart does not combine different strategies.

## 17. 2024: more trades reduced net profit

- We tested that idea by lowering the entry-score cutoff from three to two and a half, and then to two, without changing the forecasts.
- Existing trade sizes above three stay the same. Newly eligible scores below three receive one-third of the maximum position. Each cutoff has its own schedule, so earlier trades can block later opportunities.
- Trade counts rise from 233 to 549 and then to 1,302. Profit before costs barely increases, while fees grow substantially.
- Net profit falls from about fourteen thousand four hundred dollars to fifty-six hundred, and then to a loss of nearly twenty thousand. The losses and dependence on large winners also worsen.
- We therefore kept cutoff three. This rejects the particular lower-cutoff rules we tested; it does not establish that every way of trading more frequently would fail.

## 18. Holdout forecasts retain their ranking advantage

- Notes
- Next, we test the selected model on the new data without retuning its settings.
- The original rule keeps the same requirement for valid book data and runs through July fifteenth. The full sample removes that unused filter and runs through October thirtieth.
- The seven-input model retains a higher daily rank correlation than the SOL-only baseline in both samples. Both paired confidence intervals stay above zero.
- The IC gain comes from daily paired comparisons, so it need not equal the difference between the two headline medians.
- Sources
- HEX holdout evaluation, python/notebooks/presentation/05_holdout_evaluation.ipynb, forecast-quality and paired-forecast tables.
- Completed run: output/holdout/binance2_20251201_20261030_v2; full-period artifacts are in full_seven_inputs/.
- 2024 comparison: output/presentation/sol_relative_2024/forecast_quality.pkl and paired_forecasts.pkl.

## 19. Holdout trading loses money after costs

- Notes
- We then apply the same trading rules to these new forecasts.
- Both holdout samples lose money after costs. The full sample loses about sixteen thousand two hundred dollars, with a Sharpe of minus two point eight seven and daily marked drawdown of about sixteen thousand six hundred dollars.
- In the full period, about six thousand seven hundred dollars of gross profit cannot cover about twenty-two thousand nine hundred dollars in spreads and fees.
- The original rule also loses money before costs. The positive 2024 result therefore does not carry over to profitable trading on this holdout.
- Sources
- HEX holdout evaluation, Notebook 5, pnl_summary.pkl for both declared samples.
- Sharpe: sqrt(365) times mean daily marked net PnL divided by its sample standard deviation, including zero-trade days and a zero risk-free rate.
- Drawdown: decline from the running peak of cumulative daily marked net PnL, including the starting zero level. Fixed $100,000 budget.

## 20. Forecasts generalize, trading loses after costs

- Notes
- Our final conclusion separates the forecast result from the trading result.
- On the full new period, the seven-input model keeps a daily rank correlation of about zero point zero six one, compared with zero point zero two nine for the SOL-only baseline.
- The cost table explains the trading loss. Gross profit is about sixty-seven hundred dollars, while spreads and fees total about twenty-two thousand nine hundred dollars.
- Net PnL is minus sixteen thousand two hundred dollars, annualized Sharpe is minus two point eight seven, and maximum daily marked drawdown is about sixteen thousand six hundred dollars.
- These figures use the full seven-input sample with the book filter removed. We keep the original-rule result on the preceding slides. Both samples support the same conclusion about losses under this trading rule.
- Sources
- HEX holdout evaluation, Notebook 5, full_seven_inputs/forecast_quality.pkl and pnl_summary.pkl.
- Daily Sharpe uses all 334 calendar days, sqrt(365), sample standard deviation and a zero risk-free rate. Drawdown is 16.63% of the fixed $100,000 budget.
- The selected forecast and trading parameters remain unchanged. Full-period eligibility removes the unused book-data filter; original common-book eligibility stops July 15, 2026.

## 21. Appendix: model weights point to relative reversal

- This supporting slide shows how the model’s weights vary across fifty-three weekly fits.
- BTC momentum has a positive weight at every fit, while both relative gaps have negative weights throughout.
- A negative gap weight means recent SOL underperformance contributes positively to the forecast, with the other inputs held fixed. That is consistent with short-run relative reversal.
- SOL momentum and flow are mostly negative, while the BTC volatility weight is less stable.
- The bars show variation across fitted weights, not confidence intervals. Correlated inputs and the Ridge penalty limit what we can infer about each input separately or about causation.
- Notebook 2 saves each weekly weight for the seven-input relative-return model. The plotted bars are averages plus and minus one standard deviation across fits.

## 22. Appendix: more features did not improve ranking

- We also checked whether adding more inputs improved the forecast.
- Adding order-book imbalance leaves median daily IC slightly lower, with no clear improvement in the day-by-day comparison.
- We then added two products of inputs: the short gap times SOL flow, and the short gap times BTC volatility. That model has slightly smaller return-size error, but its ranking performance is worse.
- These results favor the simpler seven-input specification for our ranking objective. They also illustrate why adding complexity should require measured improvement.

