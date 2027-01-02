"""Validate the generated files, hashes and version increments without network access."""
import json, hashlib, subprocess, sys, tempfile, shutil
from pathlib import Path
import index
root=Path(__file__).resolve().parent

def check_corner_update(prior, current):
    index.validate_corners(current)
    if prior is None:
        return
    index.validate_corners(prior)
    if prior != current and current['version'] <= prior['version']:
        raise ValueError('角标目录变更时必须提高版本号')
    bases = {item['id']: item.get('base') for item in current['items']}
    for item in prior['items']:
        uid = item['id']
        if uid not in bases or item.get('base') != bases[uid]:
            raise ValueError(f'不可移除角标 {uid} 或更换其基础样式')


def check(old=None):
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        for name in ('categories.json','capabilities.json','filters.json','numbers.json','corners.json','previews','templates'):
            path=root/name
            if path.is_dir():shutil.copytree(path,stage/name)
            else:shutil.copyfile(path,stage/name)
        index.ROOT=stage
        try:index.main()
        finally:index.ROOT=root
        for name in ('catalog.json','index.json'):
            if (stage/name).read_bytes()!=(root/name).read_bytes():raise ValueError('请先运行 python3 index.py')
    catalog=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
    entries=catalog['templates']
    previous_corners=None
    if old:
        oldfile=old+':numbers.json'
        if subprocess.run(['git','cat-file','-e',oldfile],cwd=root,stderr=subprocess.DEVNULL).returncode==0:
            previous_numbers=json.loads(subprocess.check_output(['git','show',oldfile],cwd=root))
            numbers=json.loads((root/'numbers.json').read_text())
            for uid,code in previous_numbers.items():
                if numbers.get(uid)!=code:raise ValueError('不可更改或复用已分配编号 '+uid)
            for prefix in {code.rstrip('0123456789') for code in numbers.values()}:
                limit=max((n for n in previous_numbers.values() if n.rstrip('0123456789')==prefix),default='')
                for uid,n in numbers.items():
                    if uid not in previous_numbers and n.rstrip('0123456789')==prefix and n<=limit:
                        raise ValueError('新增编号须递增 '+uid)
        prior=json.loads(subprocess.check_output(['git','show',old+':catalog.json'],cwd=root))
        previous_corners=prior.get('corners')
        lookup={r['id']:r for r in prior['templates']}
        for item in entries:
            previous=lookup.get(item['id'])
            if not previous:continue
            if item['version']<previous['version'] or (item['version']==previous['version'] and
              any(previous[k]!=item[k] for k in ['sha256','thumbnailSha256'])):raise ValueError('请提高版本号 '+item['id'])
    check_corner_update(previous_corners,catalog['corners'])
    for item in entries:
        for path,key in [('template','sha256'),('thumbnail','thumbnailSha256')]:
            if hashlib.sha256((root/item[path]).read_bytes()).hexdigest()!=item[key]:raise ValueError(item['id'])
    index.validate(json.loads((root/'examples/my-first-frame.json').read_text()),'my-first-frame')
    print(len(entries),'个模板及其预览、分类与摘要一致，角标',len(catalog['corners']['items']),'款，版本',catalog['corners']['version'])
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else None)
