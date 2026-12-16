// HEX Research final deck. Light "paper" style carried over from the JPM capstone deck
// (warm background, dark ink, teal accent, white cards, hero numbers), with a hexagon motif.
// node build_deck.js <output.pptx> <holdout_figure.png> <numbers.json>
// needs `npm install pptxgenjs` and APPLY_THEME pointing at an apply_theme.js helper that writes the
// theme colours into the saved file (pptxgenjs cannot). without it the deck builds in office's stock colours.
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const applyTheme = process.env.APPLY_THEME ? require(process.env.APPLY_THEME).applyTheme : async () => console.warn("APPLY_THEME not set: stock colours");

const OUT = process.argv[2], FIG = process.argv[3];
const N = JSON.parse(fs.readFileSync(process.argv[4], "utf8"));

const THEME = {
  name: "HEX Paper", headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "1E2731", lt1: "FFFFFF", dk2: "5C6471", lt2: "EDE9E1", accent1: "00767A", accent2: "C05621",
            accent3: "9EC2BE", accent4: "C9C3B6", accent5: "3A434F", accent6: "9AA0A8", hlink: "00767A", folHlink: "5C6471" },
};
const HEX = THEME.colors;            // hex, for the chart options that cannot take a scheme colour
const SAGE = "DFE0D6", BLUSH = "F1D3C2";
const MAIN = 14;                      // numbered slides; the appendix is unnumbered

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";         // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Ethan Tait and Hank Rugg";
pres.company = "HEX Research";
pres.title = "Forecasting Solana Against Bitcoin";
const C = pres.SchemeColor;
const INK = C.text1, MUTED = C.text2, WHITE = C.background1, PAPER = C.background2;
const TEAL = C.accent1, RUST = C.accent2, MINT = C.accent3, RULE = C.accent4, SLATE = C.accent5, GREY = C.accent6;
const W = 13.333, M = 0.6, CW = W - 2 * M;
const BRAND = "HEX Research   |   Fordham MSQF";

// ---------- layouts
const footer = (numbered) => [
  { line: { x: M, y: 6.9, w: CW, h: 0, line: { color: SLATE, width: 0.75 } } },
  { text: { text: BRAND, options: { x: M, y: 6.98, w: 6, h: 0.3, fontSize: 10, bold: true, color: INK, margin: 0 } } },
].concat(numbered ? [{ text: { text: `/  ${MAIN}`, options: { x: 12.3, y: 6.98, w: 0.43, h: 0.3, fontSize: 10, bold: true, color: INK, align: "right", valign: "top", margin: 0 } } }] : []);
const pageNo = { x: 11.72, y: 6.993, w: 0.55, h: 0.3, fontSize: 10, bold: true, color: INK, align: "right", margin: 0 };

