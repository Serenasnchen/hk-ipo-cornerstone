// Build presentation/Sining_Chen_Final_Presentation_v2.pptx: dark, technical redesign of the 5-minute talk.
// Same 7-slide story and speaker notes as v1 (build_slides.js), with Sining's edits to v1 carried over.
// Usage: NODE_PATH=<folder with pptxgenjs, react, react-dom, react-icons, sharp, qrcode> \
//        node presentation/build_slides_v2.js <path to pptx skill>/scripts/apply_theme.js
// Numbers come from research/results.md, research/eval_allotment_verified.md and research/eval_handcheck.md (data to 18 Nov 2026).
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const QRCode = require("qrcode");
const lu = require("react-icons/lu");
const { applyTheme } = require(process.argv[2]);

const OUT = path.join(__dirname, "Sining_Chen_Final_Presentation_v2.pptx");
const REPO = "github.com/Serenasnchen/hk-ipo-cornerstone";

const THEME = {
  name: "HK IPO Cornerstone Dark",
  headFontFace: "Segoe UI Semibold",
  bodyFontFace: "Segoe UI",
  colors: {
    dk1: "0B1020", lt1: "F1F5F9", dk2: "121A2D", lt2: "94A3B8",
    accent1: "2DD4BF", accent2: "FF5D5D", accent3: "FBBF24", accent4: "60A5FA",
    accent5: "C4B5FD", accent6: "24314A", hlink: "2DD4BF", folHlink: "C4B5FD",
  },
};
const HEX = { ...THEME.colors, grid: "1E293B", slate: "64748B", code: "E2E8F0", panel: "0E1526" };
const MONO = "Consolas";
const W = 13.333, M = 0.6;

