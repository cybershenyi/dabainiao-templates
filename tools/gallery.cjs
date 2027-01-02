// Run after index.py. Only use Android's finished preview, including the frame shadow.
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp');
process.chdir(path.resolve(__dirname,'..'));
const {templates,categories}=require('../catalog.json');
const start='<!-- gallery:start -->',end='<!-- gallery:end -->';
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
async function main(){
 const doc=fs.readFileSync('README.md','utf8');
 if(!doc.includes(start)||doc.indexOf(end)<doc.indexOf(start))throw Error('Missing gallery markers');
 const groups=categories.map(c=>({...c,rows:templates.filter(t=>t.category===c.id)}));
 const nav=groups.map(c=>'['+c.name+' '+c.rows.length+'](#'+c.name+')');
 const out=[start,'','## 水印图鉴','',nav.join(' · '),'',
  '共 **'+categories.length+' 类、'+templates.length+' 款**。点缩略图查看完整的 PNG 预览，点名称查看模板配置。搜索 `2`、`xm1` 或 `Y01`，分别可以找到 002、XM01 和 Y01。','',
  '缩略图使用公共景点和示例内容，只展示主水印。支持右下角角标的模板会沿用同一分类上次选好的角标，首次使用的模板也一样。',''];
 fs.mkdirSync('gallery',{recursive:true});
 for(const group of groups){
  out.push('### '+group.name,'');
  for(const r of group.rows){
   const img=sharp(r.thumbnail);
   r.label=escape(r.displayName||r.name);if(!r.number)throw Error('Missing display number '+r.id);
   r.file='gallery/'+r.id+'.webp';
   await img.resize({width:640,withoutEnlargement:true}).webp({quality:93,smartSubsample:true}).toFile(r.file);
  }
  // Choose the visible set in app order before grouping cards by their shape.
  const limit=group.id==='day'?group.rows.findIndex(t=>t.id==='mark6152'):3;
  if(limit<1)throw Error('Check gallery boundary: '+group.id);
  const first=group.rows.slice(0,limit);
  const rest=group.rows.filter(r=>!first.includes(r));
  table(first);
  if(rest.length){
   out.push('<details>','<summary>展开更多'+group.name+'水印（'+rest.length+' 款）</summary>','');
   table(rest);
   out.push('</details>','');
  }
  out.push('[返回分类](#水印图鉴)','');
 }
 function table(rows){
  out.push('<table>');

  const cols=3;
  for(let i=0;i<rows.length;i+=cols){
   const row=rows.slice(i,i+cols);
   out.push('<tr>');
   for(const r of row){
    out.push('<td align="center" valign="middle" width="33%"><a href="'+r.thumbnail+'"><img src="'+r.file+'" width="280" alt="'+r.number+' '+r.label+'"></a></td>');
   }
   out.push('</tr>','<tr>');
   for(const r of row)out.push('<td align="center"><a href="'+r.template+'"><code>'+r.number+'</code> '+r.label+'</a></td>');
   out.push('</tr>');
  }
  out.push('</table>','');
 }
 out.push(end);
 const updated=doc.slice(0,doc.indexOf(start))+out.join('\n')+doc.slice(doc.indexOf(end)+end.length);
 fs.writeFileSync('README.md',updated);
}
main().catch(e=>{console.error(e);process.exitCode=1});
