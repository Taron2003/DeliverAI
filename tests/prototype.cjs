// Optional browser check. Run with Playwright available on NODE_PATH and Chrome installed.
const {chromium} = require('playwright');
const fs = require('fs');
const dir = process.env.DELIVERAI_SHOTS || '7. Prototype/screenshots';
fs.mkdirSync(dir, {recursive:true});
(async()=>{
 const browser = await chromium.launch({channel:'chrome', headless:true});
 try {
 const p=await browser.newPage({viewport:{width:1440,height:1100},reducedMotion:'reduce'});
 p.setDefaultTimeout(20000);
 p.on('pageerror',e=>console.error(e.message));
 const text=t=>p.getByText(t,{exact:true}).first();
 const see=async t=>{await text(t).waitFor(); console.log(t)};
 const snap=async name=>{
   await p.waitForTimeout(1250);
   await p.getByText('Reading verified project files…').waitFor({state:'hidden'});
   const overflow=await p.evaluate(()=>[...document.querySelectorAll('nav, .stMain, .summary, .ledger, .stMainBlockContainer')].filter(x=>x.scrollWidth>x.clientWidth+2).map(x=>x.className));
   if(overflow.length)throw Error('Overflow '+overflow);
   await p.screenshot({path:dir+'/'+name+'.png'});
 };
 const go=async t=>{await p.getByRole('link',{name:t,exact:true}).click()};
 const select=async(i,option)=>{
    await p.getByRole('combobox').nth(i).click();
    await p.keyboard.type(option);
    await p.waitForTimeout(300); await p.keyboard.press('Enter'); await p.waitForTimeout(450);
 };
 try {
 await p.goto('http://127.0.0.1:'+(process.env.DELIVERAI_PORT || '8502')+'/');
 await see('43,335');
 await p.locator('.js-plotly-plot').first().waitFor();
 await snap('overview');
 for(const width of [1024,820,768,320,1440]){
    await p.setViewportSize({width,height:900});
    await p.waitForTimeout(600);
    const widths=await p.locator('nav.desk,.stMain,.summary,.ledger').evaluateAll(nodes=>nodes.map(n=>n.scrollWidth-n.clientWidth));
    console.log(width,widths);
    if(widths.some(x=>x>2))throw Error('Horizontal overflow');
 }
 await p.getByRole('link',{name:'Overview'}).focus();
 await p.keyboard.press('Tab');
 if(!await p.getByRole('link',{name:'Assess order'}).evaluate(n=>n===document.activeElement&&getComputedStyle(n).outlineStyle!=='none'))throw Error('Focus missing');
 for(const name of ['Purchase period','Destination','Product category']){
    const input=p.getByRole('combobox',{name});
    await input.focus();
    if(!await input.evaluate(x=>x.clientHeight>=44 && getComputedStyle(x).outlineStyle==='solid'))throw Error('Filter focus or size');
 }
 await text('Median days').click();
 await text('Late rate').click();
 await select(0,'All dates'); await see('49,791');
 await select(1,'RJ'); await see('6,633');
 await select(2,'Bed bath table'); await p.waitForTimeout(650);
 await see('12.39%');
 console.log(await p.locator('.summary').innerText());
 await text('Reset').click(); await see('43,335');
 await p.waitForTimeout(750);
 const inputs=await p.getByRole('combobox').evaluateAll(nodes=>nodes.map(x=>x.value));
 console.log('Reset selections',inputs);
 if(inputs.join('|')!=='2017|All states|All categories')throw Error('Reset failed');
 await p.setViewportSize({width:390,height:990});
 await snap('mobile');
 await go('Assess order'); await see('Checkout details');
 const submit=()=>p.getByRole('button',{name:'Assess order'}).click();
 await submit(); await see('Complete all three checkout fields.');
 await select(0,'SP'); await select(1,'Friday');
 const lead=p.getByRole('textbox',{name:/Calendar days/});
 await lead.fill('66'); await submit(); await see('Enter a window from 0 to 65 days.');
 await lead.fill('20'); await submit(); await see('0.047150');
 await snap('mobile-order');
 await p.setViewportSize({width:1440,height:930});
 await snap('assessment');
 await select(1,'Tuesday'); await submit(); await see('0.039552');
 await go('Model analytics'); await see('Confusion matrix');
 await p.locator('.js-plotly-plot').nth(2).waitFor({state:'attached'});
 await p.setViewportSize({width:1440,height:1100});
 await snap('model');
 await p.setViewportSize({width:390,height:930});
 await snap('mobile-model');
 await go('Methodology'); await see('Responsible use');
 await p.setViewportSize({width:1440,height:1190});
 await snap('methodology');
 await go('Overview'); await see('43,335');
 } catch(e) {console.log((await p.locator('body').innerText()).slice(0,600));throw e}
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

