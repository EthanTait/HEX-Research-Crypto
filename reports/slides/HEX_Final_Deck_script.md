# HEX final deck: talk script

For the class presentation on 16 December 2026. One block per slide, word for word the speaker notes inside `HEX_Final_Deck.pptx`. Change the wording until it sounds like you; keep the numbers exact.

- **Length.** 1,132 words, about 8:40 read straight through at 130 words a minute. With a pause on each chart it should land between 10 and 11 minutes, inside a 12-minute slot. Time one run-through together.
- **Who speaks.** A proposal, not a decision: Ethan takes slides 1-4, 8-9 and 11-13 (about 5:05), Hank takes 5-7, 10 and 14 (about 3:35). With fewer handovers: Ethan 1-4 and 11-14 (about 4:50), Hank 5-10 (about 3:55).
- **Slow down on** slide 3 (the two headline numbers), slide 10 (the holdout picture) and slide 11 (3 bps earned against 11 bps paid).
- **Check before presenting.** The VIP fee rates on slide 12 were not confirmed against Binance's published schedule; only the regular tier (5 bps) and the BNB discount were.

## Run of show

| Slide | Title | Speaker | Time |
|---|---|---|---|
| 1 | Forecasting Solana Against Bitcoin | Ethan | 0:25 |
| 2 | The Question | Ethan | 0:20 |
| 3 | Headline Result on Unseen Data | Ethan | 0:35 |
| 4 | What “Relative to Bitcoin” Means | Ethan | 0:35 |
| 5 | How It Was Tested | Hank | 0:35 |
| 6 | Seven Features, Two Ideas | Hank | 0:35 |
| 7 | The Forecast Holds on Unseen Data | Hank | 0:40 |
| 8 | Turning the Forecast into a Trade | Ethan | 0:40 |
| 9 | 2024: $14,357 of Profit, All of It from Five Trades | Ethan | 0:40 |
| 10 | On Unseen Data the Forecast Works and the Trade Loses | Hank | 0:40 |
| 11 | Why: The Trade Pays Three Times What It Earns | Ethan | 0:35 |
| 12 | No Binance Fee Tier Turns It Profitable | Ethan | 0:35 |
| 13 | We Pushed Harder and the Answer Did Not Change | Ethan | 0:40 |
| 14 | Final Thoughts | Hank | 1:00 |

Appendix slides A1-A4 (feature definitions, threshold and slippage sensitivity, the five feature checks, the caution on the accuracy measure) have no script. They are there for questions.

## Script

### 1. Forecasting Solana Against Bitcoin (Ethan, 0:25)

We are HEX Research. Our project asks whether Bitcoin helps forecast Solana over the next few minutes, and whether that forecast is worth trading. The short version: the forecast holds up on data we had never seen, and the trading rule built on it does not. We will spend most of our time on results.

### 2. The Question (Ethan, 0:20)

This is the whole project in one question. Solana and Bitcoin move together most of the time. We ask whether Bitcoin's recent behaviour says anything about what Solana does next, beyond what Solana's own history already says.

### 3. Headline Result on Unseen Data (Ethan, 0:35)

Two numbers carry the result, and both come from the holdout: eleven months of data that arrived after the model and trading rule were fixed. On the left, the forecast. Its ranking accuracy is about twice that of a baseline that only sees Solana. On the right, the trade. The same forecast, turned into a simple long-only rule, loses about sixteen thousand dollars on a hundred-thousand-dollar position cap. The rest of the talk explains both numbers.

### 4. What “Relative to Bitcoin” Means (Ethan, 0:35)

Here is what relative to Bitcoin means. Suppose Solana rises 0.3 percent in a minute. Bitcoin rose 0.2 percent, and Solana normally moves about 1.3 times as much, so Bitcoin already explains 0.26 of it. The leftover 0.04 percent is Solana's move relative to Bitcoin. That leftover is what we forecast, five minutes ahead. We do this because most of Solana's move is just the crypto market, and a model can look clever simply by riding it.

### 5. How It Was Tested (Hank, 0:35)

The test design is what makes the result trustworthy. Everything was chosen on 2024: the features, the model settings and the trading rule. We then ran exactly that, unchanged, on a new archive from December 2025 to October 2026. The model is linear, refit every week on the previous sixty days only. Costs are real: we buy at the ask, sell at the bid, pay five basis points on every fill, and act one minute late.

### 6. Seven Features, Two Ideas (Hank, 0:35)

The model uses seven inputs built on two ideas. The first is delayed adjustment: news may show up in Bitcoin before Solana has fully reacted, so we include Bitcoin's momentum and volatility. The second is price pressure: heavy one-sided trading can push Solana away from its usual relationship with Bitcoin, and that push tends to fade. The gaps and relative flow measure it. The two cards marked baseline are the comparison model: Solana's own momentum and flow, nothing from Bitcoin.

