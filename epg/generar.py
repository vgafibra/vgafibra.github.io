import copy,gzip,json,sys,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
base=Path(__file__).resolve().parent
urls={'mexico':'https://epgshare01.online/epgshare01/epg_ripper_MX1.xml.gz','teleonline':'https://teleonline.github.io/epg/epg.xml.gz'}
mapping=json.loads((base/'mapa.json').read_text())
feeds={}
for i,(key,url) in enumerate(urls.items()):
    if len(sys.argv)>i+1: raw=Path(sys.argv[i+1]).read_bytes()
    else:
        with urllib.request.urlopen(url,timeout=120) as r: raw=r.read(100_000_001)
    if len(raw)>100_000_000: raise ValueError('Fuente demasiado grande')
    root=ET.fromstring(gzip.decompress(raw)); channels={c.get('id'):c for c in root.findall('channel')}; programs={}
    for p in root.findall('programme'): programs.setdefault(p.get('channel'),[]).append(p)
    feeds[key]=(channels,programs)
out=ET.Element('tv',{'generator-info-name':'VGA EPG 2.0','source-info-name':'EPGShare01 México + Teleonline'})
catalogo=json.loads((base/'catalogo.json').read_text())
logos=json.loads((base/'logos.json').read_text())
selected=[]
for target,nombre in catalogo.items():
    choices=mapping.get(target,{})
    c=ET.SubElement(out,'channel',id=target)
    ET.SubElement(c,'display-name').text=nombre
    ET.SubElement(c,'icon',src=logos[target])
    for key in urls:
        source=choices.get(key); channels,programs=feeds[key]
        if source in channels and programs.get(source):
            selected.append((target,key,source,programs[source])); break
    else: print('Sin programación:',target)
if not selected: raise ValueError('Sin coincidencias')
count=0
for target,key,source,programs in selected:
    for p in programs:
        q=copy.deepcopy(p); q.set('channel',target); out.append(q); count+=1
    print(target,key,len(programs))
raw=gzip.compress(ET.tostring(out,encoding='utf-8',xml_declaration=True),mtime=0)
tmp=base/'guia.xml.gz.tmp'; tmp.write_bytes(raw); tmp.replace(base/'guia.xml.gz')
print(len(selected),'canales',count,'programas')
