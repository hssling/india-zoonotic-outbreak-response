import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
import {execFileSync} from 'node:child_process';
const dir='data_local/';
for (const name of ['hold1.xlsx','hold1_return.xlsx','review-export.xlsx']) {
  try { await fs.lstat(dir+name); }
  catch (err) { if (err.code==='ENOENT') continue; throw err; }
  throw new Error('Preserving existing review file '+name);
}
const data=JSON.parse(await fs.readFile(dir+'review.json','utf8'));
const wb=Workbook.create();
const letter=n=>String.fromCharCode(65+n);
const titleColor='#133D49',teal='#146860', amber='#FFF1C9';
const specs=[];
function build(name,title,headers,widths,rows,input=0) {
  const s=wb.worksheets.add(name), last=letter(widths.length), end=rows.length+5;
  const R=a=>s.getRange(a);
  s.showGridLines=false;
  const range=R('A1:'+last+end);
  range.format.font={name:'Helvetica Neue',size:10,color:'#19343F'};
  range.format.verticalAlignment='center';
  R('A1:A'+end).format.columnWidth=2.83203125;
  widths.forEach((w,i)=>R(letter(i+1)+'1:'+letter(i+1)+end).format.columnWidth=w);
  R('B2').values=[[title]];
  R('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:titleColor};
  R('B2:'+last+'2').format.borders={bottom:{style:'thin',color:'#8CB9B8'}};
  R('B2').format.rowHeight=24;
  R('B3').values=[[name]];
  R('B3').format.font={name:'Helvetica Neue',size:10,bold:true,color:teal};
  R('A5').values=[['x']]; R('A5').format.font.color='#ACCAC6';
  const head=R('B5:'+last+'5');
  head.values=[headers];
  head.format.fill='#E3F0ED';
  head.format.font={name:'Helvetica Neue',size:10,bold:true,color:titleColor};
  head.format.horizontalAlignment='center';head.format.rowHeight=28;head.format.wrapText=true;
  const body=R('B6:'+last+end);
  body.values=rows;body.format.wrapText=true;
  for(let i=0;i<rows.length;i++){
    const r=R('B'+(6+i)+':'+last+(6+i));
    if(i%2===1)r.format.fill='#F4F8F8';
    const lines=Math.max(...rows[i].map((v,j)=>Math.ceil((String(v??'').length+1)/(widths[j]*0.86))));
    r.format.rowHeight=lines<=1?18:Math.min(160,lines*14+8);
  }
  if(input>0)R(letter(widths.length+1-input)+'6:'+last+end).format.fill=amber;
  if(name==='Sources'){
    const links=R('F6:F'+end);
    links.format.font={name:'Helvetica Neue',size:10,underline:'single',color:'#075F91'};
  }
  if(name!=='Review')s.freezePanes.freezeRows(5);
  specs.push({name,last,end});
  return s;
}
const review=build('Review','Study 13. Expected animal-side actions for author review',
 ['Item','Decision','Proposed rule','Evidence','Author decision','Corrections or row IDs'],
 [9,22,68,24,19,34],data.items.map(([id,topic,rule,ref])=>[id,topic,rule,ref,null,null]),2);
review.getRange('F6:F13').dataValidation={rule:{type:'list',values:['Accept','Revise','Unresolved']}};
review.getRange('C3').values=[['15 Dec 2026']];
review.getRange('D3').values=[['Record one batch decision at R8. Mark other rows only for exceptions.']];
review.getRange('D3').format.wrapText=true;review.getRange('D3').format.rowHeight=31;
review.getRange('B15:G20').format.font={name:'Helvetica Neue',size:10,color:titleColor};
review.getRange('B15:G15').format.fill='#E3F0ED';
review.getRange('B15').values=[['Domain definitions']];
review.getRange('B15').format.font.bold=true;
review.getRange('C16:D20').values=data.definitions;
review.getRange('C16:D20').format.wrapText=true;review.getRange('C16:D20').format.rowHeight=44;
review.getRange('C16:C20').format.font.bold=true;
const coverage=build('Coverage','First reports by proposed eligibility for scoring',
 ['Disease','Routine available','Conditional only','Neither','Interpretation'],
 [32,20,20,16,57],data.Coverage.map(r=>[r.canonical,r.routine,r.conditional_only,r.neither,
 r.neither>0?'Keep the reports without an expectation in the study flow.':'Every eligible first report has a routine expectation.']));
coverage.getRange('C3').values=[['Counts use disease and week only. No action has been coded.']];
const actions=build('Actions','Proposed expectations by report week and domain',
 ['Cell','Disease','From','Through','Domain','Proposal','Trigger','Source','Page or section','Actor','Source passage','Reason','Review point','Author correction'],
 [10,27,12,12,20,17,38,12,32,27,43,53,22,32],
 data.Actions.map(r=>[r.cell_id,r.canonical,r.start,r.end,r.domain,r.status,r.trigger,r.source,r.locator,r.actor,r.passage,r.reason,r.review,null]),1);
actions.getRange('C3').values=[['Weeks use YYYYWW. Both endpoints are included. Filter by disease, proposal or review point.']];
build('Labels','Disease dictionary for all source spellings',
 ['Label','Source spelling','Appearances','Disease','Proposal','Suspected (1 = yes)','Reason','Source','Author correction'],
 [11,44,17,28,17,16,48,35,36],data.Labels.map(r=>[r.label_id,r.name,r.appearances,r.canonical,r.decision,r.suspected,r.reason,r.source,null]),1);
build('Sources','Guidance and classification sources',
 ['Key','Issuer','Document','Edition','Public link','Access date','SHA-256'],
 [15,36,57,31,18,18,51],data.Sources.map(r=>[r.source,r.issuer,r.title,r.edition,'Open source',r.accessed,r.sha256]));
build('Search','Guidance reviewed and unsuccessful retrievals',
 ['Disease or search','National sources or file','WHO sources or attempted URL','Result','Decision basis','Review date'],
 [28,38,52,17,62,19],data.Search.map(r=>[r.topic,r.national_or_file,r.WHO_or_URL,String(r.result),r.interpretation,r.date]));
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Review!B5:G7',include:'values',tableMaxRows:3,tableMaxCols:6,maxChars:340})).ndjson);
for(const {name,last} of specs){
 const pic=await wb.render({sheetName:name,range:'A1:'+last+(name==='Review'?'20':'9'),scale:1,format:'png'});
 await fs.writeFile(dir+name+'.png',new Uint8Array(await pic.arrayBuffer()));
}
await fs.writeFile(dir+'layout.json',JSON.stringify(specs));
const out=await SpreadsheetFile.exportXlsx(wb);
const staging=await fs.mkdtemp(dir+'blank-');
const temp=staging+'/review-export.xlsx';
await out.save(temp);
await fs.copyFile(temp,dir+'review-export.xlsx',fs.constants.COPYFILE_EXCL);
await fs.unlink(temp);
await fs.rmdir(staging);
execFileSync('C:/Python314/python.exe',['src/finish_review.py'],{stdio:'inherit'});
