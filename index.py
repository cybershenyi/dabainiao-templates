"""Generate the public catalog from template files. The Android app only reads JSON and PNG."""
import hashlib
import json
import re
import struct
import unicodedata
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Keep old JSON and PNG paths available for cached and installed templates.
# 1.0.2 omits older day layouts and mark16/mark21 lack native views.
ARCHIVED = {
    8, 12, 13, 15, 16, 21, 22, 42, 50, 100, 101, 102, 108,
    119, 120, 201, 6101, 6102, 6103, 6108, 6110, 6120,
    6121, 6124, 6134, 6143, 6145, 6150, 6155, 6156, 6158,
}
EXCLUDED = {'mark41', 'morning', 'field-notes', 'sea-breeze'} | {'mark' + str(i) for i in ARCHIVED}
COMMON = {'schema', 'id', 'name', 'version', 'description', 'baseId'}
FLAGS = {'model', 'time', 'lens', 'center', 'badge', 'icon', 'weatherOn', 'altitudeOn'}


def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def text(value, limit):
    # Java String.length counts UTF-16 units. trim() removes ASCII spaces
    # and control characters, the latter also disallowed inside strings.
    return (isinstance(value, str) and value == value.strip(' ')
            and len(value.encode('utf-16-le')) <= 2 * limit
            and not any(unicodedata.category(c) in {'Cc', 'Cf', 'Zl', 'Zp'} for c in value))


def colour(value):
    return isinstance(value, str) and re.fullmatch('#[0-9A-Fa-f]{6}', value) is not None


def frame_option(base, key, value):
    # Mirror the per-style allowlist in FramePreset.
    if key in ('size', 'vertical', 'horizontal'):
        return integer(value, 0, 2)
    if key == 'logo':
        return base in (-503, -505, -519) and integer(value, 1, 47) and (value in (1, 9) or value >= 15)
    if key == 'location':
        return integer(value, 0, 3 if base in (-511, -512) else 2)
    if key == 'mode':
        return base == -506 and integer(value, 0, 5)
    if key == 'background':
        return base in (-503, -506) and integer(value, 0, 3 if base == -503 else 1)
    if key in ('row1', 'row2', 'row3'):
        return base == -518 and integer(value, 0, 47)
    if key in ('row1Font', 'row2Font', 'row3Font'):
        return base == -518 and integer(value, 0, 8)
    if key in ('row1Text', 'row2Text', 'row3Text'):
        return base == -518 and text(value, 42)
    if key in FLAGS:
        return type(value) is bool
    if key == 'text':
        return (base == -506 or base <= -509) and text(value, 42)
    if key == 'accent':
        return base in (-502, -504, -510, -513) and colour(value)
    if key == 'lineSpacing':
        return base in (-501, -505, -512, -519) and integer(value, 90, 150)
    return False


def validate(item, uid):
    if (not isinstance(item, dict) or item.get('id') != uid
            or not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', uid)
            or not integer(item.get('schema'), 1, 1)
            or not integer(item.get('version'), 1, 2147483647)
            or not text(item.get('name'), 64) or not item['name'].strip()
            or not text(item.get('description', ''), 240)):
        raise ValueError(f'{uid}: invalid template metadata')
    base = item.get('baseId')
    if 'native' in item:
        if item['native'] is not True or type(base) is not int or not set(item) <= COMMON | {'native','accent','switches'}:
            raise ValueError(uid)
        if base == -400:
            if 'accent' in item or 'switches' in item: raise ValueError(uid)
            return
        caps = json.loads((ROOT/'capabilities.json').read_text(encoding='utf8')).get('mark'+str(base))
        if not caps or 'accent' in item and (not caps['color'] or not colour(item['accent'])):
            raise ValueError(f'{uid}: unknown layout or unsupported color')
        if caps.get('baseOnly') and ('switches' in item or 'accent' in item):
            raise ValueError(f'{uid}: base layout only')
        switches = item.get('switches', {})
        if not isinstance(switches,dict) or any(k not in caps['switches'] or type(v) is not bool for k,v in switches.items()):
            raise ValueError(f'{uid}: unsupported field')
    elif 'frame' in item:
        args = item['frame']
        if (not set(item) <= COMMON | {'frame'} or not integer(base, -519, -501)
                or not isinstance(args, dict)):
            raise ValueError(f'{uid}: invalid frame')
        if base==-518 and all(args.get('row'+str(i))==0 for i in (1,2,3)):
            raise ValueError('至少显示一排')
        for key, value in args.items():
            if key in ('row1Font','row2Font','row3Font') and args.get(key[:4],int(key[3])) not in (2,3,4,5,6,7,8,10,11,12,13,14):
                raise ValueError(f'{uid}: font requires a text row')
            if not frame_option(base, key, value):
                raise ValueError(f'{uid}: unsupported frame option {key}')
    elif (not set(item) <= COMMON | {'style', 'corner', 'accent', 'fields'}
          or type(base) is not int or base not in (9, 15, 100, 110, 111, 115, 118)
          or not integer(item.get('style'), 0, 2) or not integer(item.get('corner'), 0, 3)
          or not colour(item.get('accent'))):
        raise ValueError(f'{uid}: invalid preset')


