"""Generate the public catalog from template files. The Android app only reads JSON and PNG."""
import hashlib
import json
import re
import struct
import unicodedata
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# A classification change need not bump any template's content version.
CATEGORY_REVISION = 6
NUMBER_PREFIX = {'bird': '', 'mi': 'XM', 'black': 'OP', 'tx': 'T', 'dao': 'Y', 'day': 'J', 'mark': 'M'}
# Keep old JSON and PNG paths available for cached and installed templates.
# 1.0.2 omits older day layouts and mark16/mark21 lack native views.
ARCHIVED = {
    10, 33, 34, 35, 36, 37, 38, 40, 49, 107, 6135, 6147,
    8, 12, 13, 15, 16, 21, 22, 42, 50, 100, 101, 102, 108,
    119, 120, 201, 6101, 6102, 6103, 6108, 6110, 6120,
    6121, 6124, 6134, 6143, 6145, 6150, 6155, 6156, 6158,
}
EXCLUDED = {'frame508', 'frame509', 'frame510', 'frame511', 'mark39', 'mark109', 'mark41', 'morning', 'field-notes', 'sea-breeze'} | {'mark' + str(i) for i in ARCHIVED}
COMMON = {'schema', 'id', 'name', 'version', 'description', 'baseId'}
FLAGS = {'model', 'time', 'lens', 'center', 'badge', 'icon', 'weatherOn', 'altitudeOn'}
BUILTIN_CORNERS = {1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 15, 16, 17, 21}


def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('角标 JSON 含同名字段')
    return result


def validate_layers(uid, layers):
    if not isinstance(layers, list) or not 1 <= len(layers) <= 12:
        raise ValueError(f'角标 {uid} 需要 1 到 12 个图层')
    has_title = False
    for i, layer in enumerate(layers, 1):
        label = f'角标 {uid} 第 {i} 层'
        if not isinstance(layer, dict):
            raise ValueError(f'{label} 格式错误')
        if (not all(integer(layer.get(k), 0, 1000) for k in ('x', 'y'))
                or not all(integer(layer.get(k), 1, 1000) for k in ('w', 'h'))
                or layer['x'] + layer['w'] > 1000 or layer['y'] + layer['h'] > 1000):
            raise ValueError(f'{label} 尺寸或位置超出范围')
        color = layer.get('color')
        if not isinstance(color, str) or not re.fullmatch('#(?:[0-9a-fA-F]{2})?[0-9a-fA-F]{6}', color):
            raise ValueError(f'{label} 颜色格式错误')
        extra = set(layer) - {'x', 'y', 'w', 'h', 'color'}
        if 'text' in layer:
            if extra - {'text', 'bold'} or type(layer.get('bold', False)) is not bool:
                raise ValueError(f'{label} 文本属性错误')
            value = layer['text']
            if value == '{title}':
                has_title = True
            elif (not isinstance(value, str) or not value.strip() or len(value) > 20
                  or any(ord(c) > 0xffff or c in '{}' or unicodedata.category(c)
                         in {'Cc', 'Cf', 'Cs', 'Zl', 'Zp'} for c in value)):
                raise ValueError(f'{label} 只支持固定文字或独立的 {{title}}')
        elif extra - {'radius'} or not integer(layer.get('radius', 0), 0, 500):
            raise ValueError(f'{label} 色块属性错误')
    if not has_title:
        raise ValueError(f'角标 {uid} 缺少 {{title}} 图层')


