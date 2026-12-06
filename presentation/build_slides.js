// Build presentation/Sining_Chen_Final_Presentation.pptx (5-minute talk, 7 slides, speaker notes = script).
// Usage: NODE_PATH=<folder with pptxgenjs> node presentation/build_slides.js <path to pptx skill>/scripts/apply_theme.js
// Numbers come from research/results.md, research/eval_allotment_verified.md and research/eval_handcheck.md (data to 18 Nov 2026).
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.argv[2]);

const THEME = {
  name: "HK IPO Cornerstone",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2430", lt1: "FFFFFF", dk2: "0E3B43", lt2: "EEF3F2",
    accent1: "0F7B6C", accent2: "C8553D", accent3: "8A9BA8", accent4: "E0A43A",
    accent5: "2F6690", accent6: "5B6C78", hlink: "0F7B6C", folHlink: "5B6C78",
  },
};
const HEX = THEME.colors; // hex-only options (chart colours, grid lines)
const OUT = path.join(__dirname, "Sining_Chen_Final_Presentation.pptx");
const FIG = (f) => path.join(__dirname, "..", "figures", f);

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Sining Chen";
pres.title = "Do star cornerstone line-ups still protect Hong Kong IPOs?";
const C = pres.SchemeColor;
const W = 13.333, M = 0.6;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "Title dark",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 1.3, w: 8.6, h: 2.2, fontSize: 44, bold: true,
      color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 3.7, w: 8.2, h: 1.0, fontSize: 20,
      color: "CFE3DF", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Title only",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.9, fontSize: 36,
      bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Sining Chen  ·  CPSC 1710 final project", options: { x: M, y: 7.0, w: 6, h: 0.3, fontSize: 10,
      color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: W - M - 0.5, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
});
pres.defineSlideMaster({
  title: "Closing dark",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.9, fontSize: 36,
      bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: W - M - 0.5, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: "CFE3DF", align: "right" },
});

// ---------------------------------------------------------------- helpers
function circle(slide, x, y, d, label, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: C.accent1 }, line: { color: C.accent1 },
    objectName: name });
  slide.addText(label, { x, y, w: d, h: d, fontSize: 18, bold: true, color: C.background1, align: "center",
    valign: "middle", margin: 0, isTextBox: true, objectName: name + " label" });
}
function stat(slide, x, y, w, big, small, color, name) {
  slide.addText(big, { x, y, w, h: 1.0, fontSize: 60, bold: true, color, fontFace: THEME.headFontFace, margin: 0,
    valign: "bottom", isTextBox: true, objectName: name });
  slide.addText(small, { x, y: y + 1.05, w, h: 0.75, fontSize: 15, color: C.text1, margin: 0, valign: "top",
    isTextBox: true, objectName: name + " caption" });
}
function card(slide, x, y, w, h, fill, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill },
    line: { color: fill }, objectName: name });
}
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  dataLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.accent6, valAxisLabelColor: HEX.accent6, titleColor: HEX.dk1,
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, titleFontSize: 14, dataLabelFontSize: 13,
  valGridLine: { color: "E3E8EA", size: 0.75 }, catGridLine: { style: "none" }, catAxisMajorTickMark: "none",
  valAxisMajorTickMark: "none" };

// ---------------------------------------------------------------- 1. title
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "Title dark", sectionTitle: "Opening" });
s.addText("Do star cornerstone line-ups still protect Hong Kong IPOs?", { placeholder: "title" });
s.addText("Using LLMs to turn 372 HKEX filings into a dataset, and what it shows about the six-month lock-up",
  { placeholder: "body" });
s.addText("Sining Chen  ·  CPSC 1710 / MGT 695  ·  December 2026", { x: M, y: 4.9, w: 8, h: 0.4, fontSize: 14,
  color: "CFE3DF", margin: 0, isTextBox: true, objectName: "Byline" });
[["372", "Main Board IPOs, 2023–2026"], ["658", "PDF documents read by LLMs"], ["~$20", "total API cost"]]
  .forEach(([big, small], i) => {
    const x = 9.7, y = 1.2 + i * 1.75;
    s.addText(big, { x, y, w: 3.0, h: 0.9, fontSize: 48, bold: true, color: C.background1, fontFace: THEME.headFontFace,
      margin: 0, valign: "bottom", isTextBox: true, objectName: `Title stat ${i + 1}` });
    s.addText(small, { x, y: y + 0.9, w: 3.0, h: 0.5, fontSize: 14, color: "CFE3DF", margin: 0, valign: "top",
      isTextBox: true, objectName: `Title stat ${i + 1} caption` });
  });