def valid_png(png):
    if not 45 <= len(png) <= 1024 * 1024 or png[:16] != b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR':
        return False
    w, h = struct.unpack_from('>II', png, 16)
    if not (1 <= w <= 2048 and 1 <= h <= 2048 and w * h <= 2097152):
        return False
    pos, pixels = 8, False
    while pos + 12 <= len(png):
        size, tag = struct.unpack_from('>I4s', png, pos)
        end = pos + 8 + size
        if end + 4 > len(png) or tag == b'acTL' or (tag == b'IHDR' and pos != 8):
            return False
        if zlib.crc32(png[pos+4:end]) != struct.unpack_from('>I', png, end)[0]:
            return False
        pixels |= tag == b'IDAT' and size > 0
        pos = end + 4
        if tag == b'IEND':
            return size == 0 and pixels and pos == len(png)
    return False


def main():
    filters=json.loads((ROOT / 'filters.json').read_text(encoding='utf-8'))
    categories, assignments, extra = [], {}, {}
    for item in json.loads((ROOT / "categories.json").read_text(encoding="utf-8")):
        cid = item["id"]
        if (not re.fullmatch("[a-z0-9_-]{1,40}", cid) or not text(item["name"], 18)
                or not item["name"] or any(c["id"] == cid or c["name"] == item["name"] for c in categories)):
            raise ValueError("Invalid category " + cid)
        categories.append(dict(id=cid, name=item["name"]))
        for uid in item.get("also", []):
            if cid in extra.setdefault(uid, []):
                raise ValueError("Duplicate secondary category " + uid)
            extra[uid].append(cid)
        for uid in item["templates"]:
            if uid in assignments or uid in EXCLUDED:
                raise ValueError("Duplicate or retired template " + uid)
            assignments[uid] = cid
    if set(filters)-set(assignments): raise ValueError("Unknown filter template")
    for uid, groups in extra.items():
        if uid not in assignments or assignments[uid] in groups:
            raise ValueError("Invalid secondary category " + uid)
    result, ids, legacy = [], set(), []
    paths = sorted((ROOT / 'templates').glob('*.json'))
    if not 1 <= len(paths) <= 512:
        raise ValueError('Expected 1 to 512 templates')
    for path in paths:
        uid = path.stem
        if uid in EXCLUDED:
            continue
        data = path.read_bytes()
        if len(data) > 65536 or uid.lower() in ids:
            raise ValueError(path.name)
        item = json.loads(data.decode('utf-8'))
        validate(item, uid)
        ids.add(uid.lower())
        img = ROOT / 'previews' / (uid + '.png')
        png = img.read_bytes()
        if not valid_png(png):
            raise ValueError(img.name)
        row = dict(id=uid, category=assignments[uid], name=item['name'], description=item.get('description', ''), version=item['version'])
        if uid in filters:
            entry=filters[uid]
            if entry.get('purpose') not in ('执勤巡逻','考勤打卡','工程记录','物业管理','品质巡检','时间地点','其他'):
                raise ValueError(uid)
            row['purpose']=entry['purpose']
            if 'displayName' in entry:
                if not text(entry['displayName'],32) or not entry['displayName']: raise ValueError(uid)
                row['displayName']=entry['displayName']
        if uid in extra: row["also"] = extra[uid]
        if 'frame' in item or item.get('baseId')==-400: row['kind']='frame'
        elif item.get('native'): row['kind']='native'
        row.update(template='templates/' + path.name, thumbnail='previews/' + img.name,
                   sha256=hashlib.sha256(data).hexdigest(), thumbnailSha256=hashlib.sha256(png).hexdigest())
        result.append(row)
        if (not item.get('native') and item.get('baseId') != -519
                and not any(k == 'logo' or k.endswith('Font') for k in item.get('frame', {}))):
            legacy.append(row)
    if set(assignments) != {row['id'] for row in result}:
        raise ValueError("Missing template")
    result.sort(key=lambda r: list(assignments).index(r["id"]))
    raw = (json.dumps({'schema': 1, 'grouping': 1, 'categories': categories, 'templates': result}, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if len(raw) > 512 * 1024:
        raise ValueError('Index too large')
    legacy.sort(key=lambda r: list(assignments).index(r['id']))
    if len(legacy)>128:raise ValueError('Legacy index limit')
    (ROOT / 'index.json').write_text(json.dumps(dict(schema=1,categories=categories,templates=legacy),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    target = ROOT / 'catalog.json'
    if not target.exists() or target.read_bytes() != raw:
        target.write_bytes(raw)
    print('Prepared', len(result), 'templates')


if __name__ == '__main__':
    main()
