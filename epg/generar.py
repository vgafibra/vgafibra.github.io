import copy, gzip, json, sys, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
base=Path(__file__).resolve().parent
mapping=json.loads((base/'mapa.json').read_text())
url='https://teleonline.github.io/epg/epg.xml.gz'
if len(sys.argv)>1:
    raw=Path(sys.argv[1]).read_bytes()
else:
    with urllib.request.urlopen(url,timeout=120) as r: raw=r.read(100_000_001)
    if len(raw)>100_000_000: raise ValueError('Fuente demasiado grande')
root=ET.fromstring(gzip.decompress(raw))
channels={c.get('id'):c for c in root.findall('channel')}
programs={}
for p in root.findall('programme'): programs.setdefault(p.get('channel'),[]).append(p)
out=ET.Element('tv',{'generator-info-name':'VGA EPG','source-info-url':url})
valid=[]
for target,source in mapping.items():
    if source not in channels or not programs.get(source):
        print('Sin programación:',target,source); continue
    c=copy.deepcopy(channels[source]); c.set('id',target); out.append(c); valid.append((target,source))
if not valid: raise ValueError('No hay coincidencias con programación')
count=0
for target,source in valid:
    for p in programs[source]:
        q=copy.deepcopy(p); q.set('channel',target); out.append(q); count+=1
payload=ET.tostring(out,encoding='utf-8',xml_declaration=True)
folder=base/'public'; folder.mkdir(exist_ok=True)
(folder/'guia.xml.gz').write_bytes(gzip.compress(payload,mtime=0))
(folder/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>VGA EPG</title><h1>VGA EPG</h1><a href="guia.xml.gz">Guía XMLTV</a><p>Fuente: Teleonline EPG</p>',encoding='utf-8')
print(f'{len(valid)} canales, {count} programas')