pres.defineSlideMaster({
  title: "TITLE", background: { color: PAPER }, margin: [0.5, M, 0.7, M],
  objects: [
    { text: { text: BRAND, options: { x: M, y: 0.45, w: 6, h: 0.3, fontSize: 10, bold: true, color: INK, margin: 0 } } },
    { line: { x: M, y: 6.6, w: CW, h: 0, line: { color: SLATE, width: 0.75 } } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 1.75, w: 8.4, h: 2.1, fontSize: 52, bold: true, color: INK, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 4.35, w: 7.9, h: 0.95, fontSize: 18, color: MUTED, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "STATEMENT", background: { color: SAGE }, margin: [0.5, M, 0.7, M], objects: footer(true), slideNumber: pageNo,
});
const frame = (numbered) => ({
  background: { color: PAPER }, margin: [0.5, M, 0.7, M],
  objects: footer(numbered).concat([
    { line: { x: M, y: 1.5, w: CW, h: 0, line: { color: SLATE, width: 0.75 } } },
    { placeholder: { options: { name: "kicker", type: "body", x: M, y: 0.36, w: 9, h: 0.3, fontSize: 10, bold: true, color: INK, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.72, w: CW, h: 0.7, fontSize: 28, bold: true, color: INK, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "lede", type: "body", x: M, y: 1.62, w: CW, h: 0.42, fontSize: 14, color: MUTED, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ]),
});
pres.defineSlideMaster(Object.assign({ title: "CONTENT", slideNumber: pageNo }, frame(true)));
pres.defineSlideMaster(Object.assign({ title: "APPENDIX" }, frame(false)));

// ---------- helpers
let uid = 0;
const nm = (s) => `${s} ${++uid}`;
const T = (slide, text, o) => slide.addText(text, Object.assign({ isTextBox: true, margin: 0, color: INK, fontSize: 14, valign: "top", objectName: nm("Text") }, o));
const card = (slide, x, y, w, h, fill) => slide.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: fill || WHITE }, line: { color: fill ? fill : RULE, width: 0.75 }, objectName: nm("Card") });
const caps = (slide, text, x, y, w, color, o) => T(slide, text, Object.assign({ x, y, w, h: 0.28, fontSize: 10, bold: true, color: color || TEAL, charSpacing: 0.5, valign: "middle" }, o));
const hexNo = (slide, n, x, y, s, fill) => {
  slide.addShape(pres.ShapeType.hexagon, { x, y, w: s, h: s * 0.9, fill: { color: fill || TEAL }, line: { color: fill || TEAL, width: 0.5 }, objectName: nm("Hexagon") });
  T(slide, String(n), { x, y, w: s, h: s * 0.9, fontSize: Math.round(s * 30), bold: true, color: WHITE, align: "center", valign: "middle" });
};
const content = (section, kicker, title, lede, layout) => {
  const s = pres.addSlide({ masterName: layout || "CONTENT", sectionTitle: section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  s.addText(lede || " ", { placeholder: "lede" });
  return s;
};
const chartBase = () => ({
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  catAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 12, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  catAxisLineShow: false, valAxisLineShow: false, showValue: true, dataLabelColor: HEX.dk1, dataLabelFontSize: 13, dataLabelFontBold: true,
  dataLabelPosition: "outEnd", showLegend: false, showTitle: false, barDir: "col",
});
const money = '$#,##0;-$#,##0';

// =====================================================================================
// 1  title
pres.addSection({ title: "Opening" });
{
  const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Opening" });
  s.addText("Forecasting Solana\nAgainst Bitcoin", { placeholder: "title" });
  // no subtitle: taken off by hand in powerpoint on 15 december, kept off here so a rebuild matches
  s.addShape(pres.ShapeType.rect, { x: M, y: 4.08, w: 0.6, h: 0.06, fill: { color: TEAL }, line: { color: TEAL, width: 0 }, objectName: nm("Mark") });
  T(s, "Blockchain, Cryptocurrency and Algorithmic Trading", { x: M, y: 5.55, w: 8, h: 0.3, fontSize: 12, color: MUTED });
  T(s, "Ethan Tait   ·   Hank Rugg", { x: M, y: 6.7, w: 6, h: 0.3, fontSize: 11, bold: true, valign: "middle" });
  T(s, "16 December 2026", { x: 8.73, y: 6.7, w: 4, h: 0.3, fontSize: 11, bold: true, align: "right", valign: "middle" });
  // the hex motif: Bitcoin and Solana as two cells of a honeycomb, the question sitting between them
  const hx = (x, y, sz, fill, line) => s.addShape(pres.ShapeType.hexagon, { x, y, w: sz, h: sz * 0.9, fill: { color: fill }, line: { color: line, width: 1.5 }, objectName: nm("Hexagon") });
  hx(9.35, 1.55, 2.3, SLATE, SLATE);
  T(s, "BTC", { x: 9.35, y: 1.55, w: 2.3, h: 2.07, fontSize: 30, bold: true, color: WHITE, align: "center", valign: "middle" });
  hx(10.55, 3.2, 2.3, TEAL, TEAL);
  T(s, "SOL", { x: 10.55, y: 3.2, w: 2.3, h: 2.07, fontSize: 30, bold: true, color: WHITE, align: "center", valign: "middle" });
  hx(8.6, 3.7, 1.25, PAPER, RULE);
  hx(11.35, 0.85, 1.0, PAPER, RULE);
  s.addNotes("Ethan: We are HEX Research, Ethan Tait and Hank Rugg. We built a model that forecasts Solana's next five minutes from one-minute Binance futures data, then tested whether trading it makes money after real costs. I cover the question and the result, Hank covers how it was built and tested, and I close with why the trade fails and how we checked our work.");
}

// 2  the question
{
  const s = pres.addSlide({ masterName: "STATEMENT", sectionTitle: "Opening" });
  s.addShape(pres.ShapeType.rect, { x: W / 2 - 0.3, y: 2.25, w: 0.6, h: 0.06, fill: { color: TEAL }, line: { color: TEAL, width: 0 }, objectName: nm("Mark") });
  T(s, "Can Bitcoin tell us where\nSolana is going next?", { x: 1.2, y: 2.6, w: W - 2.4, h: 2.2, fontSize: 44, bold: true, align: "center", valign: "top" });
  s.addNotes("Ethan: Solana and Bitcoin move together most of the time. That alone is not useful: by the time you see Bitcoin move, Solana has usually moved too. So we ask something narrower: does Bitcoin's recent behaviour say anything about Solana's next move that Solana's own recent behaviour does not? We compare two models that differ only in that. One sees Solana alone, the other also sees Bitcoin. Any gap between them is what Bitcoin adds.");
}

// 3  executive summary
{
  const s = content("Opening", "Executive Summary", "Headline Result on Unseen Data", "Eleven months of new data, 1 December 2025 to 30 October 2026. Model, features and trading rule unchanged.");
  T(s, "The Forecast", { x: 0.9, y: 2.55, w: 5.4, h: 0.5, fontSize: 24, bold: true });
  T(s, "2.1×", { x: 0.9, y: 3.1, w: 5.4, h: 1.6, fontSize: 110, bold: true, color: TEAL, valign: "middle" });
  caps(s, "RANKING ACCURACY AGAINST A SOLANA-ONLY BASELINE", 0.9, 4.85, 5.4, INK, { fontSize: 11 });
  T(s, "Daily IC of 0.061 against 0.029, positive on 87% of days", { x: 0.9, y: 5.2, w: 5.4, h: 0.6, fontSize: 14, color: MUTED });
  s.addShape(pres.ShapeType.line, { x: 6.67, y: 2.6, w: 0, h: 3.3, line: { color: RULE, width: 2 }, objectName: nm("Divider") });
  T(s, "The Trade", { x: 7.25, y: 2.55, w: 5.4, h: 0.5, fontSize: 24, bold: true });
  T(s, "−$16,175", { x: 7.25, y: 3.1, w: 5.5, h: 1.6, fontSize: 84, bold: true, color: RUST, valign: "middle" });
  caps(s, "NET P&L AFTER COSTS ON A $100,000 POSITION CAP", 7.25, 4.85, 5.4, INK, { fontSize: 11 });
  T(s, "$6,727 earned before costs, $22,902 paid in spreads and fees", { x: 7.25, y: 5.2, w: 5.4, h: 0.6, fontSize: 14, color: MUTED });
  s.addNotes("Ethan: Both numbers come from the holdout: December 2025 to October 2026, eleven months of data collected after we fixed the model and the trading rule on 2024. The model and the rule were not changed once we saw it. Left, the forecast. Each day we rank about 1,400 five-minute forecasts, rank what actually happened, and correlate the two rankings. Zero is no skill, one is perfect. The model that sees Bitcoin scores 0.061 on a typical day. The baseline, the same model given only Solana's own recent return and its buy-versus-sell volume, scores 0.029. Bitcoin's information roughly doubles the accuracy, and the score is above zero on 87 percent of days. Right, the trade. When the forecast is unusually high we buy up to $100,000 of Solana futures, hold ten minutes and sell, paying the bid-ask spread and exchange fees. That rule made 468 trades and lost $16,175.");
}

// 4  the idea
pres.addSection({ title: "Idea and Data" });
{
  const s = content("Idea and Data", "1   |   Idea & Data", "What “Relative to Bitcoin” Means", "We forecast the part of Solana's next five minutes that Bitcoin does not already explain");
  card(s, M, 2.3, 7.45, 4.3);
  caps(s, "ILLUSTRATION: ONE MINUTE", 0.85, 2.42, 5, MUTED);
  const base = 5.75, sc = 8.0;        // inches per 1% of return
  const bar = (x, pct, fill, top, bottom) => {
    const h = pct * sc;
    s.addShape(pres.ShapeType.rect, { x, y: base - h, w: 1.25, h, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: nm("Bar") });
    T(s, top, { x: x - 0.45, y: base - h - 0.52, w: 2.15, h: 0.45, fontSize: 22, bold: true, align: "center", valign: "bottom" });
    T(s, bottom, { x: x - 0.55, y: base + 0.1, w: 2.35, h: 0.6, fontSize: 12, color: MUTED, align: "center" });
  };
  bar(1.25, 0.30, SLATE, "+0.30%", "Solana's return");
  T(s, "−", { x: 2.75, y: 4.35, w: 0.7, h: 0.6, fontSize: 32, bold: true, align: "center", valign: "middle" });
  bar(3.7, 0.26, GREY, "+0.26%", "What Bitcoin implies\n(1.3 × Bitcoin's +0.20%)");
  T(s, "=", { x: 5.2, y: 4.35, w: 0.7, h: 0.6, fontSize: 32, bold: true, align: "center", valign: "middle" });
  bar(6.15, 0.04, TEAL, "+0.04%", "Solana relative\nto Bitcoin");
  s.addShape(pres.ShapeType.line, { x: 0.95, y: base, w: 6.75, h: 0, line: { color: SLATE, width: 1 }, objectName: nm("Axis") });
  card(s, 8.35, 2.3, 4.38, 2.55);
  caps(s, "WHY FORECAST THE RELATIVE PART", 8.6, 2.45, 4, TEAL);
  T(s, [
    { text: "Most of Solana's move is the whole crypto market moving.", options: { bullet: true, breakLine: true } },
    { text: "A model can look good just by holding that market.", options: { bullet: true, breakLine: true } },
    { text: "The relative part is where a forecast can add something.", options: { bullet: true } },
  ], { x: 8.6, y: 2.85, w: 3.95, h: 1.9, fontSize: 14, paraSpaceAfter: 6 });
  card(s, 8.35, 5.1, 4.38, 1.5);
  caps(s, "WHO WOULD USE IT", 8.6, 5.25, 4, TEAL);
  T(s, "A trader deciding whether the next few minutes are a good time to buy Solana.", { x: 8.6, y: 5.6, w: 3.95, h: 0.9, fontSize: 14 });
  s.addNotes("Ethan: This is the quantity we forecast. Take a minute where Solana rises 0.30 percent and Bitcoin rises 0.20. Suppose Solana has lately moved 1.3 times as much as Bitcoin. That multiple is its beta. We re-estimate it every minute from the previous seven days of one-minute returns, never using the current minute. Bitcoin then explains 1.3 times 0.20, which is 0.26 percent, and the leftover 0.04 percent is Solana's move relative to Bitcoin. Our target is that leftover summed over the next five minutes, scaled by its recent volatility so quiet and wild days compare. We forecast the leftover because most of Solana's raw move is the whole crypto market moving, which Bitcoin already shows. One consequence matters later: the forecast is about Solana against Bitcoin, but the trade we test buys Solana alone.");
}

// 5  test design
{
  const s = content("Idea and Data", "1   |   Idea & Data", "How It Was Tested", "The model and the trading rule were chosen on 2024, then run unchanged on eleven months of new data");
  const y = 2.4, h = 0.85, w1 = CW * 12 / 34, w2 = CW * 11 / 34;
  s.addShape(pres.ShapeType.rect, { x: M, y, w: w1, h, fill: { color: MINT }, line: { color: MINT, width: 0 }, objectName: nm("Period") });
  T(s, [{ text: "2024  ·  DEVELOPMENT", options: { bold: true, breakLine: true } }, { text: "model and rule chosen here", options: {} }], { x: M + 0.2, y, w: w1 - 0.3, h, fontSize: 12, valign: "middle" });
  s.addShape(pres.ShapeType.rect, { x: M + w1, y, w: w2, h, fill: { color: PAPER }, line: { color: RULE, width: 0.75 }, objectName: nm("Period") });
  T(s, [{ text: "JAN – NOV 2025", options: { bold: true, breakLine: true } }, { text: "not used as a test", options: {} }], { x: M + w1 + 0.2, y, w: w2 - 0.3, h, fontSize: 12, color: MUTED, valign: "middle" });
  s.addShape(pres.ShapeType.rect, { x: M + w1 + w2, y, w: w2, h, fill: { color: TEAL }, line: { color: TEAL, width: 0 }, objectName: nm("Period") });
  T(s, [{ text: "DEC 2025 – OCT 2026  ·  HOLDOUT", options: { bold: true, breakLine: true } }, { text: "new data, nothing retuned", options: {} }], { x: M + w1 + w2 + 0.2, y, w: w2 - 0.3, h, fontSize: 12, color: WHITE, valign: "middle" });
  const cw = (CW - 3 * 0.3) / 4;
  [["Data", "Binance Solana and Bitcoin perpetual futures. One-minute bars: quotes, trades, order book."],
   ["Model", "Seven features, linear. Refit every week using only the previous 60 days."],
   ["Costs", "Buy at the ask, sell at the bid, 5 bps fee on every fill, one-minute delay."],
   ["Scale", "Up to $100,000 per trade, one position at a time, long Solana only."]].forEach(([head, body], i) => {
    const x = M + i * (cw + 0.3);
    card(s, x, 3.6, cw, 2.3);
    hexNo(s, i + 1, x + 0.25, 3.82, 0.5);
    T(s, head, { x: x + 0.9, y: 3.82, w: cw - 1.1, h: 0.45, fontSize: 18, bold: true, valign: "middle" });
    T(s, body, { x: x + 0.25, y: 4.5, w: cw - 0.5, h: 1.3, fontSize: 15 });
  });
  T(s, "January to November 2025 sits between the two samples. Its last three months only warm up the holdout model; no results from it are reported.", { x: M, y: 6.15, w: CW, h: 0.35, fontSize: 11, color: MUTED });
  s.addNotes("Hank: The test design is what makes the result trustworthy. Everything was chosen on 2024: the features, the model settings and the trading rule. We then ran exactly that, unchanged, on a new archive from December 2025 to October 2026. The model is linear, refit every week on the previous sixty days only. Costs are real: we buy at the ask, sell at the bid, pay five basis points on every fill, and act one minute late.");
}

// 6  features
pres.addSection({ title: "The Forecast" });
{
  const s = content("The Forecast", "2   |   The Forecast", "Seven Features, Two Ideas", "A linear model on seven inputs, against a baseline that sees only Solana's own momentum and trading flow");
  const cw = (CW - 3 * 0.3) / 4, ch = 1.95;
  const cells = [
    ["BITCOIN", "BTC momentum", "Has Bitcoin just sped up or slowed down?", TEAL],
    ["SOLANA VS BITCOIN", "15-minute gap", "How far Solana has drifted from the path Bitcoin implies.", TEAL],
    ["SOLANA VS BITCOIN", "60-minute gap", "The same drift, measured over the last hour.", TEAL],
    ["SOLANA VS BITCOIN", "Relative flow", "Buying pressure in Solana beyond that in Bitcoin.", TEAL],
    ["BITCOIN", "BTC volatility", "How turbulent the market is right now.", TEAL],
    ["SOLANA  ·  BASELINE", "SOL momentum", "Solana's own last few minutes.", RUST],
    ["SOLANA  ·  BASELINE", "SOL trading flow", "Net buying or selling in Solana.", RUST],
  ];
  cells.forEach(([tag, name, body, col], i) => {
    const x = M + (i % 4) * (cw + 0.3), y = 2.3 + Math.floor(i / 4) * (ch + 0.3);
    card(s, x, y, cw, ch);
    caps(s, tag, x + 0.22, y + 0.15, cw - 0.4, col);
    T(s, name, { x: x + 0.22, y: y + 0.47, w: cw - 0.4, h: 0.4, fontSize: 17, bold: true, valign: "middle" });
    T(s, body, { x: x + 0.22, y: y + 0.95, w: cw - 0.42, h: 0.95, fontSize: 14, color: MUTED });
  });
  const x = M + 3 * (cw + 0.3), y = 2.3 + ch + 0.3;
  card(s, x, y, cw, ch, TEAL);
  caps(s, "WHY THESE SEVEN", x + 0.22, y + 0.15, cw - 0.4, WHITE);
  T(s, [{ text: "Delayed adjustment: ", options: { bold: true } }, { text: "news can reach Bitcoin first.", options: { breakLine: true } },
        { text: "Price pressure: ", options: { bold: true } }, { text: "one-sided trading pushes Solana off course, then fades.", options: {} }],
    { x: x + 0.22, y: y + 0.5, w: cw - 0.42, h: 1.4, fontSize: 13, color: WHITE, paraSpaceAfter: 6 });
  s.addNotes("Hank: The model uses seven inputs built on two ideas. The first is delayed adjustment: news may show up in Bitcoin before Solana has fully reacted, so we include Bitcoin's momentum and volatility. The second is price pressure: heavy one-sided trading can push Solana away from its usual relationship with Bitcoin, and that push tends to fade. The gaps and relative flow measure it. The two cards marked baseline are the comparison model: Solana's own momentum and flow, nothing from Bitcoin.");
}

// 7  forecast result
{
  const s = content("The Forecast", "2   |   The Forecast", "The Forecast Holds on Unseen Data", "Daily ranking accuracy (IC) of the seven-feature model against the Solana-only baseline");
  card(s, M, 2.3, 7.6, 4.3);
  s.addChart(pres.ChartType.bar, [
    { name: "Solana-only baseline", labels: ["2024 development", "Holdout, Dec 2025 – Oct 2026"], values: [0.0229, 0.0294] },
    { name: "Seven-feature model", labels: ["2024 development", "Holdout, Dec 2025 – Oct 2026"], values: [0.0524, 0.0614] },
  ], Object.assign(chartBase(), { x: M + 0.2, y: 2.45, w: 7.2, h: 4.0, chartColors: [HEX.accent6, HEX.accent1], dataLabelFormatCode: "0.000",
    showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: HEX.dk1, barGapWidthPct: 70, valAxisMinVal: 0, valAxisMaxVal: 0.075, objectName: nm("Chart"), altText: "Median daily IC: baseline 0.023 and model 0.052 in 2024; baseline 0.029 and model 0.061 on the holdout" }));
  caps(s, "HOLDOUT  ·  DEC 2025 – OCT 2026", 8.5, 2.4, 4.2, TEAL);
  T(s, "+0.031", { x: 8.5, y: 2.7, w: 4.2, h: 1.1, fontSize: 66, bold: true, color: TEAL, valign: "middle" });
  caps(s, "DAILY IC GAINED OVER THE BASELINE", 8.5, 3.85, 4.2, INK, { fontSize: 11 });
  T(s, "95% interval 0.025 to 0.042: the gain is not an accident of the sample.", { x: 8.5, y: 4.2, w: 4.2, h: 0.7, fontSize: 14, color: MUTED });
  T(s, "87%", { x: 8.5, y: 5.0, w: 1.7, h: 0.8, fontSize: 40, bold: true, valign: "middle" });
  T(s, "of holdout days the model ranks outcomes in the right direction", { x: 10.2, y: 5.05, w: 2.5, h: 0.8, fontSize: 13, color: MUTED, valign: "middle" });
  T(s, "IC is the rank correlation between forecast and outcome within a day; we report the median day. It measures ordering, not how often a trade wins.", { x: 8.5, y: 6.0, w: 4.2, h: 0.6, fontSize: 10, color: MUTED });
  s.addNotes("Hank: This is the forecast result. IC is the rank correlation, inside each day, between what we forecast and what happened. In 2024 the baseline scores 0.023 and our model 0.052. On the holdout the gap is just as wide: 0.029 against 0.061. The daily gain is 0.031 with a confidence interval from 0.025 to 0.042, and the model is right-way-round on 87 percent of days. These are small numbers, which is normal at five minutes, but they are stable and they did not fade on new data.");
}

// 8  the rule
pres.addSection({ title: "The Trade" });
{
  const s = content("The Trade", "3   |   The Trade", "Turning the Forecast into a Trade", "Buy Solana when the forecast is unusually strong, hold for ten minutes, sell");
  const cw = 2.72, gap = (CW - 4 * cw) / 3;
  [["Score", "Compare the forecast with its own spread over the past week. Act only above 3."],
   ["Enter", "One minute later, buy Solana at the ask. Size grows with the score, up to $100,000."],
   ["Hold", "Ten minutes. One position at a time, checked every five minutes."],
   ["Exit", "Sell at the bid. Pay 5 bps on each fill, plus the spread."]].forEach(([head, body], i) => {
    const x = M + i * (cw + gap);
    card(s, x, 2.35, cw, 2.55);
    hexNo(s, i + 1, x + 0.25, 2.58, 0.5);
    T(s, head, { x: x + 0.9, y: 2.58, w: cw - 1.1, h: 0.45, fontSize: 18, bold: true, valign: "middle" });
    T(s, body, { x: x + 0.25, y: 3.3, w: cw - 0.5, h: 1.5, fontSize: 14 });
    if (i < 3) s.addShape(pres.ShapeType.rightArrow, { x: x + cw + gap / 2 - 0.14, y: 3.5, w: 0.28, h: 0.26, fill: { color: GREY }, line: { color: GREY, width: 0 }, objectName: nm("Arrow") });
  });
  card(s, M, 5.2, CW, 1.35);
  caps(s, "THE MISMATCH TO WATCH", 0.85, 5.33, 4, RUST);
  T(s, "The forecast is about Solana relative to Bitcoin. The position is plain long Solana, with no Bitcoin hedge: Solana can beat Bitcoin and still fall.", { x: 0.85, y: 5.68, w: CW - 0.5, h: 0.8, fontSize: 14 });
  s.addNotes("Hank: To ask whether the forecast is worth money we need a trading rule, and we kept it simple. We compare the forecast with its own recent range and act only when it is more than three times its usual size. One minute later we buy Solana at the ask, up to a hundred thousand dollars. We hold ten minutes and sell at the bid, paying fees both ways. Notice the mismatch at the bottom: the forecast is relative to Bitcoin, but the position is plain long Solana. That matters later.");
}

// 9  2024
{
  const s = content("The Trade", "3   |   The Trade", "2024: $14,357 of Profit, All of It from Five Trades", "Development year, after spreads and fees, on a $100,000 position cap");
  card(s, M, 2.3, 7.6, 4.3);
  s.addChart(pres.ChartType.bar, [{ name: "Net P&L", labels: ["All 234 trades", "Five best trades", "Other 229 trades"], values: [14357, 19913, -5556] }],
    Object.assign(chartBase(), { x: M + 0.2, y: 2.45, w: 7.2, h: 4.0, chartColors: [HEX.accent5, HEX.accent1, HEX.accent2], dataLabelFormatCode: money,
      barGapWidthPct: 90, valAxisMinVal: -9000, valAxisMaxVal: 23000, objectName: nm("Chart"), altText: "2024 net profit: all trades $14,357; the five best trades $19,913; the other 229 trades lose $5,556" }));
  caps(s, "2024  ·  CHOSEN ON THIS YEAR", 8.5, 2.4, 4.2, TEAL);
  T(s, "1.14", { x: 8.5, y: 2.7, w: 4.2, h: 1.0, fontSize: 60, bold: true, valign: "middle" });
  caps(s, "ANNUALIZED SHARPE RATIO", 8.5, 3.75, 4.2, INK, { fontSize: 11 });
  T(s, [
    { text: "Profitable in both halves of the year.", options: { bullet: true, breakLine: true } },
    { text: "Yet without the five best trades the year loses $5,556.", options: { bullet: true, breakLine: true } },
    { text: "Average day +$39, with a 95% interval from −$25 to +$141: a profit is not established.", options: { bullet: true } },
  ], { x: 8.5, y: 4.2, w: 4.2, h: 2.3, fontSize: 14, paraSpaceAfter: 8 });
  s.addNotes("Hank: In 2024, the year we designed on, the rule looks good. It makes about fourteen thousand dollars with a Sharpe ratio above one, and it is profitable in both halves of the year. But look at where the money comes from. Five trades out of 234 make almost twenty thousand dollars. The other 229 trades together lose money. And the confidence interval on the average day includes zero. So even before the holdout, this was a result to be suspicious of.");
}

// 10  holdout
{
  const s = content("The Trade", "3   |   The Trade", "On Unseen Data the Forecast Works and the Trade Loses", "Top: cumulative P&L after costs. Bottom: the forecast's accuracy over the same months.");
  card(s, M, 2.3, 7.6, 4.3);
  s.addImage({ path: FIG, x: M + 0.8, y: 2.38, w: 6.0, h: 6.0 * 1050 / 1500, altText: "Holdout: cumulative net P&L falls to minus $16,175 for the model and minus $29,453 for the baseline, while the model's 30-day median daily IC stays between 0.03 and 0.09", objectName: nm("Figure") });
  caps(s, "HOLDOUT  ·  334 DAYS  ·  468 TRADES", 8.5, 2.4, 4.2, RUST);
  T(s, "−$16,175", { x: 8.5, y: 2.7, w: 4.3, h: 1.0, fontSize: 54, bold: true, color: RUST, valign: "middle" });
  caps(s, "NET P&L AFTER COSTS", 8.5, 3.75, 4.2, INK, { fontSize: 11 });
  const row = (y, k, v) => { T(s, k, { x: 8.5, y, w: 2.5, h: 0.4, fontSize: 14, color: MUTED, valign: "middle" }); T(s, v, { x: 10.9, y, w: 1.8, h: 0.4, fontSize: 16, bold: true, align: "right", valign: "middle" });
    s.addShape(pres.ShapeType.line, { x: 8.5, y: y + 0.44, w: 4.2, h: 0, line: { color: RULE, width: 0.75 }, objectName: nm("Row rule") }); };
  row(4.25, "Sharpe ratio", "−2.87");
  row(4.75, "Largest drawdown", "$16,629");
  row(5.25, "Baseline's net P&L", "−$29,453");
  T(s, "Average day −$48, with a 95% interval from −$82 to −$11: the loss is not noise.", { x: 8.5, y: 5.85, w: 4.2, h: 0.7, fontSize: 13, color: MUTED });
  s.addNotes("Hank: This is the most important picture in the deck. The top panel is cumulative profit on the holdout. It falls all year and ends at minus sixteen thousand dollars. The bottom panel is the forecast's accuracy over exactly the same months. It stays well above the baseline and above zero the whole time. So the forecast did not break. The trade built on it did. The interval on the average day is entirely below zero, so this is a real loss, not bad luck.");
}

// 11  why
{
  const s = content("The Trade", "3   |   The Trade", "Why: The Trade Pays Three Times What It Earns", "Holdout, 468 trades. What the positions earned before costs, and what it cost to trade them.");
  card(s, M, 2.3, 7.6, 4.3);
  s.addChart(pres.ChartType.bar, [{ name: "USD", labels: ["Earned before costs", "Bid-ask spreads", "Exchange fees", "Net result"], values: [6727, -2317, -20585, -16175] }],
    Object.assign(chartBase(), { x: M + 0.2, y: 2.45, w: 7.2, h: 4.0, chartColors: [HEX.accent1, BLUSH, HEX.accent2, HEX.dk1], dataLabelFormatCode: money,
      barGapWidthPct: 70, valAxisMinVal: -25000, valAxisMaxVal: 11000, objectName: nm("Chart"), altText: "Holdout: $6,727 earned before costs, $2,317 of spreads, $20,585 of fees, net loss $16,175" }));
  T(s, "3 bps", { x: 8.5, y: 2.4, w: 4.2, h: 0.85, fontSize: 50, bold: true, color: TEAL, valign: "middle" });
  caps(s, "EARNED PER ROUND TRIP, BEFORE COSTS", 8.5, 3.28, 4.2, INK, { fontSize: 11 });
  T(s, "11 bps", { x: 8.5, y: 3.75, w: 4.2, h: 0.85, fontSize: 50, bold: true, color: RUST, valign: "middle" });
  caps(s, "PAID PER ROUND TRIP IN SPREAD AND FEES", 8.5, 4.63, 4.2, INK, { fontSize: 11 });
  T(s, [
    { text: "A five-minute edge is real but small.", options: { bullet: true, breakLine: true } },
    { text: "The position is unhedged: Solana can beat Bitcoin and still fall.", options: { bullet: true } },
  ], { x: 8.5, y: 5.15, w: 4.2, h: 1.4, fontSize: 14, paraSpaceAfter: 6 });
  s.addNotes("Ethan: Hank showed the trade losing while the forecast kept working. This is why, in dollars. Measured at mid prices, halfway between the best bid and ask, the 468 positions gained $6,727, so the price did rise after we bought. Then two costs. We buy at the ask and sell at the bid, which cost $2,317. And Binance charges a taker fee, the fee on orders that execute immediately, of 5 basis points, 0.05 percent, on the value of every fill, entry and exit: $20,585. Net, a loss of $16,175. Per trade, positions averaged about $44,000, so the gain is 3 basis points of the position and the cost is 11: ten in fees for the two fills and one in spread. There is a second leak. The forecast says Solana will beat Bitcoin, but the position is Solana alone. If both fall and Solana falls less, the forecast is right and the trade still loses.");
}

// 12  fee tiers
{
  const tiers = N.fee_tiers;
  const s = content("The Trade", "3   |   The Trade", "No Binance Fee Tier Turns It Profitable", "The same 468 holdout trades, repriced at each taker-fee tier. Spreads unchanged.");
  card(s, M, 2.3, 8.2, 4.3);
  s.addChart(pres.ChartType.bar, [{ name: "Net P&L", labels: tiers.map((t) => t.label), values: tiers.map((t) => t.net) }],
    Object.assign(chartBase(), { x: M + 0.15, y: 2.45, w: 7.9, h: 4.05, chartColors: tiers.map((t) => (t.kind === "typical" ? HEX.accent2 : t.kind === "none" ? HEX.accent3 : BLUSH)),
      dataLabelFormatCode: money, dataLabelFontSize: 11, catAxisLabelFontSize: 10, barGapWidthPct: 45, valAxisMinVal: -19500, valAxisMaxVal: 7500, objectName: nm("Chart"),
      altText: "Holdout net P&L by Binance taker-fee tier: every tier from Regular (5 bps) down to VIP 9 (1.7 bps) is negative; only zero fees is positive" }));
  caps(s, "THE TIER WE WOULD PAY", 9.1, 2.4, 3.6, RUST);
  T(s, "Regular, 5 bps a side", { x: 9.1, y: 2.72, w: 3.63, h: 0.45, fontSize: 20, bold: true, valign: "middle" });
  T(s, "The rule trades about $3.7M a month, below any VIP threshold.", { x: 9.1, y: 3.22, w: 3.63, h: 0.75, fontSize: 14, color: MUTED });
  T(s, "1.1 bps", { x: 9.1, y: 4.1, w: 3.63, h: 0.85, fontSize: 50, bold: true, color: TEAL, valign: "middle" });
  caps(s, "BREAK-EVEN TAKER FEE PER SIDE", 9.1, 4.98, 3.6, INK, { fontSize: 11 });
  T(s, "Binance's lowest published taker tier is 1.7 bps.", { x: 9.1, y: 5.3, w: 3.63, h: 0.6, fontSize: 14, color: MUTED });
  T(s, "Tiers: Binance USD-M futures schedule, taker fee per side. Fees scale with traded value, so each bar is the same trades at a different fee.", { x: 9.1, y: 5.95, w: 3.63, h: 0.65, fontSize: 10, color: MUTED });
  s.addNotes("Ethan: Would a cheaper fee tier fix it? Binance lowers the taker fee as your 30-day trading volume grows, and takes 10 percent off if you pay fees in its BNB token. A fee is a fixed fraction of the value traded, so we can reprice the same 468 trades exactly at each tier, leaving the spread cost unchanged. The dark bar is the regular tier, 5 basis points, and it is the one we would pay: the rule trades about $3.7 million a month, below the volume the first discount tier requires. Every tier still loses. With no fees at all it keeps $4,410, the gain minus the spread. Divide that by the $41 million traded and the break-even fee is 1.1 basis points a fill. The cheapest tier on the chart charges 1.7.");
}

// 13  robustness
pres.addSection({ title: "Conclusion" });
{
  const R = N.robust;
  const s = content("Conclusion", "4   |   Robustness & Conclusion", "We Pushed Harder and the Answer Did Not Change", "Extra tests on 2023 and 2024: three coins, a Bitcoin hedge, and horizons from five minutes to two hours");
  const cw = (CW - 0.3) / 2, ch = 1.85;
  [["THE SIGNAL IS SIMPLE", R.simple], ["IT IS ONE-SIDED", R.onesided], ["A HEDGED TRADE STILL LOSES", R.hedged], ["CHECKED INDEPENDENTLY", R.checked]].forEach(([head, body], i) => {
    const x = M + (i % 2) * (cw + 0.3), y = 2.3 + Math.floor(i / 2) * (ch + 0.25);
    card(s, x, y, cw, ch);
    hexNo(s, i + 1, x + 0.25, y + 0.22, 0.5);
    caps(s, head, x + 0.95, y + 0.3, cw - 1.2, TEAL, { fontSize: 11 });
    T(s, body, { x: x + 0.25, y: y + 0.85, w: cw - 0.5, h: 1.05, fontSize: 14 });
  });
  T(s, "Exploratory and in sample. No holdout was opened for these tests, so they support the main result rather than extend it.", { x: M, y: 6.42, w: CW, h: 0.3, fontSize: 11, color: MUTED });
  s.addNotes("Ethan: Before accepting that answer we tried to break it, on 2023 and 2024 only, so nothing here touches the holdout. We added two coins, XRP and Dogecoin; a hedged trade that shorts Bitcoin against each coin in proportion to its beta; and horizons of 15 minutes, one hour and two hours. Four findings. One, the signal is simple: at one hour a single input, how far the coin has drifted from the path Bitcoin implies over the last hour, forecasts as well as all seven. Two, it is one-sided: coins that fall behind Bitcoin recover 6 to 13 basis points over the next hour; coins that run ahead do not give it back. Three, the hedged trade earns 5 to 8 basis points per round trip and costs about 22, because it trades two instruments in and out. Four, we checked ourselves. Rerunning the paper's 2024 results from raw files on a second machine reproduced all 120 numbers. A code audit found no use of future data and one flaw: our accuracy measure reads slightly high. Corrected, on 2024 the model beats the baseline 1.9 times, not 2.3.");
}

// 14  final thoughts
{
  const s = content("Conclusion", "4   |   Robustness & Conclusion", "Final Thoughts", " ");
  caps(s, "THE QUESTION", M, 2.35, 3.6, TEAL, { fontSize: 11 });
  T(s, "Can Bitcoin tell us where Solana is going next?", { x: M, y: 2.75, w: 3.55, h: 2.2, fontSize: 26, bold: true });
  s.addShape(pres.ShapeType.line, { x: 4.5, y: 2.35, w: 0, h: 4.2, line: { color: RULE, width: 2 }, objectName: nm("Divider") });
  caps(s, "OUR ANSWER", 4.85, 2.35, 4, TEAL, { fontSize: 11 });
  T(s, "Yes for the forecast. No for the trade.", { x: 4.85, y: 2.7, w: 7.9, h: 0.6, fontSize: 26, bold: true, valign: "middle" });
  [["The forecast holds on unseen data", "Ranking accuracy is about twice the baseline's: daily IC 0.061 against 0.029."],
   ["The trade loses $16,175 after costs", "$6,727 earned, $22,902 paid. No fee tier fixes it."],
   // the implication, not a result: the 3 bps is the holdout gross on these trades, with no execution benchmark behind it
   ["Who could still use it", "A desk already buying Solana pays these fees anyway. Entry timing earned about 3 bps a trade before costs. Untested as an execution rule."]].forEach(([a, b], i) => {
    const y = 3.5 + i * 1.03;
    hexNo(s, i + 1, 4.85, y + 0.05, 0.5);
    T(s, a, { x: 5.55, y, w: 3.75, h: 0.36, fontSize: 15, bold: true, valign: "middle" });
    T(s, b, { x: 5.55, y: y + 0.38, w: 3.75, h: 0.62, fontSize: 12, color: MUTED });
  });
  // the closing plot, drawn to scale by hand so both labels stay on one line
  card(s, 9.55, 3.45, 3.18, 3.15);
  caps(s, "NET P&L AFTER COSTS", 9.72, 3.53, 2.8, MUTED);
  const zero = 5.02, k = 0.95 / 16175;   // inches per dollar
  s.addShape(pres.ShapeType.rect, { x: 10.0, y: zero - 14357 * k, w: 0.95, h: 14357 * k, fill: { color: TEAL }, line: { color: TEAL, width: 0 }, objectName: nm("Bar") });
  s.addShape(pres.ShapeType.rect, { x: 11.3, y: zero, w: 0.95, h: 16175 * k, fill: { color: RUST }, line: { color: RUST, width: 0 }, objectName: nm("Bar") });
  s.addShape(pres.ShapeType.line, { x: 9.8, y: zero, w: 2.68, h: 0, line: { color: SLATE, width: 0.75 }, objectName: nm("Axis") });
  T(s, "+$14,357", { x: 9.7, y: zero - 14357 * k - 0.3, w: 1.55, h: 0.28, fontSize: 13, bold: true, align: "center", valign: "bottom" });
  T(s, "−$16,175", { x: 11.0, y: zero + 16175 * k + 0.03, w: 1.55, h: 0.28, fontSize: 13, bold: true, align: "center" });
  T(s, "2024", { x: 9.7, y: zero + 0.05, w: 1.55, h: 0.26, fontSize: 11, color: MUTED, align: "center" });
  T(s, "Holdout", { x: 11.0, y: zero - 0.3, w: 1.55, h: 0.26, fontSize: 11, color: MUTED, align: "center", valign: "bottom" });
  s.addNotes("Ethan: So, can Bitcoin tell us where Solana is going next? Yes for the forecast, no for the trade. One: Bitcoin's information doubles the ranking accuracy of a Solana-only model, 0.061 against 0.029, on eleven months we never tuned on. Two: trading it with market orders loses $16,175, because each trade earns 3 basis points and pays 11, and no fee tier closes that gap. Three: who could still use it. A desk already buying Solana pays the fees with or without our forecast, so only the timing matters to it. On our trades, buying when the forecast was high was worth about 3 basis points. That average has no error bar yet and is untested as an execution rule, so it is a lead, not a result. Next we would train the model on what the trade actually earns, Solana's own ten-minute move net of costs, and test it on new data. Thank you. We are happy to take questions.");
}

// =====================================================================================
// appendix (unnumbered)
pres.addSection({ title: "Appendix" });
const tcell = (t, o) => ({ text: t, options: Object.assign({ fontSize: 12, color: INK, valign: "middle", margin: [0.05, 0.1, 0.05, 0.1] }, o) });
const thead = (t, o) => tcell(t, Object.assign({ bold: true, fill: { color: MINT } }, o));
const tbl = (s, rows, x, y, w, colW) => s.addTable(rows, { x, y, w, colW, border: { type: "solid", color: HEX.accent4, pt: 0.75 }, fill: { color: WHITE }, autoPage: false, objectName: nm("Table") });
{
  const s = content("Appendix", "Appendix   |   A1", "Feature Definitions", "Every input uses only information available at the forecast time", "APPENDIX");
  const rows = [[thead("Feature"), thead("Built from"), thead("Reads as")]].concat([
    ["BTC momentum", "Fast minus slow average of Bitcoin's one-minute returns (spans 3 and 15)", "Bitcoin speeding up or slowing down"],
    ["15-minute gap", "Sum of Solana's Bitcoin-adjusted returns over the last 15 minutes", "Solana ahead of or behind Bitcoin, short term"],
    ["60-minute gap", "The same sum over the last 60 minutes", "The same, over an hour"],
    ["SOL momentum  (baseline)", "Average of Solana's one-minute returns (span 3)", "Solana's own latest move"],
    ["SOL trading flow  (baseline)", "(Buy volume − sell volume) ÷ total volume, smoothed (span 5)", "Net buying pressure in Solana"],
    ["Relative flow", "Solana's flow minus Bitcoin's flow", "Pressure specific to Solana"],
    ["BTC volatility", "Log of Bitcoin's recent return volatility", "How turbulent the market is"],
  ].map((r) => [tcell(r[0], { bold: true }), tcell(r[1]), tcell(r[2])]));
  tbl(s, rows, M, 2.3, CW, [3.0, 5.6, 3.53]);
  T(s, "Target: the sum of the next five one-minute Bitcoin-adjusted Solana returns, divided by recent volatility. Bitcoin sensitivity (beta) is a seven-day rolling estimate, lagged one minute.", { x: M, y: 6.2, w: CW, h: 0.5, fontSize: 11, color: MUTED });
}
{
  const s = content("Appendix", "Appendix   |   A2", "Sensitivity: Entry Threshold and Extra Slippage", "Lower thresholds trade more and earn less; extra slippage only deepens the holdout loss", "APPENDIX");
  caps(s, "ENTRY THRESHOLD  ·  2024", M, 2.3, 5, TEAL);
  tbl(s, [[thead("Act above"), thead("3.0 (chosen)", { align: "right" }), thead("2.5", { align: "right" }), thead("2.0", { align: "right" })],
    [tcell("Trades", { bold: true }), tcell("234", { align: "right" }), tcell("555", { align: "right" }), tcell("1,301", { align: "right" })],
    [tcell("Net P&L", { bold: true }), tcell("$14,357", { align: "right" }), tcell("$3,983", { align: "right" }), tcell("−$19,580", { align: "right" })],
    [tcell("Largest drawdown", { bold: true }), tcell("$8,195", { align: "right" }), tcell("$9,963", { align: "right" }), tcell("$21,327", { align: "right" })],
    [tcell("Net without five best trades", { bold: true }), tcell("−$5,556", { align: "right" }), tcell("−$15,929", { align: "right" }), tcell("−$39,366", { align: "right" })]],
    M, 2.65, 6.0, [2.7, 1.2, 1.0, 1.1]);
  caps(s, "EXTRA SLIPPAGE PER FILL", 7.1, 2.3, 5, TEAL);
  tbl(s, [[thead("Added cost"), thead("2024 net P&L", { align: "right" }), thead("Holdout net P&L", { align: "right" })],
    [tcell("None", { bold: true }), tcell("$14,357", { align: "right" }), tcell("−$16,175", { align: "right" })],
    [tcell("0.5 bps", { bold: true }), tcell("$13,425", { align: "right" }), tcell("−$18,234", { align: "right" })],
    [tcell("2 bps", { bold: true }), tcell("$10,630", { align: "right" }), tcell("−$24,409", { align: "right" })]],
    7.1, 2.65, 5.63, [1.6, 1.9, 2.13]);
  T(s, "Threshold: the forecast score a signal must exceed before a trade is taken. Scores between a lower threshold and 3 use one-third of the maximum size.", { x: M, y: 6.2, w: CW, h: 0.5, fontSize: 11, color: MUTED });
}
{
  const R = N.robust;
  const s = content("Appendix", "Appendix   |   A3", "Robustness Detail: Five Checks on Each Feature", "Three coins hedged with Bitcoin, one-hour horizon. 2023 used to choose, 2024 to check.", "APPENDIX");
  const rows = [[thead("Feature"), thead("Economic reason"), thead("Accuracy 2023", { align: "right" }), thead("Accuracy 2024", { align: "right" }), thead("Adds to the others?"), thead("Verdict")]]
    .concat(R.checks.map((r) => [tcell(r[0], { bold: true }), tcell(r[1]), tcell(r[2], { align: "right" }), tcell(r[3], { align: "right" }), tcell(r[4]), tcell(r[5], { bold: true, color: r[5] === "Keep" ? TEAL : RUST })]));
  tbl(s, rows, M, 2.3, CW, [2.0, 3.9, 1.45, 1.45, 2.03, 1.3]);
  T(s, R.checks_note, { x: M, y: 6.2, w: CW, h: 0.55, fontSize: 11, color: MUTED });
}
{
  const R = N.robust;
  const s = content("Appendix", "Appendix   |   A4", "A Caution on the Accuracy Measure", "What an independent code audit found, and why it does not change the headline", "APPENDIX");
  const cw = (CW - 2 * 0.3) / 3;
  [["WHAT IS WRONG WITH IT", "A daily rank IC subtracts each day's own averages. For a feature built from past returns, scored against future returns, that alone produces a small positive number even when there is nothing to forecast."],
   ["HOW BIG IT IS", R.bias],
   ["WHAT WE DID", R.did]].forEach(([head, body], i) => {
    const x = M + i * (cw + 0.3);
    card(s, x, 2.3, cw, 3.3);
    caps(s, head, x + 0.25, 2.45, cw - 0.5, TEAL, { fontSize: 11 });
    T(s, body, { x: x + 0.25, y: 2.9, w: cw - 0.5, h: 2.6, fontSize: 15 });
  });
  T(s, "Also confirmed: no look-ahead in any feature, fit window or payoff. A separate refit from the raw course files reproduces the 2024 headline exactly (0.0524, positive on 81.3% of days).", { x: M, y: 5.85, w: CW, h: 0.5, fontSize: 11, color: MUTED });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
