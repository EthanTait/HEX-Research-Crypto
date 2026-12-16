# HEX final deck: talk script

For the class presentation on 16 December 2026. One block per slide, word for word the speaker notes inside `HEX_Final_Deck.pptx`. Change the wording until it sounds like you; keep the numbers exact.

- **Length.** 1,568 words: about 12:05 read straight through at 130 words a minute, or 10:50 at 145. That fills a 12-minute slot with almost no slack, so time one run-through together.
- **Who speaks (decided 16 December).** Ethan takes slides 1-4 and 11-14 (about 8:10), Hank takes 5-10 (about 3:55). Two handovers: after slide 4 and after slide 10.
- **Ethan's sections are written to explain every term they use.** Each one defines its quantities in the sentence that introduces them (holdout, ranking accuracy, baseline, beta, mid price, taker fee, basis point, hedge), and gives the arithmetic behind each number on the slide.
- **If you are running long, cut in this order** (about 50 seconds in total): the last sentence of slide 14 before the thank-you (what we would do next); the BNB clause and the last sentence on slide 12; finding three on slide 13 (the hedged trade), which the slide's third card already states.
- **Slow down on** slide 3 (the two headline numbers), slide 10 (the holdout picture) and slide 11 (3 bps earned against 11 bps paid).
- **Check before presenting.** The VIP fee rates on slide 12 were not confirmed against Binance's published schedule; only the regular tier (5 bps) and the 10% BNB discount were. The script only relies on the regular tier, the break-even of 1.1 bps, and the 1.7 printed on the chart.

## Run of show

| Slide | Title | Speaker | Time |
|---|---|---|---|
| 1 | Forecasting Solana Against Bitcoin | Ethan | 0:30 |
| 2 | The Question | Ethan | 0:35 |
| 3 | Headline Result on Unseen Data | Ethan | 1:10 |
| 4 | What “Relative to Bitcoin” Means | Ethan | 1:00 |
| 5 | How It Was Tested | Hank | 0:35 |
| 6 | Seven Features, Two Ideas | Hank | 0:35 |
| 7 | The Forecast Holds on Unseen Data | Hank | 0:40 |
| 8 | Turning the Forecast into a Trade | Hank | 0:40 |
| 9 | 2024: $14,357 of Profit, All of It from Five Trades | Hank | 0:40 |
| 10 | On Unseen Data the Forecast Works and the Trade Loses | Hank | 0:40 |
| 11 | Why: The Trade Pays Three Times What It Earns | Ethan | 1:10 |
| 12 | No Binance Fee Tier Turns It Profitable | Ethan | 1:00 |
| 13 | We Pushed Harder and the Answer Did Not Change | Ethan | 1:25 |
| 14 | Final Thoughts | Ethan | 1:15 |

Appendix slides A1-A4 (feature definitions, threshold and slippage sensitivity, the five feature checks, the caution on the accuracy measure) have no script. They are there for questions.

## Script

### 1. Forecasting Solana Against Bitcoin (Ethan, 0:30)

We are HEX Research, Ethan Tait and Hank Rugg. We built a model that forecasts Solana's next five minutes from one-minute Binance futures data, then tested whether trading it makes money after real costs. I cover the question and the result, Hank covers how it was built and tested, and I close with why the trade fails and how we checked our work.

### 2. The Question (Ethan, 0:35)

Solana and Bitcoin move together most of the time. That alone is not useful: by the time you see Bitcoin move, Solana has usually moved too. So we ask something narrower: does Bitcoin's recent behaviour say anything about Solana's next move that Solana's own recent behaviour does not? We compare two models that differ only in that. One sees Solana alone, the other also sees Bitcoin. Any gap between them is what Bitcoin adds.

### 3. Headline Result on Unseen Data (Ethan, 1:10)

Both numbers come from the holdout: December 2025 to October 2026, eleven months of data collected after we fixed the model and the trading rule on 2024. The model and the rule were not changed once we saw it. Left, the forecast. Each day we rank about 1,400 five-minute forecasts, rank what actually happened, and correlate the two rankings. Zero is no skill, one is perfect. The model that sees Bitcoin scores 0.061 on a typical day. The baseline, the same model given only Solana's own recent return and its buy-versus-sell volume, scores 0.029. Bitcoin's information roughly doubles the accuracy, and the score is above zero on 87 percent of days. Right, the trade. When the forecast is unusually high we buy up to $100,000 of Solana futures, hold ten minutes and sell, paying the bid-ask spread and exchange fees. That rule made 468 trades and lost $16,175.

### 4. What “Relative to Bitcoin” Means (Ethan, 1:00)

