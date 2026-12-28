// Browser test for the learner pages. Run: python3 -m http.server 8766 (repo root), then node tools/tests/learner_site.js
// Nothing is sent to the real database: every request to Supabase and the email service is caught here.
const { chromium } = require('playwright'); const assert = require('assert'); const fs = require('fs'); const path = require('path');
const BASE = 'http://localhost:8766', SHOT = process.env.SHOT || '';
(async () => {
  // 1. every internal link points at a page that exists; every page ends with the DriveSQ owner line
  const root = path.resolve(__dirname, '../..'); const pages = [];
  (function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (f.startsWith('.') || f === 'node_modules' || f === 'tools') continue; if (fs.statSync(p).isDirectory()) walk(p); else if (f === 'index.html') pages.push(p); } })(root);
  let links = 0;
  for (const p of pages) {
    const s = fs.readFileSync(p, 'utf8');
    assert.ok(/Owned by <a href="https:\/\/www\.drivesq\.co\.uk\/">DriveSQ<\/a>/.test(s), 'owner line missing: ' + p);
    for (const m of s.matchAll(/href="(\/[^"#?]*)/g)) { links++; const t = path.join(root, m[1]); assert.ok(fs.existsSync(t.endsWith('/') ? path.join(t, 'index.html') : t), 'broken link ' + m[1] + ' in ' + p); }
    if (!p.includes('for-schools')) { assert.strictEqual((s.match(/<h1/g) || []).length, 1, 'one h1: ' + p); assert.ok(/href="\/terms\/"/.test(s), 'terms link missing: ' + p); assert.ok(/2 hours minimum|2-hour minimum/.test(s), '2-hour minimum missing: ' + p); JSON.parse(s.match(/<script type="application\/ld\+json">(.*?)<\/script>/s)[1]); assert.ok(s.length < 150000, 'page too heavy: ' + p); }
  }
  console.log('pages', pages.length, 'internal links checked', links);

  const b = await chromium.launch(); const errs = [];
  async function open(url, vw) {
    const ctx = await b.newContext({ viewport: vw || { width: 1280, height: 900 } }); const p = await ctx.newPage(); const sent = [];
    p.on('pageerror', e => errs.push(url + ': ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/fonts\.g|ERR_|Failed to load resource/.test(m.text())) errs.push(url + ': ' + m.text()); });
    await p.route(/supabase\.co|formspree\.io/, r => { sent.push({ url: r.request().url(), body: r.request().postData() || '' }); r.fulfill({ status: 201, body: '{}' }); });
    await p.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
    await p.goto(BASE + url, { waitUntil: 'load' }); return { p, sent, ctx };
  }
  // 2. the booking flow on a town page
  { const { p, sent } = await open('/driving-lessons/manchester/didsbury/');
    await p.fill('#bkPc', 'wn1 1aa'); await p.click('#bkCheck'); assert.ok(/do not cover WN1 \(Wigan\)/.test(await p.textContent('#bkPcMsg')), 'Wigan refused');
    assert.ok(await p.isHidden('#bkGo2'));
    await p.fill('#bkPc', 'hello'); await p.click('#bkCheck'); assert.ok(/does not look like a postcode/.test(await p.textContent('#bkPcMsg')));
    await p.fill('#bkPc', 'm20'); await p.click('#bkCheck'); let t = await p.textContent('#bkPcMsg'); assert.ok(/Yes, we cover M20 \(Didsbury\)/.test(t) && /full postcode/.test(t) && /West Didsbury/.test(t), t);
    await p.fill('#bkPc', 'm202ab'); await p.click('#bkCheck'); assert.strictEqual(await p.inputValue('#bkPc'), 'M20 2AB'); await p.click('#bkGo2');
    await p.click('#bkGo3'); assert.ok(/choose one option/.test(await p.textContent('#bkMsg2')));
    await p.click('#bk label.opt:has(input[name=gear][value="Automatic"])'); await p.click('#bk label.opt:has(input[name=lesson][value="Weekly lessons"])'); await p.click('#bk label.opt:has(input[name=exp][value="Complete beginner"])');
    await p.click('#bkGo3'); await p.click('#bkGo4'); assert.ok(/type your name/.test(await p.textContent('#bkMsg3')));
    await p.fill('#bkName', 'Test Learner'); await p.fill('#bkPhone', '123'); await p.click('#bkGo4'); assert.ok(/UK phone number/.test(await p.textContent('#bkMsg3')));
    await p.fill('#bkPhone', '07700 900123'); await p.click('#bk label.opt:has(input[name=times][value="Weekend"])'); await p.fill('#bkNote', 'Female instructor please'); await p.click('#bkGo4');
    t = await p.textContent('#bkSum'); assert.ok(/Minimum lesson2 hours \(£70\)/.test(t), 'minimum shown before sending: ' + t); assert.ok(/2 hours minimum \(£70\)/.test(await p.textContent('#bk')), 'minimum on the card');
    assert.ok(/M20 2AB \(Didsbury\)/.test(t) && /Automatic/.test(t) && /Weekend/.test(t), t);
    await p.click('#bkSend'); await p.waitForSelector('.pane[data-step="5"].on');
    const row = sent.find(s => /waiting_list/.test(s.url)); assert.ok(row, 'booking sent to admin'); const j = JSON.parse(row.body);
    assert.strictEqual(j.student_name, 'Test Learner'); assert.strictEqual(j.postcode, 'M20 2AB'); assert.strictEqual(j.lesson_type, 'Automatic'); assert.strictEqual(j.status, 'waiting');
    assert.ok(/^\[WEB\]\[PULLAWAY\]/.test(j.notes) && /\nSource: PullAway SEO page\n/.test(j.notes) && /Landing: pullaway\.co\.uk\/driving-lessons\/manchester\/didsbury\//.test(j.notes) && /Lesson: Weekly lessons/.test(j.notes) && /Female instructor please/.test(j.notes), j.notes);
    assert.ok(sent.some(s => /formspree/.test(s.url)) && sent.some(s => /send-push/.test(s.url)), 'email and phone alert sent');
    assert.ok(/Thank you, Test/.test(await p.textContent('.pane.on')));
    console.log('booking notes:\n' + j.notes); }
  // 3. a robot that fills the hidden field sends nothing
  { const { p, sent } = await open('/'); await p.fill('#bkPc', 'BL1 1AA'); await p.click('#bkCheck'); await p.click('#bkGo2');
    for (const [n, v] of [['gear', 'Manual'], ['lesson', 'Intensive course'], ['exp', 'Test booked']]) await p.click(`#bk label.opt:has(input[name=${n}][value="${v}"])`);
    await p.click('#bkGo3'); await p.fill('#bkName', 'Bot'); await p.fill('#bkPhone', '07700900000'); await p.evaluate(() => { document.getElementById('bkWeb').value = 'x'; }); await p.click('#bkGo4'); await p.click('#bkSend');
    await p.waitForTimeout(300); assert.strictEqual(sent.length, 0, 'robot booking not sent'); }
  // 4. postcode page pre-fills its district; layout has no sideways scroll on a phone; animations run
  for (const url of ['/automatic-driving-lessons/bolton/', '/driving-lessons/manchester/withington/', '/driving-lessons/postcode/m20/', '/guides/', '/guides/manual-or-automatic/', '/about/', '/hard-junctions/', '/hard-junctions/bolton/', '/pass-stories/', '/learning-hub/', '/greater-manchester-driving-test-report/', '/driving-test-centres/compare/bolton-or-bury/', '/guides/roundabouts-for-learners/', '/learner-tools/', '/learner-tools/pass-rate-explorer/', '/learner-tools/test-centre-finder/', '/learner-tools/when-could-i-pass/', '/learner-tools/stopping-distance-calculator/', '/learner-tools/show-me-tell-me/', '/learner-tools/manual-or-automatic-quiz/', '/learner-tools/highway-code-quiz/', '/drivesq-portal/', '/driving-lesson-cost-calculator/', '/am-i-ready-for-my-driving-test/', '/driving-lessons/near/royal-bolton-hospital/', '/driving-test-centres/for/didsbury/', '/driving-test-centres/bolton/best-time/', '/automatic-driving-lessons/manchester/didsbury/', '/become-a-driving-instructor/', '/guides/stopping-distances/', '/driving-lessons-in-urdu/', '/driving-lessons-in-punjabi/bolton/', '/guides/trams-and-bus-lanes-manchester/', '/driving-lessons/bolton/halliwell/', '/student-driving-lessons/university-of-salford/', '/pass-plus/', '/', '/driving-lessons/bolton/', '/driving-lessons/bolton/horwich-blackrod/', '/driving-lessons/postcode/bl1/', '/driving-test-centres/bolton/', '/driving-test-centres/', '/automatic-driving-lessons/', '/prices/', '/for-schools/']) {
    for (const vw of [{ width: 390, height: 800 }, { width: 1280, height: 900 }]) {
      const { p, ctx } = await open(url, vw);
      const over = await p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); assert.ok(over <= 1, 'sideways scroll ' + over + 'px on ' + url + ' at ' + vw.width);
      if (url.includes('/postcode/')) assert.strictEqual((await p.inputValue('#bkPc')).trim(), url.split('/')[3].toUpperCase());
      if (url !== '/for-schools/') {
        await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { window.scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 90)); } window.scrollTo({ top: document.body.scrollHeight, behavior: 'instant' }); });
        await p.waitForFunction(() => ![...document.querySelectorAll('.rv')].some(e => !e.classList.contains('in')), null, { timeout: 4000 }).catch(() => {});   // scrolling is instant because the site's smooth scrolling would still be moving
        const hid = await p.evaluate(() => [...document.querySelectorAll('.rv')].filter(e => !e.classList.contains('in')).length); assert.strictEqual(hid, 0, 'sections still hidden on ' + url);
        if (vw.width < 500) assert.ok(await p.evaluate(() => document.getElementById('mbar').classList.contains('on')), 'phone bar shows after scrolling');
      }
      if (SHOT) { await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(250); await p.screenshot({ path: `${SHOT}/${url.replace(/\W+/g, '_') || 'home'}_${vw.width}.png`, fullPage: vw.width > 500 ? false : false }); }
      await ctx.close();
    }
  }
  await b.close(); console.log('page errors:', errs.length ? errs.join('\n') : 'none'); assert.strictEqual(errs.length, 0); console.log('learner_site: all passed');
})().catch(e => { console.error(e); process.exit(1); });
