"""Report changed watermarks in a saved Figme project. Never upload a design file."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def read(path):
    with zipfile.ZipFile(path) as f:
        return json.loads(f.read("document.json"))["nodes"]

def fingerprints(nodes, ids):
    result={}
    for layer in nodes.values():
        prefix=layer.get('name','').split('  ·  ')[0].split('   /   ')[0]
        if prefix not in ids or layer.get('type') not in ('frame','component'):continue
        if prefix in result:raise ValueError("多个同名母版 "+prefix)
        stack=[layer['id']];seen={}
        while stack:
            i=stack.pop()
            if i in seen:continue
            part=nodes[str(i)]
            seen[i]=part
            stack.extend(part.get('children',[]))
            source=part.get('kind',{}).get('component') if isinstance(part.get('kind'),dict) else None
            if source:stack.append(source)
        result[prefix]={'layer':layer['id'],'sha256':digest(seen)}
    return result

def propose001(nodes, layer, template):
    props=next((nodes[str(i)].get('kind',{}).get('props',{}) for i in nodes[str(layer)]['children']
                if nodes[str(i)].get('source') and '更换品牌标志' in nodes[str(i)].get('kind',{}).get('props',{})),None)
    if props is None:raise ValueError('缺少 001 三排实例')
    logos=json.loads((ROOT/'logos.json').read_text())
    brand=nodes[str(props['更换品牌标志'])]['name'].split(' / ')[-1]
    values=[logos[brand],2,3]
    flags=['第 1 排 · 品牌','第 2 排 · 参数','第 3 排 · 时间地点']
    if not any(props[k] for k in flags):raise ValueError('请保留至少一排')
    old=template['frame'].copy()
    for i,key in enumerate(flags):
        row='row'+str(i+1)
        template['frame'][row]=values[i] if props[key] else 0
        if not props[key] or i==0:template['frame'].pop(row+'Font',None)
    if old!=template['frame']:template['version']+=1
    return template

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("snapshot",type=Path,help="本机指纹记录，放在公开仓库外")
    p.add_argument("--record",action="store_true")
    p.add_argument("--draft001",type=Path,help="输出待核对的 001 配置，不覆盖旧文件")
    args=p.parse_args()
    nodes=read(args.project)
    index=json.loads((ROOT/'catalog.json').read_text())
    ids={r['id'] for r in index['templates']}
    now=fingerprints(nodes,ids)
    old=json.loads(args.snapshot.read_text()) if args.snapshot.exists() else {}
    for uid in sorted(ids):
        if uid not in now:print("缺少对应图层",uid)
        elif uid in old and now[uid]!=old[uid]:print("核对设计",uid,"→ templates/"+uid+".json")
        elif uid not in old and old:print("新增",uid)
    print("匹配",len(now),"/",len(ids))
    if args.draft001:
        template=json.loads((ROOT/'templates/frame518.json').read_text())
        proposal=propose001(nodes,now['frame518']['layer'],template)
        with args.draft001.open('x',encoding='utf8') as f:
            f.write(json.dumps(proposal,indent=2,ensure_ascii=False)+'\n')
    if args.record:
        if not now or (old and not set(old)<=set(now)):raise ValueError("映射不完整，未更新记录")
        if ROOT in args.snapshot.resolve().parents:raise ValueError('请将指纹文件放在仓库外')
        args.snapshot.write_text(json.dumps(now,indent=2)+'\n')
if __name__=='__main__':main()