This is the quantity we forecast. Take a minute where Solana rises 0.30 percent and Bitcoin rises 0.20. Suppose Solana has lately moved 1.3 times as much as Bitcoin. That multiple is its beta. We re-estimate it every minute from the previous seven days of one-minute returns, never using the current minute. Bitcoin then explains 1.3 times 0.20, which is 0.26 percent, and the leftover 0.04 percent is Solana's move relative to Bitcoin. Our target is that leftover summed over the next five minutes, scaled by its recent volatility so quiet and wild days compare. We forecast the leftover because most of Solana's raw move is the whole crypto market moving, which Bitcoin already shows. One consequence matters later: the forecast is about Solana against Bitcoin, but the trade we test buys Solana alone.

### 5. How It Was Tested (Hank, 0:35)

The test design is what makes the result trustworthy. Everything was chosen on 2024: the features, the model settings and the trading rule. We then ran exactly that, unchanged, on a new archive from December 2025 to October 2026. The model is linear, refit every week on the previous sixty days only. Costs are real: we buy at the ask, sell at the bid, pay five basis points on every fill, and act one minute late.

### 6. Seven Features, Two Ideas (Hank, 0:35)

The model uses seven inputs built on two ideas. The first is delayed adjustment: news may show up in Bitcoin before Solana has fully reacted, so we include Bitcoin's momentum and volatility. The second is price pressure: heavy one-sided trading can push Solana away from its usual relationship with Bitcoin, and that push tends to fade. The gaps and relative flow measure it. The two cards marked baseline are the comparison model: Solana's own momentum and flow, nothing from Bitcoin.

### 7. The Forecast Holds on Unseen Data (Hank, 0:40)

This is the forecast result. IC is the rank correlation, inside each day, between what we forecast and what happened. In 2024 the baseline scores 0.023 and our model 0.052. On the holdout the gap is just as wide: 0.029 against 0.061. The daily gain is 0.031 with a confidence interval from 0.025 to 0.042, and the model is right-way-round on 87 percent of days. These are small numbers, which is normal at five minutes, but they are stable and they did not fade on new data.

### 8. Turning the Forecast into a Trade (Hank, 0:40)

To ask whether the forecast is worth money we need a trading rule, and we kept it simple. We compare the forecast with its own recent range and act only when it is more than three times its usual size. One minute later we buy Solana at the ask, up to a hundred thousand dollars. We hold ten minutes and sell at the bid, paying fees both ways. Notice the mismatch at the bottom: the forecast is relative to Bitcoin, but the position is plain long Solana. That matters later.

### 9. 2024: $14,357 of Profit, All of It from Five Trades (Hank, 0:40)

In 2024, the year we designed on, the rule looks good. It makes about fourteen thousand dollars with a Sharpe ratio above one, and it is profitable in both halves of the year. But look at where the money comes from. Five trades out of 234 make almost twenty thousand dollars. The other 229 trades together lose money. And the confidence interval on the average day includes zero. So even before the holdout, this was a result to be suspicious of.

### 10. On Unseen Data the Forecast Works and the Trade Loses (Hank, 0:40)

This is the most important picture in the deck. The top panel is cumulative profit on the holdout. It falls all year and ends at minus sixteen thousand dollars. The bottom panel is the forecast's accuracy over exactly the same months. It stays well above the baseline and above zero the whole time. So the forecast did not break. The trade built on it did. The interval on the average day is entirely below zero, so this is a real loss, not bad luck.

### 11. Why: The Trade Pays Three Times What It Earns (Ethan, 1:10)

Hank showed the trade losing while the forecast kept working. This is why, in dollars. Measured at mid prices, halfway between the best bid and ask, the 468 positions gained $6,727, so the price did rise after we bought. Then two costs. We buy at the ask and sell at the bid, which cost $2,317. And Binance charges a taker fee, the fee on orders that execute immediately, of 5 basis points, 0.05 percent, on the value of every fill, entry and exit: $20,585. Net, a loss of $16,175. Per trade, positions averaged about $44,000, so the gain is 3 basis points of the position and the cost is 11: ten in fees for the two fills and one in spread. There is a second leak. The forecast says Solana will beat Bitcoin, but the position is Solana alone. If both fall and Solana falls less, the forecast is right and the trade still loses.

### 12. No Binance Fee Tier Turns It Profitable (Ethan, 1:00)

Would a cheaper fee tier fix it? Binance lowers the taker fee as your 30-day trading volume grows, and takes 10 percent off if you pay fees in its BNB token. A fee is a fixed fraction of the value traded, so we can reprice the same 468 trades exactly at each tier, leaving the spread cost unchanged. The dark bar is the regular tier, 5 basis points, and it is the one we would pay: the rule trades about $3.7 million a month, below the volume the first discount tier requires. Every tier still loses. With no fees at all it keeps $4,410, the gain minus the spread. Divide that by the $41 million traded and the break-even fee is 1.1 basis points a fill. The cheapest tier on the chart charges 1.7.

