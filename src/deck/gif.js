// Turns AI-evals-playbook.pptx into AI-evals-playbook.gif. Run from the repo root:
//   node src/deck/gif.js              export the slides with Keynote (macOS)
//   node src/deck/gif.js slides.pdf   use a PDF you exported from PowerPoint or another app
// Needs pdftoppm (Poppler) and ffmpeg.
const { execFileSync } = require('child_process'), fs = require('fs'), os = require('os'), path = require('path'), JSZip = require('jszip');
const DECK = 'AI-evals-playbook.pptx', OUT = 'AI-evals-playbook.gif', SECONDS = 4, WIDTH = 1000, DPI = 150;
const FFMPEG = 'Install ffmpeg, for example: brew install ffmpeg';
const KEYNOTE = ['/Applications/Keynote Creator Studio.app', '/Applications/Keynote.app'].find(a => fs.existsSync(a));

const run = (cmd, args, hint, timeout) => {
  try { return execFileSync(cmd, args, { encoding: 'utf8', timeout, stdio: ['ignore', 'pipe', 'inherit'] }); }
  catch (e) { throw new Error(e.code === 'ENOENT' ? `${cmd} not found. ${hint}` : e.code === 'ETIMEDOUT' ? `${cmd} timed out. ${hint}` : `${cmd} failed. ${hint}`); }
};

// Keynote writes chart numbers in the computer's regional format, such as 91,8%. The deck is in English, so redraw those labels as 91.8%.
async function fixDecimals(pdf, tmp, pages) {
  const html = run('pdftotext', ['-bbox', pdf, '-'], 'Install Poppler, for example: brew install poppler'), k = DPI / 72;
  const todo = html.split('<page ').slice(1).map((page, i) => ({ file: path.join(tmp, pages[i]), labels:
    [...page.matchAll(/xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(\d+,\d+%)</g)].map(m => ({ box: m.slice(1, 5).map(v => v * k), text: m[5] })) })).filter(p => p.labels.length);
  if (!todo.length) return;
  const { chromium } = require('playwright');
  let browser; try { browser = await chromium.launch(); } catch (e) { browser = await chromium.launch({ channel: 'chrome' }); }
  try {
    const tab = await browser.newPage();
    for (const { file, labels } of todo) {
      const png = await tab.evaluate(async ({ src, labels }) => {
        const img = new Image(); img.src = src; await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
        const g = c.getContext('2d'); g.drawImage(img, 0, 0);
        for (const { box: [l, t, r, b], text } of labels) {
          const x = Math.floor(l), y = Math.floor(t), w = Math.ceil(r) - x, h = Math.ceil(b) - y, px = g.getImageData(x, y, w, h).data;
          const digits = text.indexOf(','); g.font = '100px Arial'; // the first digits sit on the baseline; the comma hangs below it
          const size = 100 * (r - l) / g.measureText(text).width, end = Math.max(1, Math.floor(l - x + digits * size * 0.55));
          let bottom = 0; for (let j = 0; j < h; j++) for (let i = 0; i < end; i++) if (px[(j * w + i) * 4] < 128) bottom = j + 1;
          const [R, G, B] = g.getImageData(x, y, 1, 1).data;
          g.fillStyle = `rgb(${R},${G},${B})`; g.fillRect(x, y, w, h);
          g.fillStyle = '#141A26'; g.font = `${size}px Arial`; g.fillText(text.replace(',', '.'), l, y + bottom);
        }
        return c.toDataURL('image/png').split(',')[1];
      }, { src: 'data:image/png;base64,' + fs.readFileSync(file).toString('base64'), labels });
      // The browser adds transparency and color data. ffmpeg drops slides when the format changes midway, so match the other images.
      fs.writeFileSync(file + '.tmp', Buffer.from(png, 'base64'));
      run('ffmpeg', ['-v', 'error', '-y', '-f', 'png_pipe', '-i', file + '.tmp', '-pix_fmt', 'rgb24', '-map_metadata', '-1', '-f', 'image2pipe', '-c:v', 'ppm', file + '.ppm'], FFMPEG);
      run('ffmpeg', ['-v', 'error', '-y', '-i', file + '.ppm', '-pix_fmt', 'rgb24', file], FFMPEG);
    }
  } finally { await browser.close(); }
}

function keynote(deck, pdf) {
  // Opens our temporary copy, exports it and closes only that document
  run('open', ['-g', '-a', KEYNOTE, deck], 'Open Keynote once by hand, then try again.', 30000);
  run('osascript', ['-e', `on run argv
    using terms from application "${KEYNOTE}"
      tell application "${KEYNOTE}"
        with timeout of 45 seconds
          set d to missing value
          repeat 40 times
            try -- Keynote raises an error while no document matches yet
              set found to (documents whose name starts with (item 1 of argv))
              if (count of found) > 0 then
                set d to item 1 of found
                exit repeat
              end if
            end try
            delay 0.5
          end repeat
          if d is missing value then error "Keynote did not open the deck"
          try
            export d to (POSIX file (item 2 of argv)) as PDF
          on error msg
            close d saving no
            error msg
          end try
          close d saving no
        end timeout
      end tell
    end using terms from
  end run`, path.basename(deck, '.pptx'), pdf], 'Allow your terminal to control Keynote in System Settings > Privacy & Security > Automation, close any dialog open in Keynote, or pass a PDF of the slides.', 75000);
}

(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'evals-gif-'));
  try {
    const zip = await JSZip.loadAsync(fs.readFileSync(DECK));
    const slides = Object.keys(zip.files).filter(f => /^ppt\/slides\/slide\d+\.xml$/.test(f)).length;
    let pdf = process.argv[2];
    if (!pdf) {
      if (!KEYNOTE) throw new Error('Keynote not found. Export the deck to PDF from another app, then run: npm run gif -- slides.pdf');
      const copy = path.join(tmp, path.basename(tmp) + '.pptx'); pdf = path.join(tmp, 'slides.pdf');
      fs.copyFileSync(DECK, copy);
      keynote(copy, pdf);
    }
    run('pdftoppm', ['-r', String(DPI), '-png', pdf, path.join(tmp, 'page')], 'Install Poppler, for example: brew install poppler');
    const pages = fs.readdirSync(tmp).filter(f => /^page-\d+\.png$/.test(f)).sort((a, b) => parseInt(a.slice(5)) - parseInt(b.slice(5)));
    if (pages.length !== slides) throw new Error(`The PDF has ${pages.length} pages but the deck has ${slides} slides. Export the current deck again.`);
    await fixDecimals(pdf, tmp, pages);
    pages.forEach((f, i) => fs.renameSync(path.join(tmp, f), path.join(tmp, `s${String(i).padStart(3, '0')}.png`)));
    const gif = path.join(tmp, 'out.gif');
    run('ffmpeg', ['-v', 'error', '-y', '-framerate', `1/${SECONDS}`, '-i', path.join(tmp, 's%03d.png'), '-vf',
      `scale=${WIDTH}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle`,
      '-r', '1', '-loop', '0', gif], FFMPEG);
    const length = Math.round(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', gif], 'It comes with ffmpeg.'));
    if (length !== slides * SECONDS) throw new Error(`The GIF is ${length} seconds long instead of ${slides * SECONDS}, so some slides are missing.`);
    fs.copyFileSync(gif, OUT);
    console.log(`wrote ${OUT}: ${slides} slides, ${slides * SECONDS} seconds, ${(fs.statSync(OUT).size / 1e6).toFixed(1)} MB`);
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
})().catch(e => { console.error(e.message); process.exit(1); });
