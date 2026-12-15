"""Validate both native files, render the actual PowerPoint and recover its printed labels."""
from pathlib import Path
from collections import Counter
from urllib.parse import unquote
from html import unescape
from xml.etree import ElementTree as ET
import os, base64, re, shutil, subprocess, tempfile, unicodedata, zipfile, zlib
import fitz

NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}

def must(ok,message):
    if not ok:raise ValueError(message)

def verify(stem,doc):
    xml=ET.parse(str(stem)+'.drawio')
    pages=xml.findall('diagram')
    must(len(pages)==len(doc.pages),'Wrong draw.io page count')
    with zipfile.ZipFile(str(stem)+'.pptx') as z:
        must(z.testzip() is None,'PowerPoint package is damaged')
        for n,(pg,p) in enumerate(zip(pages,doc.pages),1):
            root=ET.fromstring(z.read('ppt/slides/slide%d.xml'%n))
            shapes=root.findall('.//p:cNvPr',NS)
            ids={e.get('id'):e.get('name') for e in shapes}
            must(len(ids)==len(shapes),'Duplicate PowerPoint object ID')
            cells=pg.findall('./mxGraphModel/root/mxCell')
            mx={e.get('id'):e for e in cells}
            must(len(mx)==len(cells) and '1' in mx,'Bad draw.io object IDs')
            for c in cells:
                if c.get('id')!='0':must(c.get('parent') in mx,'Missing parent')
                if c.get('vertex'):must(c.find('mxGeometry') is not None,'Vertex without bounds')
                st=re.search(r'shape=stencil\(([^)]+)\)',c.get('style',''))
                if st:
                    markup=unquote(zlib.decompress(base64.b64decode(st[1]),-15).decode())
                    test=ET.fromstring(markup)
                    must(test.tag=='shape' and test.findall('foreground/path/move'),'Unreadable embedded stencil')
            for k,grp in p.groups.items():
                node='node-'+k
                must(node in mx and ids.get(str(grp.shape_id))==node,'Missing group '+k)
            ppt_labels=Counter(''.join(t.text or '' for t in para.findall('.//a:t',NS))
                               for para in root.findall('.//a:p',NS) if any(t.text for t in para.findall('.//a:t',NS)))
            for name,(ident,runs,rich) in p.mathematics.items():
                must(mx[ident].get('value')==rich and 'html=1;' in mx[ident].get('style'),'Lost draw.io formula '+name)
                shapes=[sp for sp in root.findall('.//p:sp',NS) if sp.find('p:nvSpPr/p:cNvPr',NS).get('name')==name]
                must(len(shapes)==1, 'Missing or duplicate equation '+name)
                actual=[(r.find('a:rPr',NS).get('baseline',''),r.findtext('a:t','',NS)) for r in shapes[0].findall('.//a:r',NS)]
                want=[({'sub':'-23500','sup':'32000','':''}[k],v) for k,v in runs]
                must(actual==want, 'Incorrect PowerPoint indices '+name)
            def label(c):
                value=c.get('value','')
                return unescape(re.sub(r'</?(sub|sup)>','',value)) if 'html=1;' in c.get('style','') else value
            mx_labels=Counter(t for c in cells for t in label(c).splitlines() if t)
            expected=Counter(t for value in p.texts for t in value.splitlines() if t)
            must(expected==ppt_labels==mx_labels,'Editable label mismatch across sources')
            connectors={e.find('p:nvCxnSpPr/p:cNvPr',NS).get('name'):e for e in root.findall('.//p:cxnSp',NS)}
            must(len(connectors)==sum(a[-1] for a in p.edges),'Unexpected PowerPoint leg count')
            must(len(p.edges)==len([c for c in cells if c.get('edge')]),'Wrong draw.io edge count')
            for key,src,dst,tip,legs in p.edges:
                cid='edge-'+key
                edge=mx[cid]
                must(edge.get('source')=='node-'+src and edge.get('target')=='node-'+dst,'Incorrect draw.io ends '+cid)
                must(('endArrow=block;' in edge.get('style'))==tip,'Incorrect draw.io arrow '+cid)
                for j in range(1,legs+1):
                    leg=connectors[cid+'.'+str(j)]
                    if j==1:must(ids[leg.find('.//a:stCxn',NS).get('id')]=='node-'+src,'Bad source '+cid)
                    if j==legs:must(ids[leg.find('.//a:endCxn',NS).get('id')]=='node-'+dst,'Bad target '+cid)
                    must((leg.find('.//a:tailEnd',NS).get('type')=='triangle')==(j==legs and tip),'Bad arrowhead '+cid)
        print(stem.name, 'verified labels, object IDs, sources, destinations, arrowheads and embedded stencils')

