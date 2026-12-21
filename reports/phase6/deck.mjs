import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
const {Presentation,PresentationFile}=await import(pathToFileURL(process.env.NODE_PATH+'/@oai/artifact-tool/dist/artifact_tool.mjs'))
const pres=Presentation.create({slideSize:{width:1280,height:720}})
const read=f=>fs.readFileSync('outputs/tables/'+f,'utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(','))
const m=read('by_period.csv').filter(r=>r[0].startsWith('2017'))
const models=read('phase4/search.csv'), imp=read('phase4/importance.csv')
const h=JSON.parse(fs.readFileSync('outputs/tables/phase4/final.json')).locked
const blue='#194BD9',ink='#132342',muted='#425675',white='#FFFFFF'
let s,idx=0
function txt(t,x,y,w,h,pt=20,bold=false,color=ink){
 const a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}})
 a.text=t;a.text.style={typeface:'Arial',fontSize:pt+'pt',bold,color,verticalAlignment:'middle',insets:{top:0,right:0,bottom:0,left:0},wrap:'square',autoFit:'none'}
}
function page(title,note,source,dark=false){
 s=pres.slides.add();idx++;s.background.fill=dark?ink:white
 if(title)txt(title,64,35,1160,86,32,true,dark?white:ink)
 txt('DeliverAI     /     Olist Brazil',64,655,600,36,13,false,dark?'#C4D7FF':muted)
 txt(String(idx).padStart(2,'0'),1175,655,65,36,13,true,dark?white:blue)
 s.speakerNotes.text=note+'\n\nEvidence: '+source
}
function rows(items){
 items.forEach(([label,body],i)=>{const y=154+i*154;txt(label,64,y,373,118,23,true,blue);txt(body,465,y,744,118,21,false,ink)})
}
function side(big,body,extra=''){
 txt(big,864,185,353,100,34,true,blue);txt(body,864,294,353,167,20,true);txt(extra,864,474,353,144,16,false,muted)
}
function chart(title,cats,vals,series,kind='bar'){
 txt(title,64,139,770,52,18,true)
 s.charts.add(kind,{position:{left:60,top:211,width:760,height:395},categories:cats,series:[{name:series,values:vals,fill:blue}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered'},yAxis:{min:0,majorGridlines:{fill:'#DEE5F1',width:1,style:'solid'}},dataLabels:{showValue:true,position:kind==='bar'?'outEnd':'above'}})
}
function screenshot(file,w,h){
 const width= Math.min(766,470*w/h)
 s.images.add({blob:fs.readFileSync('7. Prototype/screenshots/'+file+'.png'),contentType:'image/png',alt:'DeliverAI '+file+' screen',fit:'contain',position:{left:60,top:142,width,height:width*h/w}})
}
const archive='Olist (2021), https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce'
page('', 'Start with the promise that a customer sees when placing an order. The project asks whether that information can help staff decide which records deserve a closer look before dispatch.',archive,true)
txt('DeliverAI',72,77,1080,130,60,true,white)
txt('Predicting E-commerce Delivery Delays Using Machine Learning and Explainable Data Analytics',76,235,1130,195,32,true,white)
txt('Taron Avagyan     /     Machine Learning',78,485,1100,70,22,false,'#C4D7FF')
page('What should a delivery alert mean?','A customer may care about an unexpected delay, but a positive timing comment may also praise an early delivery. The language counts motivate a question. They cannot validate an intervention. The research instruments remain unadministered.','1. Research/review-counts.md and review-notes.md. '+archive)
rows([['Customer experience','599 of 1,694 early review messages mentioned timing. Some praised early delivery.'],['Decision at checkout','Can staff use the original promise to identify orders worth checking before dispatch?'],['Scope of evidence','Public reviews and published surveys inform the design. No original interviews or survey responses exist.']])
page('One completed order contributes one outcome','Aggregate line items before joining. A late order has a receipt date strictly after its original estimated calendar date. Comparing exact timestamps would mislabel 450 development orders.','reports/phase2.md and data/manifest.json. '+archive)
rows([['99,441 orders','Nine tables cover orders, items, customers, sellers, products, payments, reviews and reference data.'],['55,121 purchases','The development window closes before 12 February 2018. Some later orders fall outside both analysis windows.'],['49,791 eligible orders','Keep completed deliveries with valid dates, a promise of 0 to 65 days and a known outcome before the cutoff.']])
page('Late deliveries rose sharply in November 2017','November recorded 892 late orders out of 7,274. October recorded 187 out of 4,475. These descriptive data cannot identify a holiday or carrier effect. The development cutoff also favors faster deliveries near its end.','outputs/tables/by_period.csv. Development purchases only.')
chart('Late deliveries by purchase month (%)','Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' '),m.map(r=>+(100*r[7]).toFixed(1)),'Late share (%)')
side('12.26%','November’s late share rose from 4.18% in October.','Across all development dates, 2,487 of 49,791 orders arrived late (4.99%).')
page('The first models missed every validation delay','At 0.50 the five calendar baselines generated zero true positives. They could only distinguish purchase months and weekdays. The later comparison changes training eligibility as well as inputs, so tuning alone cannot explain the difference.','outputs/tables/phase3/comparison.csv and confusion_totals.csv')
rows([['94.99% accuracy','The dummy classifier achieved this average across validation periods by always predicting on time.'],['0 of 2,026','At the 0.50 threshold, every calendar model missed every late order in validation.'],['Revised question','What can we learn if the archive preserves the destination and delivery promise at checkout?']])
page('How the model scores an order','Read the process from checkout to review. The pipeline learns imputation, scaling and categories within the training fold. At inference all fields are mandatory. The original promise must remain unchanged.','outputs/models/deliverai_v1/manifest.json and src/predict.py')
rows([['1    Checkout inputs','Destination state and purchase weekday identify the context. The original promise sets the number of days available.'],['2    Transformation','Standardize the promised days. Turn state and weekday into separate indicator columns.'],['3    Risk score','Logistic regression combines the inputs. The application flags scores at or above 0.04068014, rounded here.']])
for (const y of [265,419]) txt('↓',68,y,50,48,26,true,blue)
page('Each validation window follows its training data','The split uses purchase time. Training also requires an observed receipt and more than 45 days since purchase. Expanding folds share training history, which limits independence. The test period never contributes to selection.','outputs/tables/phase4/cv.csv and outputs/tables/phase3/cohorts.csv')
rows([['Jun to Aug 2017','6,728 training orders preceded 10,177 validation orders.'],['Aug to Nov 2017','15,908 training orders preceded 12,182 validation orders.'],['Nov 2017 to Feb 2018','27,225 training orders preceded 15,710 validation orders. The final window has less follow-up.']])
page('Logistic regression led on average precision','Show the highest mean AP per family across 14 candidates. The weighted logistic run was nearly tied but had poorer Brier error and recall. The weighted forest achieved slightly higher F1 at a greater fit cost. The small AP difference does not prove superiority.','outputs/tables/phase4/search.csv. Saito and Rehmsmeier (2015), https://doi.org/10.1371/journal.pone.0118432')
chart('Best mean validation AP in each family',['Dummy','Tree','Gradient boost','Random forest','Logistic'],['Dummy','Tree','Boosting','Forest','Logistic'].map(n=>+Math.max(...models.filter(r=>r[0]===n).map(r=>+r[2])).toFixed(4)),'Average precision')
side('0.08523','The unweighted logistic model also led on ROC AUC at 0.63119.','The dummy averaged 0.05006 AP. Only three validation windows inform the comparison.')
page('The alert rule stayed fixed during testing','Maximize F1 over distinct pooled validation scores, resolving ties toward the higher cutoff. This rule lacks a staffing or financial objective. The archived refit predates test access.','outputs/models/deliverai_v1/lock.json, manifest.json and holdout_started.json')
rows([['Threshold','Pooled validation F1 peaked at a score cutoff of 0.04068014, rounded here.'],['Final fit','43,289 eligible development orders supported the final fit with the same preprocessing and settings.'],['Independent test','24,174 eligible purchases from 12 February to 27 May 2018 formed the one-time holdout.']])
page('Most alerts concerned deliveries that arrived on time','Read the confusion counts by actual outcome. Precision asks how many alerts identify a delay. Recall asks how many late orders the model catches. False alarms would consume staff time.','outputs/tables/phase4/final.json, locked rule')
chart('Holdout orders by outcome',['Correct alerts','False alerts','Missed delays','Correct nonalerts'],[h.tp,h.fp,h.fn,h.tn],'Orders')
side('76.26%','The model caught 2,155 of 2,826 late orders.','Only 14.60% of alerts were correct. F1 reached 0.2451 and accuracy was 45.08%.')
page('Ranking improved on chance, but scores ran low','The same-period dummy AP equals the late share. Never read the higher test AP versus development as improvement over time. Calibration bins compare average scores with observed fractions. We made no post-test correction.','outputs/tables/phase4/final.json and calibration.csv')
rows([['0.2214 AP','The constant baseline scored 0.1169. The model ranked late orders above on-time orders with ROC AUC of 0.6701.'],['0.0568 mean score','The observed late fraction reached 0.1169. Every score group underestimated the observed fraction.'],['Practical meaning','The score can rank cases. Interpreting it as a reliable chance of delay would mislead users.']])
page('Destination mattered most to the ranking','Each shuffle breaks one feature association. Across folds, eight repeats per field measured the average loss in AP. Geography can proxy service mix. The holdout state comparison describes unequal errors and cannot identify causes.','outputs/tables/phase4/importance.csv and groups.csv')
chart('Mean decrease in validation AP after shuffling',['State','Promised days','Weekday'],imp.map(r=>Number(Number(r[1]).toFixed(5))),'AP loss')
side('644 of 646','The alert rule caught almost every delay in Rio de Janeiro state.','In Minas Gerais it caught just 33 of 310. Staff should avoid using destination as a penalty.')
page('The dashboard separates history from testing','The dashboard opens on 2017. Select All dates, Rio de Janeiro and Bed bath table to reproduce 96 delays in 775 completed orders. Reset to the original filters. The model page displays archived holdout summaries separately.','7. Prototype/screenshots/overview.png and tests/prototype.cjs')
screenshot('overview',1440,1100);side('43,335','The default view covers completed orders from 2017.','A user can filter by period, destination or dominant product category.')
page('A flag prompts a check of the original promise','The screenshot shows São Paulo, Friday and 20 days. Tuesday with the same state and window gives 0.039552, below the cutoff. Both examples exist in the development data. Changing a weekday is not an intervention.','7. Prototype/screenshots/assessment.png and src/predict.py')
screenshot('assessment',1440,930);side('0.047150','The Friday example crosses the review threshold.','The application sends no messages and cannot confirm a delay.')
page('What would justify a field trial?','Close with the evidence boundary. Ranking adds some information, but operating costs, false alarms and state disparities remain serious concerns. The student must review and defend the work independently. Codex assisted with the code, analysis and materials.','reports/phase4.md and Tools used.docx',true)
txt('Keep the prototype for academic review.',66,172,1130,105,32,true,white)
txt('Verify that checkout records preserve the original promise. Test on newer orders and measure how many cases staff can review.',68,296,1090,152,23,false,'#D7E6FF')
txt('Interview operators before proposing any customer contact.',68,493,1110,90,21,true,white)
await (await PresentationFile.exportPptx(pres)).save('reports/presentation.pptx')

