/* 缺口盘点：逐页扫描 8 作输出，找出「只有通用话术、没有作品专属数据」的页 */
const fs=require('fs'),vm=require('vm'),path=require('path');
const ROOT=__dirname+'/';const files=require('./_files.js')();
const stub={innerHTML:'',textContent:'',value:'',style:{},dataset:{},classList:{add(){},remove(){},toggle(){}},addEventListener(){},appendChild(){},querySelectorAll:()=>[],scrollIntoView(){}};
const ctx={console,window:{addEventListener(){},location:{hash:''},innerWidth:1280,scrollTo(){}},document:{addEventListener(){},getElementById:()=>stub,querySelector:()=>stub,querySelectorAll:()=>[],createElement:()=>stub,body:stub}};
vm.createContext(ctx);
let src=files.map(f=>fs.readFileSync(ROOT+f,'utf8')).join('\n;\n');
src+='\n;__o.PAGES=(typeof PAGES!=="undefined")?PAGES:null;__o.GAMES=(typeof GAMES!=="undefined")?GAMES:null;';
ctx.__o={};vm.runInContext(src,ctx,{filename:'bundle.js'});
const {PAGES,GAMES}=ctx.__o;
const ids=GAMES.map(g=>g.id);
const strip=s=>String(s).replace(/<[^>]+>/g,'').replace(/\s+/g,'');
const out=[];
for(const p of PAGES){
  const vis=ids.filter(id=>!p.gms||p.gms.includes(id));
  if(vis.length<2) continue;
  const texts={};
  for(const id of vis){const g=GAMES.find(x=>x.id===id);try{texts[id]=strip(p.body(g));}catch(e){texts[id]='';}}
  // 计算两两完全相同的比例
  let same=0,pairs=0;
  for(let i=0;i<vis.length;i++)for(let j=i+1;j<vis.length;j++){pairs++;if(texts[vis[i]]===texts[vis[j]])same++;}
  const ratio=pairs?same/pairs:0;
  const uniq=new Set(vis.map(id=>texts[id])).size;
  if(ratio>0.45) out.push({key:p.key,title:p.title,vis:vis.length,uniq,ratio:+ratio.toFixed(2),sizes:vis.map(id=>texts[id].length)});
}
out.sort((a,b)=>b.ratio-a.ratio);
console.log('== 多作内容高度雷同的页面（ratio=输出完全相同的作品对占比）==');
for(const o of out) console.log(String(o.ratio).padEnd(5),o.key.padEnd(14),o.title.padEnd(16),'可见'+o.vis+'作/唯一'+o.uniq+'种', '字数',o.sizes.join(','));
console.log('\n共 '+out.length+' 页');
