// Builds AI-evals-playbook.pptx. Run from the repo root: node src/deck/build.js
const pptxgen = require('pptxgenjs'), JSZip = require('jszip'), fs = require('fs');
const OUT = 'AI-evals-playbook.pptx';
const THEME = { name: 'AI evals playbook', dk1: '141A26', lt1: 'FFFFFF', dk2: '566072', lt2: 'F2F4F8',
  accent1: '0B5563', accent2: 'E8590C', accent3: '2F3A4F', accent4: 'A3ADBD', accent5: 'E2F0F3', accent6: 'FDEADF', hlink: '0B5563', folHlink: '566072' };
const p = new pptxgen(); p.layout = 'LAYOUT_WIDE'; p.title = 'The AI evals playbook'; p.author = 'Seyhun Akyürek'; p.company = ''; p.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const C = p.SchemeColor, INK = C.text1, MUT = C.text2, BG = C.background1, SOFT = C.background2;
const AG = C.accent1, HU = C.accent2, SL = C.accent3, GR = C.accent4, AGS = C.accent5, HUS = C.accent6, S = p.shapes;

p.defineSlideMaster({ title: 'Cover', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: 1.5, w: 6.3, h: 2.6, fontSize: 48, bold: true, color: BG, align: 'left', valign: 'bottom', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: .7, y: 4.4, w: 5.4, h: 1.2, fontSize: 20, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
p.defineSlideMaster({ title: 'Content', background: { color: BG }, slideNumber: { x: 12.13, y: 6.98, w: .6, h: .3, fontSize: 11, color: MUT, align: 'right' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .6, y: .45, w: 12.13, h: 1, fontSize: 30, bold: true, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { text: { text: 'The AI evals playbook', options: { x: .6, y: 6.98, w: 5, h: .3, fontSize: 11, color: MUT, margin: 0 } } }] });
p.defineSlideMaster({ title: 'Closing', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: .7, w: 11.9, h: 1.1, fontSize: 36, bold: true, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });

let sec = ''; const section = t => { sec = t; p.addSection({ title: t }); };
const slide = (title, notes, m = 'Content') => { const s = p.addSlide({ masterName: m, sectionTitle: sec }); s.addText(title, { placeholder: 'title' }); s.addNotes(notes); return s; };
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { isTextBox: true, x, y, w, h, fontSize: 16, color: INK, margin: 0, valign: 'top', align: 'left', ...o });
const box = (s, t, x, y, w, h, fill, line, o = {}) => s.addText(t, { shape: S.ROUNDED_RECTANGLE, rectRadius: .06, x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 }, fontSize: 13, color: INK, align: 'center', valign: 'middle', margin: 4, ...o });
const seg = (s, x1, y1, x2, y2, arrow = true, color = MUT) => { // straight connector with the arrow at (x2, y2)
  const back = x2 < x1 || y2 < y1;
  s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color, width: 1.5, ...(arrow ? (back ? { beginArrowType: 'triangle' } : { endArrowType: 'triangle' }) : {}) } }); };
const gate = (s, t, cx, cy, r = .27) => { s.addShape(S.DIAMOND, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: HU }, line: { color: HU, width: .5 } }); T(s, t, cx - .4, cy - .15, .8, .3, { fontSize: 12, bold: true, color: BG, align: 'center', valign: 'middle' }); };
const src = (s, t) => T(s, t, .6, 6.5, 12.1, .36, { fontSize: 11, color: MUT, valign: 'bottom' });
const table = (s, rows, x, y, w, colW, o = {}) => {
  const { rowH = .5, fs: f = 14, right = false } = o, n = { type: 'none' };
  s.addTable(rows.map((r, i) => r.map((c, j) => { const cell = typeof c === 'object' ? c : { text: c };
    return { text: cell.text, options: { bold: i === 0 || j === 0, fontSize: f, color: INK, valign: 'middle', align: right && j ? 'right' : 'left', margin: [3, 8, 3, 0].map(v => v / 72),
      border: [n, n, { type: 'solid', pt: i === 0 ? 1.5 : .75, color: i === 0 ? THEME.dk1 : 'D5DAE3' }, n], ...cell.options } }; })), { x, y, w, colW, rowH }); };