### 13. We Pushed Harder and the Answer Did Not Change (Ethan, 1:25)

Before accepting that answer we tried to break it, on 2023 and 2024 only, so nothing here touches the holdout. We added two coins, XRP and Dogecoin; a hedged trade that shorts Bitcoin against each coin in proportion to its beta; and horizons of 15 minutes, one hour and two hours. Four findings. One, the signal is simple: at one hour a single input, how far the coin has drifted from the path Bitcoin implies over the last hour, forecasts as well as all seven. Two, it is one-sided: coins that fall behind Bitcoin recover 6 to 13 basis points over the next hour; coins that run ahead do not give it back. Three, the hedged trade earns 5 to 8 basis points per round trip and costs about 22, because it trades two instruments in and out. Four, we checked ourselves. Rerunning the paper's 2024 results from raw files on a second machine reproduced all 120 numbers. A code audit found no use of future data and one flaw: our accuracy measure reads slightly high. Corrected, on 2024 the model beats the baseline 1.9 times, not 2.3.

### 14. Final Thoughts (Ethan, 1:15)

So, can Bitcoin tell us where Solana is going next? Yes for the forecast, no for the trade. One: Bitcoin's information doubles the ranking accuracy of a Solana-only model, 0.061 against 0.029, on eleven months we never tuned on. Two: trading it with market orders loses $16,175, because each trade earns 3 basis points and pays 11, and no fee tier closes that gap. Three: who could still use it. A desk already buying Solana pays the fees with or without our forecast, so only the timing matters to it. On our trades, buying when the forecast was high was worth about 3 basis points. That average has no error bar yet and is untested as an execution rule, so it is a lead, not a result. Next we would train the model on what the trade actually earns, Solana's own ten-minute move net of costs, and test it on new data. Thank you. We are happy to take questions.

## Likely questions

| Question | Short answer | Point to |
|---|---|---|
| Why does a forecast that works lose money? | Costs. The holdout trades earned about 3 bps a round trip and paid about 11. The position is also unhedged, so Solana can beat Bitcoin and still fall. | Slide 11 |
| Would a cheaper fee tier fix it? | No. Break-even is about 1.1 bps a side, and the rule trades about $3.7M a month, which is the regular 5 bps tier. | Slide 12 |
| Is the 2024 profit real? | It is concentrated: five trades made $19,913 and the other 229 lost $5,556. 2024 was also the year the rule was designed on. | Slide 9 |
| Could you trade more often? | Tested on 2024: lowering the entry threshold from 3 to 2.5 cut profit from $14,357 to $3,983, and at 2 it lost $19,580. | Appendix A2 |
| How sensitive is it to worse fills? | Two more basis points of slippage a fill takes the holdout from -$16,175 to -$24,409. | Appendix A2 |
| Is the accuracy number inflated? | Slightly. A within-day rank correlation has a small upward bias for this kind of feature, a few percent of the figure at five minutes. On a stricter measure the model still scores about 1.9 times the baseline on 2024 (0.0247 against 0.0133). | Appendix A4 |
| Why not hedge with Bitcoin, or hold longer? | Tried on 2023 and 2024 with three coins at 60 minutes: a hedged trade earns 5 to 8 bps a round trip and pays about 22. In sample only, so it supports the result and is not a headline. | Slide 13, Appendix A3 |
| Is the holdout clean? | The model, features, penalty and trading rule were fixed on 2024 and not changed afterwards. Two things to state if asked. First, the holdout run declared two samples and we present the full eleven months; the shorter one, to mid-July, which also required order-book data to be present, gives the same answer: accuracy 0.064 against 0.032 and a loss of $13,442. Second, the 2024 figures were regenerated on 14 December under that same simpler data rule, after the holdout had been run, which moved them slightly (233 to 234 trades, $14,407 to $14,357). No results were ever computed on January to November 2025; its last three months were read only as training history for the first holdout fits. | Slide 5 |
| Is the loss just bad luck? | No. The average day is -$48 with a 95% interval from -$82 to -$11. The Solana-only baseline loses more, -$29,453. | Slide 10 |
| Is the 3 bps for a desk statistically real? | Not established. It is the holdout total before costs divided by what was traded, with no interval on it yet, and it was not tested as an execution rule. `python/scripts/gross_interval.py` computes the interval from the saved holdout run. On 2024 the same figure is 26 bps with a 95% interval from 0.2 to 66, and five trades carry it. | Slides 11, 14 |