s.addNotes(`[~30 s] Hi everyone, I'm Sining. Before Yale I worked in private equity and investment banking, and after graduation I'll be in Hong Kong investment banking. So I picked a question from that world: when a Hong Kong IPO is marketed with a line-up of famous "cornerstone" investors, does that line-up actually protect the stock? To answer it I used LLMs to read 658 HKEX documents for 372 IPOs, for about 20 dollars of API cost.`);

// ---------------------------------------------------------------- 2. background
pres.addSection({ title: "Question" });
s = pres.addSlide({ masterName: "Title only", sectionTitle: "Question" });
s.addText("Cornerstones commit early and unlock at 6 months", { placeholder: "title" });
const steps = [
  ["1", "Before the IPO", "Cornerstones agree to buy a fixed allocation at the offer price. Their names are used in marketing."],
  ["2", "Six-month lock-up", "They cannot sell. The stock trades with a big block of shares frozen."],
  ["3", "Release", "They are free to sell. Does the price fall, and when?"],
];
steps.forEach(([n, head, body], i) => {
  const y = 1.55 + i * 1.6;
  circle(s, M, y, 0.7, n, `Step ${n}`);
  s.addText(head, { x: M + 0.95, y: y - 0.05, w: 6.0, h: 0.45, fontSize: 20, bold: true, color: C.text2, margin: 0,
    isTextBox: true, objectName: `Step ${n} head` });
  s.addText(body, { x: M + 0.95, y: y + 0.42, w: 6.0, h: 0.8, fontSize: 16, color: C.text1, margin: 0, valign: "top",
    isTextBox: true, objectName: `Step ${n} body` });
});
card(s, 8.0, 1.55, 4.73, 4.6, C.background2, "Data problem card");
s.addText("The data problem", { x: 8.3, y: 1.8, w: 4.2, h: 0.45, fontSize: 20, bold: true, color: C.text2, margin: 0,
  isTextBox: true, objectName: "Data problem head" });
s.addText([
  { text: "Terms sit in PDF announcements with inconsistent tables", options: { bullet: true, breakLine: true } },
  { text: "Capital IQ misses about 68 A+H listings and mixes cornerstones with other placees", options: { bullet: true, breakLine: true } },
  { text: "No open dataset with exact release dates", options: { bullet: true } },
], { x: 8.3, y: 2.4, w: 4.2, h: 2.6, fontSize: 16, color: C.text1, paraSpaceAfter: 10, margin: 0, valign: "top",
  isTextBox: true, objectName: "Data problem list" });
s.addText("So I built the dataset myself, with AI.", { x: 8.3, y: 5.25, w: 4.2, h: 0.6, fontSize: 16, italic: true,
  bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "Data problem takeaway" });
s.addNotes(`[~40 s] Quick background. Cornerstone investors sign up before the IPO to buy a fixed block of shares at the offer price, and their names are a big part of the marketing. In return they accept a six-month lock-up. When it ends, they can sell. My question is whether prices fall at that release, and in which deals. The problem is that the details are buried in PDF announcements, and even Capital IQ is incomplete: it misses about 68 A+H listings and mixes cornerstones with other placees. So I had to build the dataset myself.`);