const axis = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, dataLabelFontSize: 13,
  catAxisLabelColor: INK, valAxisLabelColor: MUT, dataLabelColor: INK, legendColor: INK, legendFontSize: 13, catGridLine: { style: 'none' }, valGridLine: { color: 'E3E7EE', size: .75 }, valAxisLineShow: false };
const bullets = (s, items, x, y, w, h, o = {}) => T(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 7 } })), x, y, w, h, o);
const head = (s, t, x, y, w = 5) => T(s, t, x, y, w, .4, { fontSize: 18, bold: true });

// ---------------------------------------------------------------- shared diagrams and charts
const A = JSON.parse(fs.readFileSync('src/content/methods.json', 'utf8')), K = 12.13 / 674;
const KIND = { q: [SOFT, GR], p: [BG, GR], m: [BG, INK], r: [AGS, AG], d: [HUS, HU], s: [AG, AG, BG], a: [SL, SL, BG] };
const rich = t => t.split(/(<b>.*?<\/b>|<br>)/).filter(Boolean).reduce((o, v) => { if (v === '<br>') o.at(-1).options.breakLine = true; else o.push({ text: v.replace(/<\/?b>/g, ''), options: { bold: v.startsWith('<b>') } }); return o; }, []);
const route = (s, pts, x0, y0, k, color, width, arrow, both) => pts.slice(1).forEach(([x2, y2], i) => { const [x1, y1] = pts[i], back = x2 < x1 || y2 < y1, end = arrow && i === pts.length - 2, start = both && i === 0;
  s.addShape(S.LINE, { x: x0 + Math.min(x1, x2) * k, y: y0 + Math.min(y1, y2) * k, w: Math.abs(x2 - x1) * k, h: Math.abs(y2 - y1) * k, line: { color, width, ...((back ? end : start) ? { beginArrowType: 'triangle' } : {}), ...((back ? start : end) ? { endArrowType: 'triangle' } : {}) } }); });
const diagram = (s, a, y0) => {
  a.nodes.filter(n => n[4] === 'g').forEach(([x, y, w, h]) => s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .08, x: .6 + x * K, y: y0 + y * K, w: w * K, h: h * K, fill: { color: BG }, line: { color: GR, width: 1.25, dashType: 'dash' } }));
  a.edges.forEach(e => { const both = typeof e.at(-1) === 'string'; route(s, both ? e.slice(0, -1) : e, .6, y0, K, MUT, 1.5, true, both); });
  a.nodes.filter(n => n[4] !== 'g').forEach(([x, y, w, h, k, t]) => { const [f, l, c = INK] = KIND[k]; box(s, rich(t), .6 + x * K, y0 + y * K, w * K, h * K, f, l, { fontSize: 14, color: c }); });
  a.labels.forEach(([x, y, t]) => T(s, t, .6 + x * K, y0 + (y - 12) * K, t.length * .098 + .15, .28, { fontSize: 13, color: MUT, valign: 'middle' })); };
const hex = { on: THEME.accent1, off: THEME.accent4 };
const barChart = (s, c, x, y, w, h, o = {}) => { const two = c.series.length > 1;
  s.addChart(p.charts.BAR, c.series.map((n, i) => ({ name: n, labels: c.labels, values: c.values[i] })), { x, y, w, h, barDir: 'bar', barGapWidthPct: 45, ...axis, chartColors: two ? [GR, AG] : c.labels.map((_, i) => c.hi.includes(i) ? hex.on : hex.off), catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, valAxisMinVal: 0, valAxisMaxVal: c.max, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: `0.0"${c.unit}"`, showLegend: two, legendPos: 't', altText: c.title, ...o }); };

// ---------------------------------------------------------------- cover
section('Summary');
{ const s = slide('The AI evals playbook', 'An eval is a test for an AI system: give it an input, look at what comes out, and decide whether that was good enough. The nine small diagrams are the nine methods in this deck. Orange marks a judgment by a person or a model. The companion PDF has pseudocode, evidence, failure tables, a worked example and sources.', 'Cover');
  s.addText('Nine ways to test an AI system, and when to trust each one', { placeholder: 'body' });
  A.forEach((a, i) => { const k = 1.62 / 674, x0 = 7.15 + i % 3 * 1.95, y0 = 1.55 + Math.floor(i / 3) * 1.6, dy = (.5 - a.h * k) / 2;
    a.edges.forEach(e => route(s, e, x0, y0 + dy, k, BG, 1, false));
    a.nodes.forEach(([x, y, w, h, t]) => { const c = t === 'd' ? HU : 'ra'.includes(t) ? BG : AG; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .02, x: x0 + x * k, y: y0 + dy + y * k, w: w * k, h: h * k, fill: { color: c }, line: { color: t === 'd' ? HU : BG, width: 1.25 } }); });
    T(s, a.name, x0, y0 + .6, 1.9, .3, { fontSize: 12, bold: true, color: BG }); });
  T(s, 'December 2026', .7, 6.65, 4, .3, { fontSize: 14, color: BG }); }