def compact(s):
    return ''.join(unicodedata.normalize('NFKC',s).split()).replace('\u00ad','')

def math_in_reading_order(page, label, bounds):
    # A fallback symbol can be emitted last in the PDF stream. Read its actual
    # position in this single-line formula, requiring all characters in order.
    x,y,w,h=bounds
    chars=[]
    for block in page.get_text('rawdict')['blocks']:
        for line in block.get('lines',[]):
            for span in line['spans']:
                for c in span['chars']:
                    a,b,r,d=c['bbox']
                    if x-.3<=(a+r)/2<=x+w+.3 and y-.3<=(b+d)/2<=y+h+.3:
                        chars.append((c['origin'][0],c['c']))
    return compact(''.join(c for _,c in sorted(chars,key=lambda t:t[0])))==compact(label)

def render(stem,doc,out,proof):
    exe=shutil.which('soffice') or shutil.which('libreoffice')
    must(exe,'Provide LibreOffice or a compatible local PowerPoint renderer')
    with tempfile.TemporaryDirectory() as prof:
        env=os.environ.copy()
        if 'CuteNote' in doc.fonts:
            # Expose the bundled TTFs to this conversion only. Do not install fonts.
            from fonts import CUTE_DIR
            cfg=ET.Element('fontconfig')
            ET.SubElement(cfg,'include',ignore_missing='yes').text=env.get('FONTCONFIG_FILE','/etc/fonts/fonts.conf')
            ET.SubElement(cfg,'dir').text=str(CUTE_DIR)
            ET.SubElement(cfg,'cachedir').text=str(Path(prof)/'cache')
            conf=Path(prof)/'fonts.conf'
            ET.ElementTree(cfg).write(conf,encoding='utf-8',xml_declaration=True)
            env['FONTCONFIG_FILE']=str(conf)
        subprocess.run([exe,'-env:UserInstallation='+Path(prof).resolve().as_uri(),'--headless',
                        '--convert-to','pdf','--outdir',str(stem.parent),str(stem)+'.pptx'],
                        capture_output=True,text=True,check=True,timeout=150,env=env)
    with fitz.open(str(stem)+'.pdf') as pdf:
        must(len(pdf)==len(doc.pages),'Unexpected PDF page count')
        if 'CuteNote' in doc.fonts:
            must(any('CuteNote' in face[3] for page in pdf for face in page.get_fonts()),
                 'The renderer substituted CuteNote. Check the fontconfig path before delivery.')
        for i,(page,scene) in enumerate(zip(pdf,doc.pages),1):
            must(abs(page.rect.width-doc.w)<.25 and abs(page.rect.height-doc.h)<.25,'Unexpected PDF size')
            s=compact(page.get_text())
            must('\ufffd' not in s,'Missing text glyphs')
            missing=[t for label in scene.texts for t in label.splitlines() if compact(t) not in s]
            for t,b in scene.math_boxes:
                if t in missing and math_in_reading_order(page,t,b):
                    missing.remove(t)
            must(not missing,'Inspect PDF for missing text, glyphs or clipping. Check '+str(missing))
            for x0,y0,x1,y1,*_ in page.get_text('words'):
                must(x0>=-1 and y0>=-1 and x1<=doc.w+1 and y1<=doc.h+1,'Printed text extends beyond page')
            must(page.get_drawings() and not page.get_images(),'Check unexpected rasterisation')
            if proof:dpi=round(72*1320/doc.w)
            else:dpi=max(300,round(72*3000/doc.w))
            suf=(f'-{i:02}' if len(pdf)>1 else '')+('-proof' if proof else '')
            page.get_pixmap(dpi=dpi,alpha=False).save(str(stem)+suf+'.png')
    for f in stem.parent.glob(stem.name+'*'):
        if not proof or f.name.endswith('-proof.png'):shutil.copyfile(f,out/f.name)
