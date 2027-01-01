// Photo version: a still from the explainer video with a signed note. Run: node build-photo.js
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const b64 = f => fs.readFileSync(path.join(__dirname, f)).toString('base64');
const html = (H, ph, scale, top, pad) => `<style>
@font-face{font-family:Fr;src:url(data:font/woff2;base64,${b64('fonts/fraunces-latin-full-normal.woff2')});font-weight:100 900}
@font-face{font-family:Fr;font-style:italic;src:url(data:font/woff2;base64,${b64('fonts/fraunces-latin-full-italic.woff2')});font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:1080px;height:${H}px;background:#faf6ee;color:#0b2545;overflow:hidden}
.ph{height:${ph}px;background:url(data:image/png;base64,${b64('portrait.png')}) 54% ${-top}px/${1080*scale}px auto no-repeat}
.t{padding:${pad}px 72px 0}
h1{font:500 150px/1 Fr;letter-spacing:-.025em;white-space:nowrap}
p{font:400 38px/1.42 Inter;margin-top:26px;color:#2c4160}
.s{margin-top:28px;font:400 34px/1.2 Inter;color:#2c4160}.s b{font:italic 500 50px/1 Fr;color:#0b2545;margin:0 10px 0 6px}
</style><div class="ph"></div><div class="t"><h1>Happy New Year</h1>
<p>Wishing you and your family a happy, healthy 2027,<br>and a home you love coming back to.</p>
<div class="s">From <b>Arju Saini,</b>Mortgage Broker</div></div>`;
(async () => {
  const b = await chromium.launch();
  for (const [n, H, ...a] of [['post-1080x1350',1350,870,1.2,390,40],['story-1080x1920',1920,1210,1.15,190,50]]) {
    const p = await b.newPage({ viewport: { width: 1080, height: H } });
    await p.setContent(html(H, ...a)); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(__dirname, `happy-new-year-2027-photo-${n}.png`) });
  }
  await b.close();
})();