{ const s = slide('Nine methods answer four questions', 'Work from left to right. There is little point in asking whether an answer is elegant before you know that it is right. The three orange methods rest entirely on judgment by a person or a model. Several of the others use some. Judgment can handle harder questions, but it needs checking itself.');
  [['Is it right?', 'Use a known answer', [1, 2]], ['Is it good?', 'Ask for a judgment', [3, 4, 5]], ['Which part failed?', 'Look inside the system', [6, 7]], ['Does it hold up?', 'Leave the lab', [8, 9]]].forEach(([q, b, L], i) => { const x = .6 + i * 3.11, W = 2.8;
    if (i < 3) seg(s, x + W, 2.1, x + 3.11, 2.1);
    box(s, [{ text: q, options: { bold: true, fontSize: 19, breakLine: true } }, { text: b, options: { fontSize: 14 } }], x, 1.6, W, 1, AG, AG, { color: BG });
    L.forEach((n, j) => { const o = n > 2 && n < 6; box(s, `${n}. ${A[n - 1].name}`, x + .15, 2.9 + j * .8, W - .3, .62, o ? HUS : BG, o ? HU : GR, { fontSize: 16 }); }); });
  T(s, 'In the diagrams', .6, 6.08, 1.8, .34, { fontSize: 14, bold: true, valign: 'middle' });
  [['Your AI system', 'm'], ['Ordinary code', 'p'], ['Judgment', 'd'], ['Test material', 'r']].forEach(([t, k], i) => { const x = 2.7 + i * 2.2; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .04, x, y: 6.15, w: .3, h: .2, fill: { color: KIND[k][0] }, line: { color: KIND[k][1], width: 1.25 } }); T(s, t, x + .42, 6.08, 1.7, .34, { fontSize: 14, valign: 'middle' }); }); }

// ---------------------------------------------------------------- choose
section('Choose');
{ const s = slide('Choose by what you need to know', 'Find the question in the left column. The right column is the condition that makes the result worth believing. If it does not hold, fix that first. If no result would change your decision, skip the test.');
  table(s, [['What you need to know', 'Use', 'Trust it when'], ['Does the output follow exact rules?', '1. Code checks', 'The rules cover what matters'], ['Did my change break anything?', '2. Golden datasets', 'Someone has checked the answers'], ['What does “good” even mean here?', '3. Human review', 'Two people agree with each other'], ['Are thousands of open answers any good?', '4. LLM as judge', 'It matches people on a sample'], ['Which of these two versions is better?', '5. Pairwise comparison', 'Both orders give the same winner'], ['Is it the search or the writing that fails?', '6. RAG evals', 'You know which passages are right'], ['Did the agent really do the job?', '7. Agent evals', 'You check the result, over several runs'], ['What happens when someone attacks it?', '8. Red teaming', 'Attackers can adapt their attempts'], ['Does it actually help people?', '9. Production evals', 'Users are split at random']], .6, 1.4, 12.13, [5, 2.9, 4.23], { rowH: .51, fs: 16 }); }

{ const s = slide('Read 50 real outputs before you build a test', 'Good evals start with reading, not with tools. Group the failures you see, give each group a name, and write one test for each. Anthropic suggests that 20 to 50 tasks drawn from real failures are enough to begin with. The case format is this playbook’s recommendation.');
  [['Collect', '50 real outputs', 'p'], ['Read', 'Note what is wrong', 'd'], ['Group', 'Name each failure', 'd'], ['Test', 'One per failure', 'r'], ['Repeat', 'On every change', 'p']].forEach(([t, b, k], i) => { const x = .6 + i * 2.5375, W = 1.98; if (i < 4) seg(s, x + W, 2.05, x + 2.5375, 2.05); box(s, [{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 14 } }], x, 1.55, W, 1, KIND[k][0], KIND[k][1]); });
  head(s, 'What a good test case has', .6, 3.15, 5.5); bullets(s, ['An input copied from real use, with private details removed', 'An answer, or a list of what must be true, that two experts accept', 'A label for the failure it covers', 'Its origin and date'], .6, 3.65, 5.6, 2.5);
  head(s, 'How to score it', 6.95, 3.15, 5.5); bullets(s, ['Pass or fail, not 1 to 10', 'Several small questions, not one big one', 'Mark the failures that block a release', 'Include vague, hostile and unanswerable inputs'], 6.95, 3.65, 5.7, 2.5);
  src(s, 'Sources: Anthropic suggests starting with 20 to 50 tasks from real failures. The rest is this playbook’s recommendation.'); }

