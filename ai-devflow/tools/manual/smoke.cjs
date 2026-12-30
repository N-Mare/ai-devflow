// Optional, offline reader acceptance on a fresh headless Edge profile.
const {chromium} = require('playwright');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const assert = require('node:assert/strict');
const home = pathToFileURL(path.resolve(__dirname, '../../START.html')).href;
async function run() {
  const browser = await chromium.launch({
    executablePath:process.env.EDGE_PATH || 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    headless:true, args:['--no-first-run','--disable-background-networking','--disable-sync']
  });
  try {
    const page = await browser.newPage({viewport:{width:1366,height:960},locale:'zh-CN'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*',r=>r.request().url().startsWith('file:')?r.continue():r.abort());
    // Exercise copy events without touching the system clipboard.
    await page.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{
      value:{writeText:async value=>{window.lastCopy=value;}},configurable:true
    }));
    const snap=async name=>{
      if(process.env.SCREEN_DIR) await page.screenshot({path:path.join(process.env.SCREEN_DIR,name+'.png')});
    };
    page.setDefaultTimeout(4000);
    await page.goto(home);
    const $=s=>page.locator(s);
    assert.equal(await $('nav a').count(),7,errors.join(' '));
    await snap('book');
    await $('.line .copy').first().click();
    assert.equal(await page.evaluate(()=>window.lastCopy),'python -B devflow.py doctor');
    await page.keyboard.press('/');
    await $('#global').fill('Q220');
    await page.keyboard.press('Enter');
    await page.waitForURL(home+'#decisions/Q220');
    await page.waitForSelector('.entry h1');
    assert.match(await $('.entry h1').innerText(),/拾页/);
    await $('.entry .row').click();
    await page.waitForURL(home+'#sop/S18');
    await $('nav a[href="#decisions"]').click();
    await page.waitForSelector('#list .row');
    assert.equal(await $('#list .row').count(),223);
    await $('.tools select').selectOption({index:18});
    assert.equal(await $('#list .row').count(),13);
    await $('.tools input').fill('Q223');
    assert.equal(await $('#list .row').count(),1);
    await $('#list .row').click();
    await page.waitForURL(home+'#decisions/Q223');
    await page.goto(home+'#prompts/P22');
    await $('.entry .copy').click();
    assert.match(await page.evaluate(()=>window.lastCopy),/resume/);
    await page.goto(home+'#files/F03');
    await page.waitForSelector('.article table');
    assert.equal(await $('.article tbody tr').count(),12);
    await snap('report');
    await page.setViewportSize({width:390,height:844});
    await page.goto(home+'#home');
    await page.waitForSelector('#hello');
    await snap('book-mobile');
    await $('#unfold').click();
    await $('nav a[href="#files"]').click();
    await page.waitForSelector('#list .row');
    assert.equal(await $('#list .row').count(),8);
    await $('#list a').first().click();
    await page.waitForSelector('.entry h1');
    for (const target of ['home','flows/W01','decisions','sop/S10','files/F03','learn/H01','prompts/P22']) {
      await page.setViewportSize({width:320,height:690});
      await page.goto(home+'#'+target);
      await page.waitForFunction(key=>document.querySelector('nav a[aria-current]')?.hash==='#'+key,target.split('/')[0]);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),target);
    }
    assert.deepEqual(errors,[]);
    console.log('PASS Edge',browser.version(),'desktop / 390px / 320px / navigation / search / matrix / prompt / copy event / report');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});