### 7. The Forecast Holds on Unseen Data (Hank, 0:40)

This is the forecast result. IC is the rank correlation, inside each day, between what we forecast and what happened. In 2024 the baseline scores 0.023 and our model 0.052. On the holdout the gap is just as wide: 0.029 against 0.061. The daily gain is 0.031 with a confidence interval from 0.025 to 0.042, and the model is right-way-round on 87 percent of days. These are small numbers, which is normal at five minutes, but they are stable and they did not fade on new data.

### 8. Turning the Forecast into a Trade (Ethan, 0:40)

To ask whether the forecast is worth money we need a trading rule, and we kept it simple. We compare the forecast with its own recent range and act only when it is more than three times its usual size. One minute later we buy Solana at the ask, up to a hundred thousand dollars. We hold ten minutes and sell at the bid, paying fees both ways. Notice the mismatch at the bottom: the forecast is relative to Bitcoin, but the position is plain long Solana. That matters later.

### 9. 2024: $14,357 of Profit, All of It from Five Trades (Ethan, 0:40)

In 2024, the year we designed on, the rule looks good. It makes about fourteen thousand dollars with a Sharpe ratio above one, and it is profitable in both halves of the year. But look at where the money comes from. Five trades out of 234 make almost twenty thousand dollars. The other 229 trades together lose money. And the confidence interval on the average day includes zero. So even before the holdout, this was a result to be suspicious of.

### 10. On Unseen Data the Forecast Works and the Trade Loses (Hank, 0:40)

This is the most important picture in the deck. The top panel is cumulative profit on the holdout. It falls all year and ends at minus sixteen thousand dollars. The bottom panel is the forecast's accuracy over exactly the same months. It stays well above the baseline and above zero the whole time. So the forecast did not break. The trade built on it did. The interval on the average day is entirely below zero, so this is a real loss, not bad luck.

### 11. Why: The Trade Pays Three Times What It Earns (Ethan, 0:35)

Why does a working forecast lose money? Costs. Before costs the positions actually earned about sixty-seven hundred dollars, so the forecast was pointing the right way. But trading them cost almost twenty-three thousand, nearly all of it exchange fees. Per round trip, that is about three basis points earned against eleven paid. There is a second reason too: the position is unhedged, so Solana can beat Bitcoin, exactly as forecast, and still go down.

### 12. No Binance Fee Tier Turns It Profitable (Ethan, 0:35)

A fair question is whether a cheaper fee tier would fix this. It would not. This chart reprices the same 468 holdout trades at each Binance futures taker tier. The dark bar is the regular tier, which is what this strategy would actually pay, because it trades only a few million dollars a month. Every tier down to the very lowest still loses. The break-even fee is about one basis point a side, below anything Binance publishes for takers.

### 13. We Pushed Harder and the Answer Did Not Change (Ethan, 0:40)

Before settling on this conclusion we pushed further, on 2023 and 2024 only. We added two more coins, hedged with Bitcoin, and stretched the horizon to an hour and two hours. Four things came out. The signal is simple: one feature carries most of it. It is one-sided: coins that fall behind Bitcoin recover, coins that run ahead do not give it back. A hedged trade still loses to fees. And an independent recomputation and a code audit agreed with our pipeline. None of this changed the answer.

### 14. Final Thoughts (Hank, 1:00)

So, can Bitcoin tell us where Solana is going next? Yes for the forecast, no for the trade. One: ranking accuracy roughly doubles against a Solana-only baseline, and it holds on eleven months of new data. Two: the simple trade built on it loses sixteen thousand dollars, because it pays three times what it earns. Three: who could still use it. A desk that is buying Solana anyway pays those fees either way, so for that desk the only question is whether the timing helps. On these trades it earned about three basis points before costs. We have not tested it as an execution rule, so that is a lead, not a result. The other routes are much lower fees, longer holds, or a Bitcoin hedge. Thank you. We are happy to take questions.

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
| Is the holdout clean? | Yes. December 2025 to October 2026 arrived after the model and rule were fixed. January to November 2025 was never opened by either of us. | Slide 5 |
| Is the loss just bad luck? | No. The average day is -$48 with a 95% interval from -$82 to -$11. The Solana-only baseline loses more, -$29,453. | Slide 10 |
| Is the 3 bps for a desk statistically real? | Not established. It is the holdout total before costs divided by what was traded, with no interval on it yet, and it was not tested as an execution rule. `python/scripts/gross_interval.py` computes the interval from the saved holdout run. | Slides 11, 14 |
