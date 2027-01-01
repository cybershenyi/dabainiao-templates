// Run after index.py. Requires Node.js and sharp. Only updates gallery assets and the marked README section.
const fs = require('node:fs');
const path = require('node:path');
const sharp = require('sharp');
process.chdir(path.resolve(__dirname, '..'));
const {templates, categories} = require('../catalog.json');
const start = '<!-- gallery:start -->';
const end = '<!-- gallery:end -->';
const esc = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
async function main() {
  const doc = fs.readFileSync('README.md','utf8');
  if (!doc.includes(start) || doc.indexOf(end) < doc.indexOf(start)) throw Error('Missing gallery markers');
  fs.mkdirSync('gallery',{recursive:true});
  const groups = categories.map(c => ({...c, rows:templates.filter(t=>t.category===c.id)}));
  const nav = groups.map(c=>'['+c.name+' '+c.rows.length+'](#'+c.name+')');
  const out = [start,'','## 水印图鉴','',nav.join(' · '),'',
    '共 **'+templates.length+' 款**。缩略图突出水印细节，点图片看完整预览，点名称查看模板配置。编号对应模板 ID，同名款式可按编号区分。','',
    '预览使用示例内容，角标中的 DEMO 编号仅供排版参考。实际字体、字段开关和角标由客户端控制。',''];
  for(const {name,rows} of groups) {
    const cols = 2;
    out.push('### '+name,'','<table>');
    for(let i=0;i<rows.length;i+=cols) {
      out.push('<tr>');
      for(const r of rows.slice(i,i+cols)) {
        const file='gallery/'+r.id+'.webp';
        const label=esc(r.displayName||r.name);
        const width=400;
        const img=sharp(r.thumbnail);
        const {width:w,height:h}=await img.metadata();
        // Camera frames often keep all visible text in the lower margin.
        // Only crop the gallery copy. The full PNG is used by the app.
        const focus = {
          frame501:[0,.54],frame505:[.5,.57],frame507:[.5,.65],frame513:[1,.47],
          frame516:[.5,.6],frame518:[.5,.64],frame519:[.5,.56]
        }[r.id];
        if (focus) {
          const wide=Math.round(w*focus[1]), high=Math.round(wide*0.49);
          img.extract({left:Math.round((w-wide)*focus[0]),top:h-high,width:wide,height:high});
        } else if (/^frame5/.test(r.id) && r.id!=='frame504') {
          const high=Math.round(w*(r.id==='frame511'?0.63:0.49));
          img.extract({left:0,top:h-high,width:w,height:high});
        } else if (r.category==='mark' && r.id!=='mark110') {
          const top=Math.min(({mark51:322,mark27:178,mark103:130,mark11:244,mark104:204,mark53:316,mark113:184})[r.id]||0,h-1);
          img.extract({left:0,top,width:w,height:h-top});
        }
        await img.resize({width:620, height:356, fit:"contain", background:"#00000000"}).webp({quality:87,smartSubsample:true}).toFile(file);
        out.push('<td align="center" valign="bottom" width="'+Math.floor(100/cols)+'%"><a href="'+r.thumbnail+'"><img src="'+file+'" width="'+width+'" alt="'+label+' '+r.id+'"></a><br><a href="'+r.template+'">'+label+'</a><br><code>'+r.id+'</code></td>');
      }
      out.push('</tr>');
    }
    out.push('</table>','','[返回分类](#水印图鉴)','');
  }
  out.push(end);
  fs.writeFileSync('README.md',doc.slice(0,doc.indexOf(start))+out.join('\n')+doc.slice(doc.indexOf(end)+end.length));
}
main().catch(err=>{console.error(err);process.exitCode=1});
