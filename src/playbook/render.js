// Prints build/playbook.html to AI-evals-playbook.pdf and reports any layout overflow.
const {chromium}=require('playwright');
(async()=>{
let b; try{b=await chromium.launch()}catch(e){b=await chromium.launch({channel:'chrome'})}
const p=await b.newPage({viewport:{width:794,height:1123}});
await p.goto('file://'+encodeURI(process.cwd()+'/build/playbook.html'),{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);
console.log(await p.evaluate(()=>{
 const o=['fonts '+[...new Set([...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family))]];
 document.querySelectorAll('.page').forEach((g,i)=>{
  const n=`p${i+1}`,b=g.querySelector('.body');
  if(b){const e=Math.max(...[...b.children].map(c=>c.getBoundingClientRect().bottom))-b.getBoundingClientRect().top;o.push(`${n} used ${Math.round(e)}/1000`)}
  g.querySelectorAll('.fo').forEach(f=>{const s=f.firstChild.getBoundingClientRect(),r=f.getBoundingClientRect();if(s.height>r.height+1||s.width>r.width+1)o.push(`  ${n} box overflow: ${f.textContent}`)});
  g.querySelectorAll('td,th,pre').forEach(t=>{if(t.scrollWidth>t.clientWidth+1)o.push(`  ${n} cell overflow: ${t.textContent.slice(0,40)}`)});
  g.querySelectorAll('svg text').forEach(t=>{const r=t.getBoundingClientRect(),s=t.closest('svg').getBoundingClientRect();if(r.left<s.left-1||r.right>s.right+1||r.bottom>s.bottom+2||r.top<s.top-3)o.push(`  ${n} svg text out: ${t.textContent}`)});
 });return o.join('\n')}));
await p.pdf({path:'AI-evals-playbook.pdf',preferCSSPageSize:true,printBackground:true,outline:true,tagged:true});
await b.close()})()