// ---------------------------------------------------------------- the nine
section('The nine methods');
A.forEach(a => { const s = slide(a.title, a.notes);
  T(s, `${a.n} of 9  ·  ${a.where}`, .6, .16, 6, .26, { fontSize: 12, bold: true, color: AG });
  diagram(s, a, 1.35 + (3.35 - a.h * K) / 2);
  head(s, 'Trust it when', .6, 4.95, 4); bullets(s, a.use, .6, 5.36, 4.05, 1.1, { fontSize: 14 });
  head(s, 'Do not trust it when', 4.75, 4.95, 4); bullets(s, a.avoid, 4.75, 5.36, 3.85, 1.1, { fontSize: 14 });
  T(s, a.stat, 8.75, 4.86, 4, .55, { fontSize: 28, bold: true, color: AG, valign: 'middle' }); T(s, a.statText, 8.75, 5.45, 3.98, .95, { fontSize: 14 });
  src(s, 'Source: ' + a.short); });

// ---------------------------------------------------------------- compare
section('Compare and check');
{ const s = slide('Cheap methods are narrow, and thorough ones are slow', 'Read this as a price list. Run the cheap checks first and stop if they fail. There is no reason to pay a judge, or an expert, to read an answer that is not even valid. The ratings are this playbook’s, not measurements.');
  table(s, [['', 'Cost of each check', 'Time to a result', 'Best for', 'Main weakness'], ...A.map(a => [`${a.n}. ${a.name}`, a.calls, a.speed, a.best, a.weak])], .6, 1.4, 12.13, [2.4, 2.3, 1.8, 2.75, 2.88], { rowH: .51, fs: 13 });
  src(s, 'Typical cases, ranked by this playbook. Not measurements.'); }

{ const s = slide('Test the test, because every grader has habits', 'A bad eval is worse than none, because it gives you confidence. SWE-bench Verified: OpenAI audited 138 tasks that its model often failed, so this is not a rate for the whole set. The padding figure is from a small 2023 test in which GPT-4 was fooled only 9 percent of the time. CORE-Bench: the rise from 42 to 95 percent also came from a less constrained setup, not only from fixed grading.');
  table(s, [['What goes wrong', 'What was found', 'Quick test'], ['The answer key is wrong', '59% of 138 audited SWE-bench Verified tasks were faulty', 'Would an expert fail them too?'], ['The test leaked', 'Some models scored up to 8% lower on fresh math problems', 'Compare with private questions'], ['The judge likes long answers', 'Padding fooled two of three judges 91% of the time', 'Pad an answer and score it again'], ['The judge likes a position', 'Order moved a win rate from 2.5% to 82.5%', 'Swap the order'], ['The grader is too strict', 'One model went from 42% to 95% after grading and setup fixes', 'Run a known good answer'], ['Everything looked fine', 'A GPT-4o update passed its tests, then was withdrawn', 'Ask what nobody is measuring']], .6, 1.4, 12.13, [3.2, 5.6, 3.33], { rowH: .66, fs: 15 });
  src(s, 'Sources: OpenAI, 2026 and 2025. Zhang and others, 2024. Zheng and others, 2023. Wang and others, 2023. Anthropic, on its own model.'); }

