"""Validate the generated files, hashes and version increments without network access."""
import json, hashlib, subprocess, sys, tempfile, shutil
from pathlib import Path
import index
root=Path(__file__).resolve().parent

def check(old=None):
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        for name in ('categories.json','capabilities.json','filters.json','previews','templates'):
            path=root/name
            if path.is_dir():shutil.copytree(path,stage/name)
            else:shutil.copyfile(path,stage/name)
        index.ROOT=stage
        try:index.main()
        finally:index.ROOT=root
        for name in ('catalog.json','index.json'):
            if (stage/name).read_bytes()!=(root/name).read_bytes():raise ValueError('请先运行 python3 index.py')
    entries=json.loads((root/'catalog.json').read_text())['templates']
    if old:
        prior=json.loads(subprocess.check_output(['git','show',old+':catalog.json'],cwd=root))
        lookup={r['id']:r for r in prior['templates']}
        for item in entries:
            previous=lookup.get(item['id'])
            if not previous:continue
            if item['version']<previous['version'] or (item['version']==previous['version'] and
              any(previous[k]!=item[k] for k in ['sha256','thumbnailSha256'])):raise ValueError('请提高版本号 '+item['id'])
    for item in entries:
        for path,key in [('template','sha256'),('thumbnail','thumbnailSha256')]:
            if hashlib.sha256((root/item[path]).read_bytes()).hexdigest()!=item[key]:raise ValueError(item['id'])
    index.validate(json.loads((root/'examples/my-first-frame.json').read_text()),'my-first-frame')
    print(len(entries),'个模板及其预览、分类与摘要一致')
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else None)