def validate_corners(data):
    if (not isinstance(data, dict) or set(data) != {'schema', 'version', 'items'}
            or not integer(data['schema'], 1, 1) or not integer(data['version'], 1, 2147483647)
            or not isinstance(data['items'], list) or len(data['items']) > 48):
        raise ValueError('角标目录格式或版本错误')
    ids, names = set(), set()
    for row in data['items']:
        if not isinstance(row, dict) or not integer(row.get('id'), 1, 9999) or row['id'] in ids:
            raise ValueError('角标 ID 无效或重复')
        uid, name = row['id'], row.get('name')
        if (not isinstance(name, str) or not re.fullmatch('[一-鿿A-Za-z0-9 -]{1,12}', name)
                or name != name.strip() or name in names):
            raise ValueError(f'角标 {uid} 名称无效或重复')
        ids.add(uid)
        names.add(name)
        if uid in BUILTIN_CORNERS:
            if set(row) - {'id', 'name', 'layers'}:
                raise ValueError(f'内置角标 {uid} 含不支持的字段')
        elif (uid < 1001 or set(row) != {'id', 'name', 'base', 'layers'}
              or type(row['base']) is not int or row['base'] not in BUILTIN_CORNERS):
            raise ValueError(f'新增角标 {uid} 需要独立编号、内置基础样式和图层')
        if 'layers' in row:
            validate_layers(uid, row['layers'])
    if not BUILTIN_CORNERS <= ids:
        raise ValueError('不可移除内置角标')
    if len(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8')) > 48 * 1024:
        raise ValueError('角标目录超过 48 KiB')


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
        return base in (-503, -505, -519) and integer(value, 1, 48) and (value in (1, 9) or value >= 15)
    if key == 'location':
        return integer(value, 0, 3 if base in (-511, -512) else 2)
    if key == 'mode':
        return base == -506 and integer(value, 0, 5)
    if key == 'background':
        return base in (-503, -506) and integer(value, 0, 3 if base == -503 else 1)
    if key in ('row1', 'row2', 'row3'):
        return base == -518 and integer(value, 0, 48)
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
    corners = json.loads((ROOT / 'corners.json').read_text(encoding='utf-8'), object_pairs_hook=unique_fields)
    validate_corners(corners)
    filters=json.loads((ROOT / 'filters.json').read_text(encoding='utf-8'))
    categories, assignments = [], {}
    prefixes = dict(NUMBER_PREFIX)
    for item in json.loads((ROOT / "categories.json").read_text(encoding="utf-8")):
        cid = item["id"]
        if (not re.fullmatch("[a-z0-9_-]{1,40}", cid) or not text(item["name"], 18)
                or not item["name"] or any(c["id"] == cid or c["name"] == item["name"] for c in categories)):
            raise ValueError("Invalid category " + cid)
        if item['name'] in ('全部','我的') or len(categories) >= 128:
            raise ValueError('Reserved or excessive category '+cid)
        prefix = item.get('prefix', prefixes.get(cid))
        if cid in prefixes:
            if prefix != prefixes[cid]:
                raise ValueError("Cannot change prefix for "+cid)
        elif not isinstance(prefix,str) or not re.fullmatch('[A-Z]{1,4}',prefix) or prefix in prefixes.values():
            raise ValueError("Specify a unique uppercase category prefix for "+cid)
        prefixes[cid]=prefix
        categories.append(dict(id=cid, name=item["name"]))
        if "also" in item:
            raise ValueError("Only one source category per template: " + cid)
        for uid in item["templates"]:
            if uid in assignments or uid in EXCLUDED:
                raise ValueError("Duplicate or retired template " + uid)
            assignments[uid] = cid
    if set(filters)-set(assignments): raise ValueError("Unknown filter template")
    # The registry also keeps retired IDs. Never derive a number from presentation order.
    numbers=json.loads((ROOT/'numbers.json').read_text())
    if len(set(numbers.values()))!=len(numbers) or any(not re.fullmatch(r'(?:(?!000$)[0-9]{3}|[A-Z]{1,4}(?!00$)[0-9]{2})', n) for n in numbers.values()):
        raise ValueError("Duplicate or invalid display number")
    last = {}
    for uid,cid in assignments.items():
        code = numbers.get(uid, '')
        if not code or code.rstrip('0123456789') != prefixes.get(cid) or code <= last.get(cid,''):
            raise ValueError("Check numbers.json for "+uid)
        last[cid] = code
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
        row = dict(id=uid, number=numbers[uid], category=assignments[uid], name=item['name'], description=item.get('description', ''), version=item['version'])
        if uid in filters:
            entry=filters[uid]
            if entry.get('purpose') not in ('执勤巡逻','考勤打卡','工程记录','物业管理','品质巡检','时间地点','其他'):
                raise ValueError(uid)
            row['purpose']=entry['purpose']
            if 'displayName' in entry:
                if not text(entry['displayName'],32) or not entry['displayName']: raise ValueError(uid)
                row['displayName']=entry['displayName']
        if 'frame' in item or item.get('baseId')==-400: row['kind']='frame'
        elif item.get('native'): row['kind']='native'
        row.update(template='templates/' + path.name, thumbnail='previews/' + img.name,
                   sha256=hashlib.sha256(data).hexdigest(), thumbnailSha256=hashlib.sha256(png).hexdigest())
        result.append(row)
        if (not item.get('native') and item.get('baseId') != -519 and item.get('frame',{}).get('row1') != 48
                and not any(k == 'logo' or k.endswith('Font') for k in item.get('frame', {}))):
            legacy.append(row)
    if set(assignments) != {row['id'] for row in result}:
        raise ValueError("Missing template")
    result.sort(key=lambda r: list(assignments).index(r["id"]))
    raw = (json.dumps({'schema': 1, 'grouping': 1, 'categoryRevision': CATEGORY_REVISION,
                       'categories': categories, 'templates': result, 'corners': corners},
                      ensure_ascii=False, indent=2) + '\n').encode('utf-8')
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