{ const s = slide('With 100 questions, a few points mean little', 'Your test set is a sample of everything users might ask, so every score is a range. The bars show roughly how far the true score could be from a measured 80 percent, with 95 percent confidence and independent questions. Compare both versions on the same questions and look only at the ones that changed. Evan Miller of Anthropic calculates about 970 questions to notice a 3-point difference, in an example with invented settings.');
  T(s, 'How far off a score of 80% could be, in points up or down', .6, 1.45, 7.2, .4, { fontSize: 16, color: MUT });
  barChart(s, { title: 'Margin around a score of 80 percent, in points', labels: ['20 questions', '50 questions', '100 questions', '200 questions', '500 questions', '1,000 questions'], series: ['Points'], values: [[17, 11, 8, 6, 3, 2]], hi: [2], unit: '', max: 20 }, .5, 1.85, 7.4, 4.4, { layout: { x: .24, y: .03, w: .68, h: .94 }, dataLabelFormatCode: '0' });
  head(s, 'B fixed 6 questions and broke 3', 8.3, 1.5, 4.4); T(s, 'Luck alone would give a split this uneven about half the time', 8.3, 1.95, 4.4, .7, { color: MUT });
  head(s, 'B fixed 14 and broke 2', 8.3, 2.95, 4.4); T(s, 'Luck would do that about 4 times in 1,000', 8.3, 3.4, 4.4, .7, { color: MUT });
  head(s, 'Before you believe a gain', 8.3, 4.2, 4.4); bullets(s, ['Use the same questions for both', 'Run each question several times', 'Read the ones that broke'], 8.3, 4.65, 4.4, 1.5);
  src(s, 'Calculated by this playbook: average half-width of 95% Wilson intervals, and exact McNemar tests, assuming independent questions.'); }

{ const s = slide('Layer the methods to cover each other’s gaps', 'Fast checks run on every change. Slower ones run at night or before a release. Failures from real use become new golden cases, which closes the loop. When two methods disagree, do not average them: read ten cases where they differ.');
  const W = 2.8; [['Every change', 'Code checks, golden dataset'], ['Every night', 'Judge, RAG and agent evals'], ['Before release', 'People, pairwise, red teaming'], ['After release', 'A/B test, sampling, feedback']].forEach(([t, b], i) => { const x = .6 + i * 3.11; if (i < 3) seg(s, x + W, 2.6, x + 3.11, 2.6); box(s, [{ text: t, options: { bold: true, fontSize: 17, breakLine: true } }, { text: b, options: { fontSize: 14 } }], x, 2, W, 1.2, AG, AG, { color: BG }); });
  seg(s, 11.33, 2, 11.33, 1.62, false, HU); seg(s, 11.33, 1.62, 2, 1.62, false, HU); seg(s, 2, 1.62, 2, 2, true, HU); T(s, 'Failures from real use become new golden cases', 4.1, 1.45, 5.1, .34, { fontSize: 14, bold: true, align: 'center', valign: 'middle', fill: { color: BG } });
  table(s, [['Combine', 'Why it works'], ['Human review + LLM as judge', 'People set the standard on a sample, and the judge repeats it on everything'], ['Code checks + LLM as judge', 'Code verifies facts and format, and the judge looks at the rest'], ['Golden dataset + production sampling', 'One stops old mistakes from returning, the other finds new ones'], ['Agent evals + red teaming', 'One shows it can do the job, the other what it can be talked into']], .6, 3.65, 12.13, [4.6, 7.53], { rowH: .52, fs: 15 }); }

{ const s = slide('Worked example: B looks 15 points better, but is it?', 'This example is real code in the repository, and it runs offline with Python. The shop, the answers and the labels are invented, with typical mistakes planted on purpose, so the scores say nothing about real assistants. The judge verdicts are real: Claude Haiku 5.5 graded all 40 answers without seeing the labels. First check the graders, then compare the versions.');
  head(s, 'First, can you trust the graders?', .6, 1.45, 6);
  table(s, [['Grader', 'Agrees', 'Kappa', 'Wrongly passed'], ['Code check for a key phrase', '33 of 40', '0.49', '6'], ['Judge, Claude Haiku 5.5', '39 of 40', '0.94', '0']], .6, 1.95, 7.2, [3, 1.2, 1, 2], { rowH: .52, fs: 15, right: true });
  head(s, 'Then, is B better than A?', .6, 4.0, 6);
  table(s, [['Version', 'Correct', 'Plausible range'], ['A', '13 of 20 (65%)', '43% to 82%'], ['B', '16 of 20 (80%)', '58% to 92%']], .6, 4.5, 7.2, [2.2, 2.5, 2.5], { rowH: .52, fs: 15, right: true });
  T(s, 'Not proven', 8.4, 1.5, 4.3, .7, { fontSize: 38, bold: true, color: AG }); T(s, 'B fixed 6 answers and broke 3. Luck alone would give a split this uneven about half the time.', 8.4, 2.3, 4.3, 1, { color: MUT });
  head(s, 'What fooled the code check', 8.4, 3.6, 4.3); T(s, '“Yes, Norway is in the EU, so we ship there.”', 8.4, 4.05, 4.3, .65); T(s, 'It contains the key phrase “EU”, and a false claim.', 8.4, 4.75, 4.3, .65, { color: MUT });
  T(s, 'python3 src/example/evals.py', 8.4, 5.65, 4.3, .35, { fontSize: 14, bold: true, fontFace: 'Courier New' });
  src(s, 'Invented shop, answers and labels, with mistakes planted on purpose. The judge’s verdicts were recorded in December 2026. Kappa: 0 is chance, 1 is full agreement.'); }