// ---------------------------------------------------------------- 3. pipeline
pres.addSection({ title: "Method" });
s = pres.addSlide({ masterName: "Title only", sectionTitle: "Method" });
s.addText("An LLM pipeline turns PDFs into a dataset", { placeholder: "title" });
const flow = [
  ["1", "Collect", "372 allotment announcements + 286 prospectus chapters from HKEXnews"],
  ["2", "Extract", "LLM with a strict JSON schema; a page reference on every row"],
  ["3", "Evaluate", "Gold set, 4 models, blind human labels for investor types"],
  ["4", "Analyse", "Prices and volume around each extracted release date"],
];
flow.forEach(([n, head, body], i) => {
  const x = M + i * 3.07;
  circle(s, x, 1.45, 0.6, n, `Flow ${n}`);
  s.addText(head, { x: x + 0.75, y: 1.5, w: 2.1, h: 0.5, fontSize: 20, bold: true, color: C.text2, margin: 0,
    isTextBox: true, objectName: `Flow ${n} head` });
  s.addText(body, { x, y: 2.2, w: 2.8, h: 1.0, fontSize: 14, color: C.text1, margin: 0, valign: "top",
    isTextBox: true, objectName: `Flow ${n} body` });
});
s.addText("Example: IPO 00600, page 6 of the allotment announcement", { x: M, y: 3.45, w: 9, h: 0.4, fontSize: 16,
  bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Example head" });
card(s, M, 3.95, 5.6, 2.45, C.background2, "Input card");
s.addText("What the model reads (PDF text, table scrambled)", { x: M + 0.25, y: 4.05, w: 5.2, h: 0.35, fontSize: 12,
  color: C.accent6, margin: 0, isTextBox: true, objectName: "Input caption" });
s.addText("WILL semiconductor Limited\n(“OmniVision HK”) Note 2 and Note 3\n9,678,300\n9.22%\n1.65%\nYes",
  { x: M + 0.25, y: 4.45, w: 5.2, h: 2.1, fontSize: 14, fontFace: "Courier New", color: C.text1, margin: 0,
    valign: "top", isTextBox: true, objectName: "Input text" });
s.addShape(pres.shapes.RIGHT_ARROW, { x: 6.35, y: 4.93, w: 0.6, h: 0.5, fill: { color: C.accent1 },
  line: { color: C.accent1 }, objectName: "Arrow" });
card(s, 7.13, 3.95, 5.6, 2.45, C.background2, "Output card");
s.addText("What it returns (validated JSON)", { x: 7.38, y: 4.05, w: 5.2, h: 0.35, fontSize: 12, color: C.accent6,
  margin: 0, isTextBox: true, objectName: "Output caption" });
s.addText('name: "WILL semiconductor Limited"\nshares_allocated: 9678300\npct_of_offer_shares: 9.22\nexisting_shareholder: true\nlockup_end_date: "2026-08-09"\nsource_page: 6',
  { x: 7.38, y: 4.45, w: 5.2, h: 2.1, fontSize: 14, fontFace: "Courier New", color: C.text1, margin: 0,
    valign: "top", isTextBox: true, objectName: "Output text" });
s.addNotes(`[~40 s] Here is the pipeline. I collect every allotment announcement and the cornerstone chapter of each prospectus from HKEXnews. An LLM reads each one under a strict JSON schema: every field is defined, it must return null instead of guessing, and every row carries a page number so errors can be traced back to the PDF. On the left is what the model actually sees: the table comes out scrambled, one cell per line. On the right is what it returns.`);

// ---------------------------------------------------------------- 4. model choice
s = pres.addSlide({ masterName: "Title only", sectionTitle: "Method" });
s.addText("Small models for facts, large models for judgement", { placeholder: "title" });
s.addText("Facts: 20-IPO gold set", { x: M, y: 1.4, w: 6, h: 0.45, fontSize: 20, bold: true, color: C.text2,
  margin: 0, isTextBox: true, objectName: "Facts head" });
const hdr = { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 14 };
const rows = [
  [{ text: "Model", options: hdr }, { text: "Cornerstone fields", options: hdr }, { text: "Waiver recall", options: hdr },
    { text: "Cost / doc", options: hdr }],
  ["Opus 5.5", "100%", "99%", "$0.123"],
  ["Gemini 3.5 Flash", "100%", "97%", "$0.067"],
  [{ text: "Haiku 5.5 (used)", options: { bold: true } }, { text: "100%", options: { bold: true } },
    { text: "87%", options: { bold: true } }, { text: "$0.0035", options: { bold: true } }],
  ["DeepSeek V4 Flash", "100%", "93%", "$0.0021"],
];
s.addTable(rows, { x: M, y: 1.95, w: 6.0, colW: [2.1, 1.5, 1.2, 1.2], fontSize: 14, color: C.text1,
  border: { type: "solid", pt: 0.75, color: "D5DDE0" }, rowH: 0.42, valign: "middle", objectName: "Model table" });
s.addText("Haiku matches Opus on the facts at 1/35 of the cost.", { x: M, y: 4.25, w: 6, h: 0.5, fontSize: 16,
  italic: true, bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "Facts takeaway" });
s.addText("Gold labels drafted by AI, then checked by hand against all 20 PDFs: 1 correction in 402 fields. On 15 more IPOs checked by hand, Haiku got every deal field and cornerstone fact right.",
  { x: M, y: 4.85, w: 6, h: 0.8, fontSize: 12, color: C.accent6, margin: 0, isTextBox: true,
    objectName: "Gold caveat" });
s.addChart(pres.charts.BAR, [{ name: "Agreement", labels: ["Haiku alone", "Cascade", "Opus alone"],
  values: [0.75, 0.91, 0.94] }], {
  x: 7.1, y: 1.35, w: 5.6, h: 3.9, barDir: "col", chartColors: [HEX.accent3, HEX.accent1, HEX.dk2],
  showTitle: true, title: "Investor type: agreement with 67 blind human labels", showValue: true,
  dataLabelPosition: "outEnd", dataLabelFormatCode: "0%", valAxisLabelFormatCode: "0%", valAxisMinVal: 0,
  valAxisMaxVal: 1, valAxisMajorUnit: 0.25, showLegend: false, barGapWidthPct: 60, ...chartText,
  objectName: "Type accuracy chart",
});
s.addText("Cascade: Haiku reads every chapter; Opus re-reads only the chapters where Haiku answers \"unclear\". 91% for about a quarter less than Opus alone ($0.057 vs $0.074 per chapter): the chapters Haiku finds hard are also the longest.",
  { x: 7.1, y: 5.35, w: 5.6, h: 1.1, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true,
    objectName: "Cascade note" });
s.addNotes(`[~45 s] I compared four models on a 20-IPO gold set. For table facts like names, share counts and lock-up dates, all four are essentially perfect, so the small model, Haiku, does the job at one thirty-fifth of the cost. The gold labels were drafted by AI, so I checked all 20 against the PDFs myself and found one correction in about 400 fields. On 15 more IPOs I checked Haiku's output directly: every deal field and cornerstone fact was right, and its only weak spot is the category of waiver allottees. Judgement is different. For investor type, I labelled 67 investors myself without seeing the models' answers. Haiku agrees with me 75% of the time, Opus 94%. Most of Haiku's misses are "unclear" answers, so I built a cascade: Haiku first, and Opus re-reads only the unclear chapters. That gets 91%, but it saves only about a quarter of the cost, because the chapters Haiku finds hard are also the longest ones.`);

// ---------------------------------------------------------------- 5. release drop
pres.addSection({ title: "Findings" });
s = pres.addSlide({ masterName: "Title only", sectionTitle: "Findings" });
s.addText("Prices fall into the release, beyond normal drift", { placeholder: "title" });
const car = { "-20": -0.57, "-19": -0.88, "-18": -1.22, "-17": -1.26, "-16": -1.12, "-15": -1.67, "-14": -1.55,
  "-13": -1.48, "-12": -1.82, "-11": -2.66, "-10": -3.74, "-9": -3.25, "-8": -3.78, "-7": -3.96, "-6": -4.54,
  "-5": -5.65, "-4": -5.55, "-3": -5.59, "-2": -6.6, "-1": -6.71, "0": -8.74, "1": -8.81, "2": -8.65, "3": -8.92,
  "4": -9.16, "5": -9.47, "6": -9.54, "7": -10.46, "8": -10.55, "9": -10.63, "10": -10.46, "11": -10.57,
  "12": -10.12, "13": -10.04, "14": -10.01, "15": -10.32, "16": -10.17, "17": -10.27, "18": -10.97, "19": -11.71,
  "20": -12.45 };
const days = Object.keys(car).map(Number).sort((a, b) => a - b);
s.addChart(pres.charts.LINE, [{ name: "Cumulative abnormal return", labels: days.map((d) => (d > 0 ? `+${d}` : `${d}`)),
  values: days.map((d) => car[String(d)] / 100) }], {
  x: M, y: 1.35, w: 7.4, h: 5.3, chartColors: [HEX.accent2], lineSize: 2.5, lineDataSymbol: "none",
  showTitle: true, title: "Stock return minus Hang Seng, days around the release (day 0)",
  valAxisLabelFormatCode: "0%", catAxisLabelFrequency: 5, showLegend: false, ...chartText,
  objectName: "CAR path chart",
});
stat(s, 8.5, 1.45, 4.2, "−7.8%", "at the release (days −10 to +10, 215 IPOs)", C.accent2, "Release stat");
stat(s, 8.5, 3.5, 4.2, "−2%", "same window at 4 or 8 months after listing, when nothing unlocks", C.accent3,
  "Placebo stat");
s.addText("Holds with winsorizing, a beta adjustment and a clean sample.", { x: 8.5, y: 5.6, w: 4.2, h: 0.8,
  fontSize: 14, italic: true, color: C.accent6, margin: 0, valign: "top", isTextBox: true, objectName: "Robustness note" });
s.addNotes(`[~40 s] First finding. Measured against the Hang Seng, prices slide into the release and keep falling: minus 7.8% over the three weeks around it, across 215 IPOs. Newly listed stocks often drift down anyway, so I ran the same window at four and eight months after listing, when nothing unlocks. There the drop is only about 2%. So roughly 6 points are specific to the release. It holds when I trim outliers, adjust for beta, or drop data-quality problems.`);

// ---------------------------------------------------------------- 6. paper gain + volume
s = pres.addSlide({ masterName: "Title only", sectionTitle: "Findings" });
s.addText("The drop comes when cornerstones sit on a gain", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "Drop beyond normal drift", labels: ["Below offer price", "0 to +50%", "Above +50%"],
  values: [-0.012, -0.046, -0.142] }], {
  x: M, y: 1.35, w: 7.0, h: 4.6, barDir: "col", chartColors: [HEX.accent2], showValue: true,
  dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0%", valAxisLabelFormatCode: "0%", valAxisMaxVal: 0,
  valAxisMinVal: -0.16, valAxisMajorUnit: 0.04, showTitle: true,
  title: "Drop beyond the stock's own drift, by gain since the IPO", showLegend: false,
  barGapWidthPct: 70, ...chartText, objectName: "Paper gain chart",
});
s.addText("Cornerstones buy at the offer price, so the run-up is their paper gain.", { x: M, y: 6.05, w: 7.0, h: 0.5,
  fontSize: 14, italic: true, color: C.accent6, margin: 0, isTextBox: true, objectName: "Paper gain note" });