// ---------------------------------------------------------------- assets
function svgToPng(svg, w, h) {
  return sharp(Buffer.from(svg)).resize(w, h).png().toBuffer();
}
async function background(glow) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">
    <defs>
      <pattern id="g" width="48" height="48" patternUnits="userSpaceOnUse">
        <path d="M48 0H0V48" fill="none" stroke="#FFFFFF" stroke-opacity="0.04" stroke-width="1"/>
      </pattern>
      <radialGradient id="r1" cx="92%" cy="-5%" r="${glow ? 70 : 55}%">
        <stop offset="0" stop-color="#2DD4BF" stop-opacity="${glow ? 0.22 : 0.12}"/>
        <stop offset="1" stop-color="#2DD4BF" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="r2" cx="0%" cy="110%" r="60%">
        <stop offset="0" stop-color="#FF5D5D" stop-opacity="${glow ? 0.12 : 0.05}"/>
        <stop offset="1" stop-color="#FF5D5D" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <rect width="1920" height="1080" fill="#0B1020"/>
    <rect width="1920" height="1080" fill="url(#g)"/>
    <rect width="1920" height="1080" fill="url(#r1)"/>
    <rect width="1920" height="1080" fill="url(#r2)"/>
  </svg>`;
  return "image/png;base64," + (await svgToPng(svg, 1920, 1080)).toString("base64");
}
async function icon(name, color, size = 256) {
  const comp = lu[name];
  if (!comp) throw new Error(`icon ${name} not found`);
  let svg = ReactDOMServer.renderToStaticMarkup(React.createElement(comp, { size, color: `#${color}` }));
  svg = svg.replace(/currentColor/g, `#${color}`);
  if (!svg.includes("xmlns=")) svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"');
  return "image/png;base64," + (await svgToPng(svg, size, size)).toString("base64");
}
async function qr(text) {
  const buf = await QRCode.toBuffer(text, { margin: 1, width: 600, color: { dark: "#0B1020", light: "#FFFFFF" } });
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const BG = await background(false);
  const BG_TITLE = await background(true);
  const I = {};
  for (const [k, n, c] of [
    ["pdf", "LuFileText", HEX.accent3], ["db", "LuDatabase", HEX.accent3], ["cal", "LuCalendarX", HEX.accent3],
    ["dl", "LuDownload", HEX.accent1], ["cpu", "LuCpu", HEX.accent1], ["check", "LuShieldCheck", HEX.accent1],
    ["chart", "LuChartLine", HEX.accent1], ["lock", "LuLock", HEX.accent1], ["open", "LuLockOpen", "FFFFFF"],
    ["cut", "LuScissors", HEX.accent2], ["bulb", "LuLightbulb", HEX.accent3], ["next", "LuRocket", HEX.accent1],
    ["gh", "LuGithub", HEX.lt1], ["info", "LuInfo", HEX.lt2],
  ]) I[k] = await icon(n, c);
  const QR = await qr("https://" + REPO);

  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.author = "Sining Chen";
  pres.title = "Do star cornerstone line-ups still protect Hong Kong IPOs?";
  const C = pres.SchemeColor;

  // -------------------------------------------------------------- layouts
  pres.defineSlideMaster({
    title: "Title",
    background: { data: BG_TITLE },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: M, y: 1.45, w: 7.1, h: 2.15, fontSize: 42,
        color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "Content",
    background: { data: BG },
    margin: [0.5, 0.6, 0.6, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.72, w: W - 2 * M, h: 0.75, fontSize: 34,
        color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { text: { text: REPO, options: { x: M, y: 7.0, w: 6, h: 0.3, fontSize: 10, fontFace: MONO,
        color: C.background2, margin: 0 } } },
    ],
    slideNumber: { x: W - M - 0.5, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, fontFace: MONO, color: C.background2,
      align: "right" },
  });

  // -------------------------------------------------------------- helpers
  const eyebrow = (s, text) => s.addText(text, { x: M, y: 0.42, w: 9, h: 0.3, fontSize: 12, fontFace: MONO,
    color: C.accent1, charSpacing: 2, margin: 0, isTextBox: true, objectName: "Eyebrow" });
  const label = (s, text, o) => s.addText(text, { fontSize: 11, fontFace: MONO, color: C.background2, charSpacing: 1,
    margin: 0, isTextBox: true, ...o });
  const card = (s, o, name) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { rectRadius: 0.08,
    fill: { color: C.text2 }, line: { color: C.accent6, width: 0.75 }, objectName: name, ...o });
  const dot = (s, x, y, d, color, name) => s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d,
    fill: { color }, line: { type: "none" }, objectName: name });
  const iconCircle = (s, img, x, y, d, ring, name) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: C.text1 }, line: { color: ring, width: 1.25 },
      objectName: name + " circle" });
    s.addImage({ data: img, x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, altText: name });
  };
  const arrow = (s, x, y, w, color) => s.addShape(pres.shapes.LINE, { x, y, w, h: 0,
    line: { color, width: 1.5, endArrowType: "triangle" }, objectName: "Arrow" });
  const chartText = { catAxisLabelColor: HEX.lt2, valAxisLabelColor: HEX.lt2, catAxisLabelFontFace: "+mn-lt",
    valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, dataLabelColor: HEX.lt1,
    dataLabelFontFace: "+mn-lt", dataLabelFontSize: 12, showLegend: false, catGridLine: { style: "none" },
    plotArea: { fill: { color: HEX.dk1, transparency: 100 } }, chartArea: { fill: { color: HEX.dk1, transparency: 100 } } };

  // ============================================================== 1. Title
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "Title", sectionTitle: "Opening" });
  s.addText("HKEX FILINGS  ·  LLM EXTRACTION  ·  EVENT STUDY", { x: M, y: 1.0, w: 7.2, h: 0.3, fontSize: 13,
    fontFace: MONO, color: C.accent1, charSpacing: 2, margin: 0, isTextBox: true, objectName: "Eyebrow" });
  s.addText("Do star cornerstone line‑ups still protect Hong Kong IPOs?", { placeholder: "title" });
  s.addText("Using LLMs to turn 372 HKEX filings into a dataset, and what it shows about the six-month lock-up",
    { x: M, y: 3.75, w: 6.9, h: 0.8, fontSize: 17, color: C.background2, margin: 0, valign: "top", isTextBox: true,
      objectName: "Subtitle" });
  s.addText([
    { text: "Sining Chen", options: { fontSize: 16, bold: true, color: C.background1, breakLine: true } },
    { text: "December 2026", options: { fontSize: 13, color: C.background2 } },
  ], { x: M, y: 4.6, w: 5, h: 0.65, margin: 0, valign: "top", isTextBox: true, objectName: "Author" });

  // terminal window
  const tx = 7.95, ty = 1.2, tw = 4.78, th = 2.85;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: tx, y: ty, w: tw, h: th, rectRadius: 0.1, fill: { color: HEX.panel },
    line: { color: C.accent6, width: 1 }, shadow: { type: "outer", color: "000000", opacity: 0.45, blur: 18,
      offset: 6, angle: 90 }, objectName: "Terminal window" });
  dot(s, tx + 0.22, ty + 0.18, 0.13, "FF5F57", "Window dot red");
  dot(s, tx + 0.42, ty + 0.18, 0.13, "FEBC2E", "Window dot amber");
  dot(s, tx + 0.62, ty + 0.18, 0.13, "28C840", "Window dot green");
  s.addText("terminal — hk-ipo-cornerstone", { x: tx + 0.9, y: ty + 0.1, w: tw - 1.1, h: 0.28, fontSize: 10,
    fontFace: MONO, color: C.background2, margin: 0, isTextBox: true, objectName: "Terminal title" });
  s.addShape(pres.shapes.LINE, { x: tx, y: ty + 0.5, w: tw, h: 0, line: { color: C.accent6, width: 0.75 },
    objectName: "Terminal header rule" });
  const t = (text, color, last) => ({ text, options: { color, breakLine: !last } });
  s.addText([
    { text: "$ ", options: { color: C.accent1 } }, t("python src/extract_llm.py openrouter \\", HEX.code),
    t("    --task allotment \\", HEX.accent4),
    t("    --model anthropic/claude-haiku-5.5", HEX.accent4),
    t(" ", HEX.code),
    { text: "✓ ", options: { color: C.accent1 } }, t("372 allotment announcements", HEX.lt2),
    { text: "✓ ", options: { color: C.accent1 } }, t("286 prospectus chapters", HEX.lt2),
    { text: "✓ ", options: { color: C.accent1 } }, t("a page reference on every row", HEX.lt2),
    { text: "✓ ", options: { color: C.accent1 } }, t("full run: ~US$2.2", HEX.accent3, true),
  ], { x: tx + 0.25, y: ty + 0.68, w: tw - 0.4, h: th - 0.85, fontSize: 13, fontFace: MONO, valign: "top", margin: 0,
    lineSpacingMultiple: 1.15, isTextBox: true, objectName: "Terminal text" });

  // stat tiles
  [["372", ["MAIN BOARD IPOs", "2023–2026"]], ["658", ["PDF DOCUMENTS", "READ BY LLMs"]], ["~$20", ["TOTAL API COST"]]]
    .forEach(([n, l], i) => {
      const x = M + i * (3.84 + 0.3);
      card(s, { x, y: 5.6, w: 3.84, h: 1.15 }, `Stat card ${n}`);
      s.addText(n, { x: x + 0.3, y: 5.68, w: 1.6, h: 0.95, fontSize: 36, fontFace: "Segoe UI Semibold",
        color: i === 2 ? C.accent3 : C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: `Stat ${n}` });
      s.addText(l.map((t, j) => ({ text: t, options: { breakLine: j < l.length - 1 } })), { x: x + 1.85, y: 5.68,
        w: 1.85, h: 0.95, fontSize: 11, fontFace: MONO, color: C.background2,
        valign: "middle", margin: 0, isTextBox: true, objectName: `Stat label ${n}` });
    });
  s.addNotes(`[~30 s] Hi everyone, I'm Sining. Before Yale I worked in private equity and investment banking, and after graduation I'll be in Hong Kong investment banking. So I picked a question from that world: when a Hong Kong IPO is marketed with a line-up of famous "cornerstone" investors, does that line-up actually protect the stock? To answer it I used LLMs to read 658 HKEX documents for 372 IPOs, for about 20 dollars of API cost.`);

  // ============================================================== 2. The question
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Opening" });
  eyebrow(s, "01 · THE QUESTION");
  s.addText("Cornerstones commit early and unlock at 6 months", { placeholder: "title" });
  // timeline
  const ax0 = 1.25, ax1 = 9.55, ay = 2.95;
  s.addShape(pres.shapes.LINE, { x: 0.9, y: ay, w: ax1 - 0.9, h: 0, line: { color: "334155", width: 2 },
    objectName: "Timeline axis" });
  s.addShape(pres.shapes.LINE, { x: ax1, y: ay, w: 12.5 - ax1, h: 0, line: { color: C.accent2, width: 2,
    dashType: "dash", endArrowType: "triangle" }, objectName: "Timeline after release" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: ax0, y: ay - 0.25, w: ax1 - ax0, h: 0.5, rectRadius: 0.25,
    fill: { color: C.accent1, transparency: 84 }, line: { color: C.accent1, width: 1 }, objectName: "Lock-up bar" });
  s.addImage({ data: I.lock, x: 3.55, y: ay - 0.14, w: 0.28, h: 0.28, altText: "Lock" });
  s.addText("6-month lock-up · cornerstones cannot sell", { x: 3.92, y: ay - 0.2, w: 4.6, h: 0.4, fontSize: 13,
    fontFace: MONO, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Lock-up label" });
  dot(s, ax0 - 0.22, ay - 0.22, 0.44, C.accent1, "IPO marker");
  s.addShape(pres.shapes.OVAL, { x: ax1 - 0.3, y: ay - 0.3, w: 0.6, h: 0.6, fill: { color: C.accent2 },
    line: { color: C.text1, width: 2 }, objectName: "Release marker" });
  s.addImage({ data: I.open, x: ax1 - 0.15, y: ay - 0.15, w: 0.3, h: 0.3, altText: "Unlocked" });
  label(s, "DAY 0 · IPO", { x: M, y: 2.05, w: 3.0, h: 0.3, color: C.accent1, fontSize: 12 });
  label(s, "MONTH 6 · RELEASE", { x: 8.75, y: 2.05, w: 3.2, h: 0.3, color: C.accent2, fontSize: 12 });
  s.addText("Cornerstones buy a fixed block at the offer price. Their names are used in marketing.",
    { x: M, y: 3.4, w: 4.3, h: 0.75, fontSize: 14, color: C.background1, valign: "top", margin: 0, isTextBox: true,
      objectName: "IPO text" });
  s.addText("Free to sell. Does the price fall, and in which deals?", { x: 8.75, y: 3.4, w: 3.98, h: 0.75,
    fontSize: 14, color: C.background1, valign: "top", margin: 0, isTextBox: true, objectName: "Release text" });
  // data problem
  label(s, "THE DATA PROBLEM", { x: M, y: 4.4, w: 4, h: 0.3, color: C.accent3, fontSize: 12 });
  [[I.pdf, "Terms sit in PDF announcements with inconsistent tables"],
    [I.db, "Capital IQ misses about 68 A+H listings and mixes cornerstones with other placees"],
    [I.cal, "No open dataset with exact release dates"]].forEach(([img, text], i) => {
    const x = M + i * (3.84 + 0.3);
    card(s, { x, y: 4.8, w: 3.84, h: 1.4 }, `Problem card ${i + 1}`);
    iconCircle(s, img, x + 0.25, 5.05, 0.6, C.accent3, `Problem icon ${i + 1}`);
    s.addText(text, { x: x + 1.05, y: 4.95, w: 2.6, h: 1.1, fontSize: 14, color: C.background1, valign: "middle",
      margin: 0, isTextBox: true, objectName: `Problem text ${i + 1}` });
  });
  s.addText("→  So I built the dataset myself, with AI.", { x: M, y: 6.38, w: 8, h: 0.42, fontSize: 18, italic: true,
    color: C.accent1, margin: 0, isTextBox: true, objectName: "Conclusion" });
  s.addNotes(`[~40 s] Quick background. Cornerstone investors sign up before the IPO to buy a fixed block of shares at the offer price, and their names are a big part of the marketing. In return they accept a six-month lock-up. When it ends, they can sell. My question is whether prices fall at that release, and in which deals. The problem is that the details are buried in PDF announcements, and even Capital IQ is incomplete: it misses about 68 A+H listings and mixes cornerstones with other placees. So I had to build the dataset myself.`);

  // ============================================================== 3. Pipeline
  pres.addSection({ title: "Method" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Method" });
  eyebrow(s, "02 · THE PIPELINE");
  s.addText("An LLM pipeline turns PDFs into a dataset", { placeholder: "title" });
  const steps = [
    [I.dl, "01 COLLECT", "372 allotment announcements + 286 prospectus chapters from HKEXnews"],
    [I.cpu, "02 EXTRACT", "LLM with a strict JSON schema; a page reference on every row"],
    [I.check, "03 EVALUATE", "Gold set, 4 models, blind human labels for investor types"],
    [I.chart, "04 ANALYSE", "Prices and volume around each extracted release date"],
  ];
  steps.forEach(([img, head, text], i) => {
    const x = M + i * 3.15;
    iconCircle(s, img, x, 1.68, 0.62, C.accent1, `Step ${i + 1}`);
    s.addText(head, { x: x + 0.78, y: 1.82, w: 1.9, h: 0.32, fontSize: 13, fontFace: MONO, bold: true,
      color: C.accent1, margin: 0, isTextBox: true, objectName: `Step ${i + 1} label` });
    s.addText(text, { x, y: 2.45, w: 2.65, h: 0.85, fontSize: 14, color: C.background1, valign: "top", margin: 0,
      isTextBox: true, objectName: `Step ${i + 1} text` });
    if (i < 3) arrow(s, x + 2.72, 1.99, 0.36, "475569");
  });
  // code panels
  label(s, "INPUT · PDF TEXT LAYER (TABLE SCRAMBLED)", { x: M, y: 3.5, w: 5.3, h: 0.3, color: C.accent3 });
  label(s, "OUTPUT · VALIDATED JSON", { x: 7.4, y: 3.5, w: 5.3, h: 0.3, color: C.accent1 });
  const panel = (x, w, file, name) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 3.85, w, h: 2.85, rectRadius: 0.08, fill: { color: HEX.panel },
      line: { color: C.accent6, width: 1 }, objectName: name });
    dot(s, x + 0.2, 4.0, 0.11, "FF5F57", name + " dot 1");
    dot(s, x + 0.37, 4.0, 0.11, "FEBC2E", name + " dot 2");
    dot(s, x + 0.54, 4.0, 0.11, "28C840", name + " dot 3");
    s.addText(file, { x: x + 0.8, y: 3.93, w: w - 1.0, h: 0.25, fontSize: 10, fontFace: MONO, color: C.background2,
      margin: 0, isTextBox: true, objectName: name + " file name" });
    s.addShape(pres.shapes.LINE, { x, y: 4.3, w, h: 0, line: { color: C.accent6, width: 0.75 },
      objectName: name + " header rule" });
  };
  panel(M, 5.3, "allotment_00600.pdf  ·  page 6", "Input panel");
  panel(7.4, 5.33, "data/extract/allotment/…/00600.json", "Output panel");
  const plain = ["WILL semiconductor Limited", "(“OmniVision HK”) Note 2 and Note 3", "9,678,300", "9.22%", "1.65%", "Yes"];
  s.addText(plain.map((l, i) => ({ text: l, options: { breakLine: i < plain.length - 1 } })), { x: M + 0.3, y: 4.45,
    w: 4.8, h: 2.1, fontSize: 13, fontFace: MONO, color: HEX.code, valign: "top", margin: 0, lineSpacingMultiple: 1.1,
    isTextBox: true, objectName: "Input text" });
  const K = (k) => ({ text: `  "${k}"`, options: { color: HEX.accent1 } });
  const P = (v) => ({ text: ": ", options: { color: HEX.lt2 } });
  const V = (v, color, last) => ({ text: v + (last ? "" : ","), options: { color, breakLine: true } });
  s.addText([
    { text: "{", options: { color: HEX.lt2, breakLine: true } },
    K("name"), P(), V('"WILL semiconductor Limited"', HEX.accent3),
    K("shares_allocated"), P(), V("9678300", HEX.accent5),
    K("pct_of_offer_shares"), P(), V("9.22", HEX.accent5),
    K("pct_of_total_issued_shares_after"), P(), V("1.65", HEX.accent5),
    K("existing_shareholder_or_associate"), P(), V("true", HEX.accent4),
    K("lockup_end_date"), P(), V('"2026-08-09"', HEX.accent3),
    K("source_page"), P(), V("6", HEX.accent5, true),
    { text: "}", options: { color: HEX.lt2 } },
  ], { x: 7.7, y: 4.45, w: 4.9, h: 2.15, fontSize: 13, fontFace: MONO, valign: "top", margin: 0,
    lineSpacingMultiple: 1.0, isTextBox: true, objectName: "Output JSON" });
  arrow(s, 6.0, 5.27, 1.3, C.accent1);
  s.addText("LLM", { x: 5.95, y: 4.82, w: 1.4, h: 0.35, fontSize: 14, fontFace: MONO, bold: true, color: C.accent1,
    align: "center", margin: 0, isTextBox: true, objectName: "LLM label" });
  s.addText("schema-checked", { x: 5.95, y: 5.42, w: 1.4, h: 0.3, fontSize: 10, fontFace: MONO, color: C.background2,
    align: "center", margin: 0, isTextBox: true, objectName: "Schema label" });
  s.addNotes(`[~40 s] Here is the pipeline. I collect every allotment announcement and the cornerstone chapter of each prospectus from HKEXnews. An LLM reads each one under a strict JSON schema: every field is defined, it must return null instead of guessing, and every row carries a page number so errors can be traced back to the PDF. On the left is what the model actually sees: the table comes out scrambled, one cell per line. On the right is what it returns.`);

  // ============================================================== 4. Trust
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Method" });
  eyebrow(s, "03 · CAN WE TRUST IT?");
  s.addText("Small models for facts, large models for judgement", { placeholder: "title" });
  card(s, { x: M, y: 1.65, w: 6.75, h: 4.95 }, "Facts card");
  label(s, "FACTS · 20-IPO GOLD SET, CHECKED BY HAND", { x: 0.85, y: 1.85, w: 6.3, h: 0.3, color: C.accent1 });
  label(s, "MODEL", { x: 0.85, y: 2.3, w: 1.8, h: 0.4, fontSize: 10, valign: "bottom" });
  label(s, "CORNERSTONE\nFACTS", { x: 2.85, y: 2.3, w: 1.15, h: 0.4, fontSize: 10, align: "center", valign: "bottom" });
  label(s, "WAIVER\nRECALL", { x: 4.0, y: 2.3, w: 1.05, h: 0.4, fontSize: 10, align: "center", valign: "bottom" });
  label(s, "COST / DOC", { x: 5.15, y: 2.3, w: 2.0, h: 0.4, fontSize: 10, valign: "bottom" });
  const models = [["Opus 5.5", "99%", 0.123], ["Gemini 3.5 Flash", "97%", 0.067], ["Haiku 5.5", "87%", 0.0035],
    ["DeepSeek V4 Flash", "93%", 0.0021]];
  models.forEach(([m, recall, cost], i) => {
    const y = 2.82 + i * 0.47, used = m.startsWith("Haiku");
    if (used) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.72, y: y - 0.04, w: 6.5, h: 0.44, rectRadius: 0.06,
      fill: { color: C.accent1, transparency: 86 }, line: { color: C.accent1, width: 0.75 }, objectName: "Haiku row" });
    s.addText(m, { x: 0.85, y, w: 1.95, h: 0.36, fontSize: 14, bold: used, color: used ? C.accent1 : C.background1,
      valign: "middle", margin: 0, isTextBox: true, objectName: `Model ${m}` });
    if (used) s.addText("USED", { x: 2.0, y: y + 0.07, w: 0.55, h: 0.22, fontSize: 9, fontFace: MONO, bold: true,
      color: C.text1, fill: { color: C.accent1 }, align: "center", valign: "middle", margin: 0, isTextBox: true,
      objectName: "Used badge" });
    s.addText("100%", { x: 2.85, y, w: 1.15, h: 0.36, fontSize: 14, color: C.background1, align: "center",
      valign: "middle", margin: 0, isTextBox: true, objectName: `Facts ${m}` });
    s.addText(recall, { x: 4.0, y, w: 1.05, h: 0.36, fontSize: 14, color: C.background1, align: "center",
      valign: "middle", margin: 0, isTextBox: true, objectName: `Recall ${m}` });
    const bw = Math.max(0.04, (cost / 0.123) * 1.2);
    s.addShape(pres.shapes.RECTANGLE, { x: 5.15, y: y + 0.1, w: bw, h: 0.16, fill: { color: used ? C.accent1 : "475569" },
      line: { type: "none" }, objectName: `Cost bar ${m}` });
    s.addText(`$${cost}`, { x: 5.15 + bw + 0.08, y, w: 0.9, h: 0.36, fontSize: 13, fontFace: MONO,
      color: used ? C.accent1 : C.background2, valign: "middle", margin: 0, isTextBox: true, objectName: `Cost ${m}` });
  });
  s.addText("1/35", { x: 0.85, y: 4.78, w: 1.45, h: 0.7, fontSize: 36, fontFace: "Segoe UI Semibold", color: C.accent1,
    valign: "middle", margin: 0, isTextBox: true, objectName: "One thirty-fifth" });
  s.addText("Haiku matches Opus on the facts at 1/35 of the cost", { x: 2.35, y: 4.78, w: 4.8, h: 0.7, fontSize: 15,
    color: C.background1, valign: "middle", margin: 0, isTextBox: true, objectName: "Facts takeaway" });
  s.addText("Gold labels drafted by AI, then checked by hand against all 20 PDFs: 1 correction in 402 fields. On 15 more IPOs checked by hand, Haiku got every deal field and cornerstone fact right.",
    { x: 0.85, y: 5.6, w: 6.3, h: 0.85, fontSize: 12, color: C.background2, valign: "top", margin: 0, isTextBox: true,
      objectName: "Facts footnote" });
  card(s, { x: 7.6, y: 1.65, w: 5.13, h: 4.95 }, "Judgement card");
  label(s, "JUDGEMENT · INVESTOR TYPE, 67 BLIND LABELS", { x: 7.85, y: 1.85, w: 4.7, h: 0.3, color: C.accent1 });
  [["Haiku reads all", 1.4], ["says “unclear”?", 1.45], ["Opus re-reads", 1.3]].reduce((x, [txt, w], i) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.32, w, h: 0.42, rectRadius: 0.21, fill: { color: C.text1 },
      line: { color: i === 1 ? C.accent3 : "475569", width: 1 }, objectName: `Cascade chip ${i + 1}` });
    s.addText(txt, { x, y: 2.32, w, h: 0.42, fontSize: 11, fontFace: MONO, color: i === 1 ? C.accent3 : C.background1,
      align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `Cascade chip text ${i + 1}` });
    if (i < 2) arrow(s, x + w + 0.04, 2.53, 0.22, "475569");
    return x + w + 0.3;
  }, 7.85);
  s.addChart(pres.charts.BAR, [{ name: "Agrees with human", labels: ["Haiku alone  $0.003", "Cascade  $0.057",
    "Opus alone  $0.074"], values: [0.75, 0.91, 0.94] }], {
    x: 7.75, y: 2.95, w: 4.85, h: 2.45, barDir: "bar", catAxisOrientation: "maxMin", barGapWidthPct: 55,
    chartColors: [HEX.slate, HEX.accent1, "94A3B8"], valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 1.15,
    valGridLine: { style: "none" }, catAxisLineShow: false, showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: "0%", ...chartText, objectName: "Investor type chart",
  });
  s.addText("The cascade saves only ~23%, not half: the chapters Haiku finds hard are also the longest ($0.106 vs $0.074 per chapter for Opus).",
    { x: 7.85, y: 5.5, w: 4.7, h: 0.95, fontSize: 12, color: C.background2, valign: "top", margin: 0, isTextBox: true,
      objectName: "Cascade note" });
  s.addNotes(`[~45 s] I compared four models on a 20-IPO gold set. For table facts like names, share counts and lock-up dates, all four are essentially perfect, so the small model, Haiku, does the job at one thirty-fifth of the cost. The gold labels were drafted by AI, so I checked all 20 against the PDFs myself and found one correction in about 400 fields. On 15 more IPOs I checked Haiku's output directly: every deal field and cornerstone fact was right, and its only weak spot is the category of waiver allottees. Judgement is different. For investor type, I labelled 67 investors myself without seeing the models' answers. Haiku agrees with me 75% of the time, Opus 94%. Most of Haiku's misses are "unclear" answers, so I built a cascade: Haiku first, and Opus re-reads only the unclear chapters. That gets 91%, but it saves only about a quarter of the cost, because the chapters Haiku finds hard are also the longest ones.`);

  // ============================================================== 5. Finding 1
  pres.addSection({ title: "Findings" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
  eyebrow(s, "04 · FINDING 1");
  s.addText("Prices fall into the release, beyond normal drift", { placeholder: "title" });
  label(s, "CUMULATIVE ABNORMAL RETURN · STOCK MINUS HANG SENG · 215 IPOs", { x: M, y: 1.6, w: 7.9, h: 0.3 });
  const car = { "-20": -0.57, "-19": -0.88, "-18": -1.22, "-17": -1.26, "-16": -1.12, "-15": -1.67, "-14": -1.55,
    "-13": -1.48, "-12": -1.82, "-11": -2.66, "-10": -3.74, "-9": -3.25, "-8": -3.78, "-7": -3.96, "-6": -4.54,
    "-5": -5.65, "-4": -5.55, "-3": -5.59, "-2": -6.6, "-1": -6.71, "0": -8.74, "1": -8.81, "2": -8.65, "3": -8.92,
    "4": -9.16, "5": -9.47, "6": -9.54, "7": -10.46, "8": -10.55, "9": -10.63, "10": -10.46, "11": -10.57,
    "12": -10.12, "13": -10.04, "14": -10.01, "15": -10.32, "16": -10.17, "17": -10.27, "18": -10.97, "19": -11.71,
    "20": -12.45 }; // % from day -21, same series as v1 (src/analysis.py, data/panel_events.csv)
  const days = Array.from({ length: 41 }, (_, i) => i - 20);
  const cx = 0.45, cy = 1.95, cw = 8.1, ch = 4.75, L = { x: 0.1, y: 0.05, w: 0.87, h: 0.82 };
  const px = (i) => cx + cw * (L.x + (L.w * i) / 41);
  const py0 = cy + ch * L.y, py1 = cy + ch * (L.y + L.h);
  s.addShape(pres.shapes.RECTANGLE, { x: px(10), y: py0, w: px(31) - px(10), h: py1 - py0,
    fill: { color: "FFFFFF", transparency: 94 }, line: { type: "none" }, objectName: "Window shading" });
  s.addChart(pres.charts.LINE, [{ name: "Cumulative abnormal return", labels: days.map((d) => (d > 0 ? `+${d}` : `${d}`)),
    values: days.map((d) => car[String(d)] / 100) }], {
    x: cx, y: cy, w: cw, h: ch, layout: L, chartColors: [HEX.accent2], lineSize: 3, lineDataSymbol: "none",
    valAxisMinVal: -0.14, valAxisMaxVal: 0, valAxisMajorUnit: 0.02, valAxisLabelFormatCode: "0%",
    catAxisLabelFrequency: 5, valGridLine: { color: HEX.grid, size: 0.75 }, catAxisLineShow: false,
    valAxisLineShow: false, ...chartText, objectName: "CAR path chart",
  });
  const x0 = (px(20) + px(21)) / 2;
  s.addShape(pres.shapes.LINE, { x: x0, y: py0, w: 0, h: py1 - py0, line: { color: C.accent3, width: 1.25,
    dashType: "dash" }, objectName: "Day 0 line" });
  s.addText("release · day 0", { x: x0 + 0.07, y: py0 + 0.05, w: 1.6, h: 0.25, fontSize: 10, fontFace: MONO,
    color: C.accent3, margin: 0, isTextBox: true, objectName: "Day 0 label" });
  s.addText("window [−10, +10]", { x: px(10) + 0.07, y: py1 - 0.32, w: 1.6, h: 0.25, fontSize: 10, fontFace: MONO,
    color: C.background2, margin: 0, isTextBox: true, objectName: "Window label" });
  s.addText("−7.8%", { x: 8.85, y: 1.55, w: 3.88, h: 1.05, fontSize: 60, fontFace: "Segoe UI Semibold",
    color: C.accent2, valign: "middle", margin: 0, isTextBox: true, objectName: "Headline number" });
  s.addText("days −10 to +10 around the release, 215 IPOs", { x: 8.85, y: 2.6, w: 3.88, h: 0.55, fontSize: 14,
    color: C.background1, valign: "top", margin: 0, isTextBox: true, objectName: "Headline label" });
  label(s, "SAME WINDOW WHEN NOTHING UNLOCKS", { x: 8.85, y: 3.3, w: 3.88, h: 0.3, color: C.background2 });
  s.addChart(pres.charts.BAR, [{ name: "CAR [-10,+10]", labels: ["+4 months", "Release", "+8 months"],
    values: [-0.021, -0.078, -0.020] }], {
    x: 8.75, y: 3.6, w: 3.98, h: 2.15, barDir: "col", barGapWidthPct: 45,
    chartColors: ["475569", HEX.accent2, "475569"], valAxisHidden: true, valAxisMinVal: -0.1, valAxisMaxVal: 0,
    valGridLine: { style: "none" }, catAxisLineShow: false, showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: "0.0%", ...chartText, objectName: "Placebo chart",
  });
  s.addText("About 6 points are specific to the release. Holds with winsorizing, a beta adjustment and a clean sample.",
    { x: 8.85, y: 5.85, w: 3.88, h: 0.85, fontSize: 12, color: C.background2, valign: "top", margin: 0,
      isTextBox: true, objectName: "Robustness note" });
  s.addNotes(`[~40 s] First finding. Measured against the Hang Seng, prices slide into the release and keep falling: minus 7.8% over the three weeks around it, across 215 IPOs. Newly listed stocks often drift down anyway, so I ran the same window at four and eight months after listing, when nothing unlocks. There the drop is only about 2%. So roughly 6 points are specific to the release. It holds when I trim outliers, adjust for beta, or drop data-quality problems.`);

  // ============================================================== 6. Finding 2
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
  eyebrow(s, "05 · FINDING 2");
  s.addText("The drop comes when cornerstones sit on a gain", { placeholder: "title" });
  label(s, "DROP BEYOND EACH STOCK'S OWN DRIFT · BY CORNERSTONES' PAPER GAIN", { x: M, y: 1.6, w: 7.5, h: 0.3 });
  s.addChart(pres.charts.BAR, [{ name: "Placebo-adjusted CAR", labels: ["Under water", "0 to +50% gain",
    "Above +50% gain"], values: [-0.012, -0.046, -0.142] }], {
    x: 0.45, y: 1.95, w: 7.6, h: 4.25, barDir: "col", barGapWidthPct: 55,
    chartColors: [HEX.slate, HEX.accent3, HEX.accent2], valAxisMinVal: -0.16, valAxisMaxVal: 0,
    valAxisMajorUnit: 0.04, valAxisLabelFormatCode: "0%", valGridLine: { color: HEX.grid, size: 0.75 },
    catAxisLineShow: false, valAxisLineShow: false, catAxisLabelFontSize: 13, showValue: true,
    dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0%", ...chartText, objectName: "Paper gain chart",
  });
  s.addText("Cornerstones buy at the offer price, so the stock's run-up is their paper gain.", { x: M, y: 6.3,
    w: 7.4, h: 0.4, fontSize: 13, italic: true, color: C.background2, margin: 0, isTextBox: true,
    objectName: "Paper gain caption" });
  label(s, "TRADING VOLUME ON RELEASE DAY, × NORMAL", { x: 8.45, y: 1.6, w: 4.28, h: 0.3 });
  const vx = 8.45, vw = 4.28, vmax = 3;
  [["2.5×", 2.5, "when cornerstones are in the money", C.accent2, HEX.accent2, 2.0],
    ["1.4×", 1.4, "when they are under water", C.background2, HEX.slate, 3.4]].forEach(([n, v, txt, col, bar, y]) => {
    s.addText(n, { x: vx, y, w: 1.55, h: 0.8, fontSize: 44, fontFace: "Segoe UI Semibold", color: col,
      valign: "middle", margin: 0, isTextBox: true, objectName: `Volume ${n}` });
    s.addText(txt, { x: vx + 1.65, y: y + 0.05, w: vw - 1.65, h: 0.7, fontSize: 14, color: C.background1,
      valign: "middle", margin: 0, isTextBox: true, objectName: `Volume text ${n}` });
    s.addShape(pres.shapes.RECTANGLE, { x: vx, y: y + 0.92, w: vw, h: 0.16, fill: { color: HEX.grid },
      line: { type: "none" }, objectName: `Volume track ${n}` });
    s.addShape(pres.shapes.RECTANGLE, { x: vx, y: y + 0.92, w: (v / vmax) * vw, h: 0.16, fill: { color: bar },
      line: { type: "none" }, objectName: `Volume bar ${n}` });
  });
  const x1 = vx + vw / vmax;
  s.addShape(pres.shapes.LINE, { x: x1, y: 2.82, w: 0, h: 1.65, line: { color: C.background2, width: 1,
    dashType: "dash" }, objectName: "Normal volume line" });
  s.addText("1× normal", { x: x1 + 0.06, y: 4.5, w: 1.2, h: 0.25, fontSize: 10, fontFace: MONO, color: C.background2,
    margin: 0, isTextBox: true, objectName: "Normal volume label" });
  card(s, { x: 8.45, y: 5.0, w: 4.28, h: 1.5 }, "Caveat card");
  s.addImage({ data: I.info, x: 8.68, y: 5.2, w: 0.3, h: 0.3, altText: "Note" });
  s.addText("Consistent with profit-taking at the release. An association, not proof of cause: the run-up effect is significant only after removing each stock's drift.",
    { x: 9.12, y: 5.15, w: 3.45, h: 1.2, fontSize: 12, color: C.background1, valign: "top", margin: 0,
      isTextBox: true, objectName: "Caveat text" });
  s.addNotes(`[~35 s] Second finding: who gets hurt. Cornerstones buy at the offer price, so the stock's rise is their paper gain. When they are under water, the drop beyond normal drift is about 1%. Above a 50% gain, it is 14%. Volume tells the same story: on release day, trading jumps to 2.5 times normal when cornerstones are in the money, versus 1.4 times when they are not. That looks like profit-taking, though it is an association, not proof of cause.`);

  // ============================================================== 7. Takeaways
  pres.addSection({ title: "Close" });
  s = pres.addSlide({ masterName: "Content", sectionTitle: "Close" });
  eyebrow(s, "06 · TAKEAWAYS");
  s.addText("What I pruned, and what I learned", { placeholder: "title" });
  const cols = [
    [I.cut, "Pruned", C.accent2, ["Stake size: looked important, but it was general drift",
      "Investor type: too noisy to explain prices",
      "2025 reform: first-day pops rose (median 1.5% → 13.4%), release drop unchanged (−7.6% vs −8.1%)"]],
    [I.bulb, "Learned", C.accent3, ["AI is the measuring instrument, so evaluating it is the real work",
      "Route by difficulty, but the hard cases are also the expensive ones",
      "Checking 35 filings by hand was slow, and it is where the trust comes from"]],
    [I.next, "Next", C.accent1, ["Tighten the waiver-category rule, Haiku's one weak spot",
      "Tranche-level release dates", "Code and data are public on GitHub: scan the QR code"]],
  ];
  cols.forEach(([img, head, ring, items], i) => {
    const x = M + i * 3.15;
    card(s, { x, y: 1.65, w: 2.95, h: 4.35 }, `${head} card`);
    iconCircle(s, img, x + 0.25, 1.88, 0.58, ring, `${head} icon`);
    s.addText(head, { x: x + 0.98, y: 1.88, w: 1.8, h: 0.58, fontSize: 20, fontFace: "Segoe UI Semibold",
      color: C.background1, valign: "middle", margin: 0, isTextBox: true, objectName: `${head} heading` });
    s.addText(items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })),
      { x: x + 0.22, y: 2.7, w: 2.55, h: 3.15, fontSize: 14, color: C.background1, valign: "top", margin: 0,
        paraSpaceAfter: 9, isTextBox: true, objectName: `${head} items` });
  });
  card(s, { x: 10.1, y: 1.65, w: 2.63, h: 4.35 }, "QR card");
  label(s, "CODE + DATA", { x: 10.1, y: 1.88, w: 2.63, h: 0.3, color: C.accent1, align: "center", fontSize: 12 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.42, y: 2.35, w: 2.0, h: 2.0, rectRadius: 0.1,
    fill: { color: "FFFFFF" }, line: { type: "none" }, objectName: "QR backing" });
  s.addImage({ data: QR, x: 10.52, y: 2.45, w: 1.8, h: 1.8, altText: `QR code linking to https://${REPO}` });
  s.addImage({ data: I.gh, x: 11.27, y: 4.6, w: 0.3, h: 0.3, altText: "GitHub" });
  const link = { url: `https://${REPO}`, tooltip: REPO };
  s.addText([{ text: "github.com/Serenasnchen/", options: { breakLine: true, hyperlink: { ...link } } },
    { text: "hk-ipo-cornerstone", options: { hyperlink: { ...link } } }],
    { x: 10.2, y: 5.0, w: 2.43, h: 0.6, fontSize: 11, fontFace: MONO, color: C.background1, align: "center",
      valign: "top", margin: 0, isTextBox: true, objectName: "Repo link" });
  s.addText("Thank you!", { x: M, y: 6.2, w: 6, h: 0.6, fontSize: 28, fontFace: "Segoe UI Semibold",
    color: C.background1, valign: "middle", margin: 0, isTextBox: true, objectName: "Thank you" });
  s.addNotes(`[~60 s, personal] To close, what I cut and what I learned. The size of the cornerstone stake looked important at first, but it was just general drift, and investor type was too noisy to explain prices. The 2025 reform made first-day pops much bigger, but the release drop did not change. What I learned: here, AI is the measuring instrument, so the real work is measuring the instrument. I had never built a gold set or checked labels by hand before, and that slow part is where the trust comes from. Next I'll tighten the one rule the hand check showed Haiku gets wrong. The code and data are already public on GitHub; the QR code is on the slide. Thank you, happy to take questions.`);

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