{ const s = slide('Three things to do this week', 'These three steps need no new tools. When a new model arrives, run everything again, including the judge check, because better models fail in different places.', 'Closing');
  [['Read 50 real outputs', 'Name what goes wrong, and decide which failures would block a release'], ['Write 20 golden cases', 'Take them from those failures. Have two people check every answer'], ['Test one grader', 'Compare it with 50 answers labeled by people before you trust its score']].forEach(([a, b], i) => { const x = .7 + i * 4.05; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .06, x, y: 2.1, w: 3.75, h: 3.1, fill: { color: BG }, line: { color: BG, width: .5 } }); s.addText(String(i + 1), { shape: S.ROUNDED_RECTANGLE, rectRadius: .08, x: x + .3, y: 2.4, w: .55, h: .55, fill: { color: HU }, line: { color: HU, width: .5 }, fontSize: 16, bold: true, color: BG, align: 'center', valign: 'middle', margin: 0 }); T(s, a, x + .3, 3.2, 3.2, .4, { fontSize: 20, bold: true }); T(s, b, x + .3, 3.72, 3.15, 1.3, { fontSize: 16, color: MUT }); });
  T(s, 'Pseudocode, failure tables, checklist and all sources: AI-evals-playbook.pdf', .7, 6.15, 11.9, .4, { fontSize: 16, color: BG }); }

{ const s = slide('Sources', 'Many of these studies tested models that have since been replaced, and they use different tests, so do not compare numbers across slides. OpenAI and Anthropic sell AI models. The PDF lists all 17 sources.');
  const L = [['Liu and others, 2023 (code checks)', '2305.01210'], ['OpenAI, July 2026 (golden datasets)', 'https://openai.com/index/separating-signal-from-noise-coding-evaluations/'], ['Karpinska and others, 2021 (human review)', '2109.06835'], ['Krumdick and others, 2026 (LLM as judge)', '2503.05061'], ['Wang and others, 2023 (pairwise)', '2305.17926'], ['Es and others, 2023 (RAG evals)', '2309.15217'], ['Yao and others, 2024 (agent evals)', '2406.12045'], ['Nasr and others, 2025 (red teaming)', '2510.09023'], ['Kohavi and others, 2022 (production evals)', 'https://doi.org/10.1145/3534678.3539160'], ['OpenAI, February 2026 (faulty tests)', 'https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/'], ['OpenAI, May 2025 (GPT-4o update)', 'https://openai.com/index/expanding-on-sycophancy/'], ['Anthropic (agent evals, CORE-Bench)', 'https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents'], ['Zheng and others, 2023 (judge habits)', '2306.05685'], ['Zhang and others, 2024 (leaked tests)', '2405.00332']];
  L.forEach(([t, u], i) => { const url = u.startsWith('http') ? u : 'https://arxiv.org/abs/' + u; T(s, [{ text: t, options: { bold: true, breakLine: true } }, { text: url.replace(/https:\/\/(www\.)?/, '').replace(/\/$/, ''), options: { hyperlink: { url }, color: AG } }], .6 + Math.floor(i / 7) * 6.2, 1.35 + i % 7 * .61, 5.95, .52, { fontSize: 13 }); });
  T(s, [{ text: 'The grouping, ratings, starting values and build order are this playbook’s recommendations, not findings from these sources.', options: { breakLine: true } }, { text: 'This is an independent project, not affiliated with, sponsored by or endorsed by any organization or project named in it.', options: { bold: true } }], .6, 5.95, 12.1, .7, { fontSize: 13, color: MUT }); }

