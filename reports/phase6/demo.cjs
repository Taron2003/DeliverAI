const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 const p=await b.newPage({viewport:{width:1440,height:810},reducedMotion:'reduce'});
 const save=async n=>{await p.waitForTimeout(850);await p.screenshot({path:'.venv/review6/'+n+'.png'})};
 const choose=async(i,v)=>{await p.getByRole('combobox').nth(i).click();await p.keyboard.type(v);await p.waitForTimeout(250);await p.keyboard.press('Enter');await p.waitForTimeout(550)};
 await p.goto('http://127.0.0.1:8502');await p.getByText('43,335',{exact:true}).waitFor();await save('overview');
 await p.getByText('Late rate',{exact:true}).first().click();await save('rate');
 await choose(0,'All dates');await choose(1,'RJ');await choose(2,'Bed bath table');await p.getByText('775',{exact:true}).first().waitFor();await save('filter');
 await p.getByRole('link',{name:'Assess order'}).click();await p.getByText('Checkout details').waitFor();await save('empty');
 await choose(0,'SP');await choose(1,'Friday');await p.getByRole('textbox',{name:/Calendar days/}).fill('20');await save('entry');
 const use=async v=>{await p.getByRole('button',{name:'Assess order'}).click();await p.getByText(v,{exact:true}).waitFor()};
 await use('0.047150');await save('fri');await choose(1,'Tuesday');await use('0.039552');await save('tue');
 await p.getByRole('link',{name:'Model analytics'}).click();await p.getByText('Confusion matrix').waitFor();await save('model')
 }finally{await b.close()}
})()