s.addText("Trading volume on release day", { x: 8.2, y: 1.45, w: 4.5, h: 0.45, fontSize: 20, bold: true,
  color: C.text2, margin: 0, isTextBox: true, objectName: "Volume head" });
stat(s, 8.2, 2.0, 2.2, "2.5×", "normal volume when cornerstones are in the money", C.accent2, "Volume in money");
stat(s, 10.5, 2.0, 2.2, "1.4×", "when they are under water", C.accent3, "Volume under water");
card(s, 8.2, 4.35, 4.5, 1.45, C.background2, "Interpretation card");
s.addText("Consistent with profit-taking at the release. It is an association, not proof of cause: the run-up effect is significant only after removing each stock's drift.",
  { x: 8.45, y: 4.5, w: 4.0, h: 1.2, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true,
    objectName: "Interpretation" });
s.addNotes(`[~35 s] Second finding: who gets hurt. Cornerstones buy at the offer price, so the stock's rise is their paper gain. When they are under water, the drop beyond normal drift is about 1%. Above a 50% gain, it is 14%. Volume tells the same story: on release day, trading jumps to 2.5 times normal when cornerstones are in the money, versus 1.4 times when they are not. That looks like profit-taking, though it is an association, not proof of cause.`);

// ---------------------------------------------------------------- 7. pruning + learning
pres.addSection({ title: "Close" });
s = pres.addSlide({ masterName: "Closing dark", sectionTitle: "Close" });
s.addText("What I pruned, and what I learned", { placeholder: "title" });
const cols = [
  ["Pruned", [
    "Stake size: looked important, but it was general drift",
    "Investor type: too noisy to explain prices",
    "The 2025 reform: first-day pops rose (median 1.5% → 13.4%), release drop unchanged (−7.6% vs −8.1%)",
  ]],
  ["Learned", [
    "AI is the measuring instrument, so evaluating it is the real work",
    "Route by difficulty, but the hard cases are also the expensive ones",
    "Checking 35 filings by hand was slow, and it is where the trust comes from",
  ]],
  ["Next", [
    "Tighten the waiver-category rule, Haiku's one weak spot",
    "Tranche-level release dates",
    "Open repo with code and data (no licensed data)",
  ]],
];
cols.forEach(([head, items], i) => {
  const x = M + i * 4.1;
  card(s, x, 1.5, 3.85, 4.1, "164B55", `${head} card`);
  s.addText(head, { x: x + 0.3, y: 1.7, w: 3.3, h: 0.5, fontSize: 22, bold: true, color: C.background1, margin: 0,
    isTextBox: true, objectName: `${head} head` });
  s.addText(items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })),
    { x: x + 0.3, y: 2.35, w: 3.3, h: 3.1, fontSize: 15, color: "E6F0EE", paraSpaceAfter: 12, margin: 0,
      valign: "top", isTextBox: true, objectName: `${head} list` });
});
s.addText("Thank you. Questions?", { x: M, y: 6.0, w: W - 2 * M, h: 0.6, fontSize: 24, bold: true,
  color: C.background1, fontFace: THEME.headFontFace, margin: 0, isTextBox: true, objectName: "Thanks" });
s.addNotes(`[~60 s, personal] To close, what I cut and what I learned. The size of the cornerstone stake looked important at first, but it was just general drift, and investor type was too noisy to explain prices. The 2025 reform made first-day pops much bigger, but the release drop did not change. What I learned: here, AI is the measuring instrument, so the real work is measuring the instrument. I had never built a gold set or checked labels by hand before, and that slow part is where the trust comes from. Next I'll tighten the one rule the hand check showed Haiku gets wrong, and publish the code. Thank you, happy to take questions.`);

pres.writeFile({ fileName: OUT }).then(async () => {
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
});