// ---------------------------------------------------------------- write
async function workbook(chartXml) {
  const pts = (x, tag) => [...((x.match(new RegExp(`<c:${tag}>[\\s\\S]*?</c:${tag}>`)) || [''])[0]).matchAll(/<c:pt idx="\d+">\s*<c:v>([^<]*)<\/c:v>/g)].map(m => m[1]);
  const series = chartXml.match(/<c:ser>[\s\S]*?<\/c:ser>/g), cats = pts(series[0], 'cat'), vals = series.map(x => pts(x, 'val'));
  const str = (ref, t) => `<c r="${ref}" t="inlineStr"><is><t>${t}</t></is></c>`, col = i => String.fromCharCode(66 + i);
  const rows = [str('A1', 'Category') + series.map((x, i) => str(col(i) + 1, pts(x, 'tx')[0])).join(''), ...cats.map((c, r) => str('A' + (r + 2), c) + vals.map((v, i) => `<c r="${col(i)}${r + 2}"><v>${v[r]}</v></c>`).join(''))];
  const H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', PR = 'http://schemas.openxmlformats.org/package/2006', CT = 'application/vnd.openxmlformats-officedocument.spreadsheetml', o = { createFolders: false }, w = new JSZip();
  w.file('[Content_Types].xml', `${H}<Types xmlns="${PR}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${CT}.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="${CT}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="${CT}.styles+xml"/></Types>`, o);
  w.file('_rels/.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/officeDocument" Target="xl/workbook.xml"/></Relationships>`, o);
  w.file('xl/workbook.xml', `${H}<workbook xmlns="${M}" xmlns:r="${R}"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>`, o);
  w.file('xl/_rels/workbook.xml.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${R}/styles" Target="styles.xml"/></Relationships>`, o);
  w.file('xl/styles.xml', `${H}<styleSheet xmlns="${M}"><fonts count="1"><font><sz val="11"/><name val="Arial"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="1"><xf xfId="0"/></cellXfs></styleSheet>`, o);
  w.file('xl/worksheets/sheet1.xml', `${H}<worksheet xmlns="${M}"><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r}</row>`).join('')}</sheetData></worksheet>`, o);
  return w.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

(async () => {
  await p.writeFile({ fileName: OUT });
  const z = await JSZip.loadAsync(fs.readFileSync(OUT)); // pptxgenjs cannot write theme colors, so set them here
  for (const f of Object.keys(z.files).filter(f => /^ppt\/theme\/theme\d+\.xml$/.test(f))) {
    let x = await z.file(f).async('string'); const { name, ...cols } = THEME;
    x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="${name}">` + ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'].map(k => `<a:${k}><a:srgbClr val="${cols[k]}"/></a:${k}>`).join('') + '</a:clrScheme>');
    z.file(f, x); }
  const dropFolders = zip => Object.keys(zip.files).filter(f => zip.files[f].dir).forEach(f => { delete zip.files[f]; });
  // pptxgenjs points bar and line charts at a third axis that it never declares
  for (const f of Object.keys(z.files).filter(f => /^ppt\/charts\/chart\d+\.xml$/.test(f))) {
    const x = await z.file(f).async('string'), known = new Set([...x.matchAll(/<c:(?:cat|val|ser|date)Ax>\s*<c:axId val="(\d+)"/g)].map(m => m[1]));
    // Keynote rejects the workbook pptxgenjs embeds and then draws no chart, so write a minimal one from the same data
    const rel = await z.file(f.replace('charts/', 'charts/_rels/') + '.rels').async('string');
    z.file('ppt/embeddings/' + rel.match(/embeddings\/([^"]+\.xlsx)/)[1], await workbook(x));
    z.file(f, x.replace(/<c:axId val="(\d+)"\/>/g, (m, id) => known.has(id) ? m : '')); }
  // pptxgenjs can give two shapes on a slide the same id
  for (const f of Object.keys(z.files).filter(f => /^ppt\/slides\/slide\d+\.xml$/.test(f))) {
    let n = 0; z.file(f, (await z.file(f).async('string')).replace(/(<p:cNvPr id=")\d+"/g, (m, a) => `${a}${++n}"`)); }
  dropFolders(z);
  fs.writeFileSync(OUT, await z.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' })); console.log('wrote', OUT);
})();
