"""Make the filter, pane and source hyperlink relationships explicit on export."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET

folder=Path('data_local')
layout=json.loads((folder/'layout.json').read_text())
data=json.loads((folder/'review.json').read_text(encoding='utf8'))
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
off='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
rels='http://schemas.openxmlformats.org/package/2006/relationships'
with ZipFile(folder/'review-export.xlsx') as src:
    parts={name:src.read(name) for name in src.namelist()}
for i,meta in enumerate(layout,1):
    key=f'xl/worksheets/sheet{i}.xml'
    root=ET.fromstring(parts[key])
    name=meta['name']
    if name=='Review':
        continue
    view=root.find(ns+'sheetViews/'+ns+'sheetView')
    for el in list(view):
        if el.tag in {ns+'selection',ns+'pane'}:
            view.remove(el)
    cols=3 if name in ['Actions','Labels'] else 2
    coord='D6' if cols==3 else 'C6'
    view.insert(0,ET.Element(ns+'pane',state='frozen',xSplit=str(cols),ySplit='5',topLeftCell=coord,activePane='bottomRight'))
    view.insert(1,ET.Element(ns+'selection',pane='bottomRight',activeCell=coord,sqref=coord))
    idx=root.index(root.find(ns+'sheetData'))+1
    root.insert(idx,ET.Element(ns+'autoFilter',ref=f"B5:{meta['last']}{meta['end']}"))
    if name=='Sources':
        links=ET.Element(ns+'hyperlinks')
        relationships=ET.Element('{'+rels+'}Relationships',nsmap={None:rels})
        for j,r in enumerate(data['Sources'],6):
            rid=f'rId{j}'
            ET.SubElement(links,ns+'hyperlink',{'ref':f'F{j}',off+'id':rid})
            ET.SubElement(relationships,'{'+rels+'}Relationship',Id=rid,Type=off[1:-1]+'/hyperlink',
                          Target=r['url'],TargetMode='External')
        root.insert(idx+1,links)
        parts[f'xl/worksheets/_rels/sheet{i}.xml.rels']=ET.tostring(relationships,encoding='utf-8',xml_declaration=True)
    parts[key]=ET.tostring(root,encoding='utf-8',xml_declaration=True)
target=folder/'hold1.xlsx'
if target.exists():
    raise FileExistsError('Keep the prior batch intact. Write any replacement to a new version.')
with ZipFile(target,'w',compression=ZIP_DEFLATED) as dest:
    for name,body in parts.items():
        dest.writestr(name,body)
