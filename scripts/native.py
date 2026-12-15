"""One scene, two editable formats. Dimensions are points. No network assets."""
from base64 import b64encode
from urllib.parse import quote
from xml.etree import ElementTree as ET
import re, zlib, subprocess
from functools import lru_cache
from html import escape
from PIL import ImageFont
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from illustrations import art, commands, INK
from fonts import embed, cute_face

PALETTE=dict(blue='E6F1FF', peach='FCE7D9', mint='E3F5EC', lilac='EFEAFB', yellow='FFF2CB',
             paper='FFFEFB', white='FFFFFF', ink=INK, grey='F3F4FA', soft='464C65',
             teal='156D68', red='A33D33', violet='575092', ocean='2D548A', gold='79501F')
PORTS={'T':(0,.5,0),'L':(1,0,.5),'B':(2,.5,1),'R':(3,1,.5)}
def color(c):
    if not c or c=='none':return None
    c=PALETTE.get(c,c).lstrip('#')
    if not re.fullmatch('[0-9a-fA-F]{6}',c):raise ValueError('Unknown color '+c)
    return c.upper()

def rgb(c):return RGBColor.from_string(color(c))
def css(c):return '#'+color(c) if color(c) else 'none'
def px(v):return str(round(v*4/3,4))
def sub(parent,tag,**attrs):
    x=OxmlElement(tag)
    for k,v in attrs.items():x.set(k,str(v))
    parent.append(x)
    return x

def geom(parent,b):
    return ET.SubElement(parent,'mxGeometry',{'as':'geometry',**dict(zip(('x','y','width','height'),map(px,b)))})

def clean_shape(s):
    st=s._element.find(qn('p:style'))
    if st is not None:s._element.remove(st)
    body=s._element.find(qn('p:txBody'))
    if body is not None:s._element.remove(body)

def paint(s,fill,stroke,weight,dash=False):
    if color(fill):
        s.fill.solid()
        s.fill.fore_color.rgb=rgb(fill)
    else:s.fill.background()
    if color(stroke):
        s.line.color.rgb=rgb(stroke)
        s.line.width=Pt(weight)
        ln=s._element.spPr.get_or_add_ln()
        ln.set('cap','rnd')
        if dash:sub(ln,'a:prstDash',val='dash')
        sub(ln,'a:round')
    else:s.line.fill.background()

def office_path(s,parts):
    sp=s._element.spPr
    old=sp.find(qn('a:prstGeom'))
    g=OxmlElement('a:custGeom')
    sp.replace(old,g)
    for tag in ('avLst','gdLst','ahLst','cxnLst'):sub(g,'a:'+tag)
    sub(g,'a:rect',l='l',t='t',r='r',b='b')
    p=sub(sub(g,'a:pathLst'),'a:path',w=100000,h=100000)
    for op,pts in parts:
        a=sub(p,'a:'+dict(M='moveTo',L='lnTo',Q='quadBezTo',C='cubicBezTo',Z='close')[op])
        for x,y in pts:sub(a,'a:pt',x=round(x*1000),y=round(y*1000))

def stencil(key,paths):
    st=ET.Element('shape',name=key,w='100',h='100',aspect='variable',strokewidth='1')
    ET.SubElement(st,'background')
    fg=ET.SubElement(st,'foreground')
    ET.SubElement(fg,'linecap',cap='round')
    ET.SubElement(fg,'linejoin',join='round')
    for d,fill,stroke,width in paths:
        if color(fill):ET.SubElement(fg,'fillcolor',color=css(fill))
        if color(stroke):
            ET.SubElement(fg,'strokecolor',color=css(stroke))
            ET.SubElement(fg,'strokewidth',width=str(width))
        p=ET.SubElement(fg,'path')
        for op,pts in commands(d):
            a=ET.SubElement(p,dict(M='move',L='line',Q='quad',C='curve',Z='close')[op])
            for i,(x,y) in enumerate(pts,1):
                k=str(i) if len(pts)>1 else ''
                a.set('x'+k,str(round(x,4)))
                a.set('y'+k,str(round(y,4)))
        ET.SubElement(fg,'fillstroke' if color(fill) and color(stroke) else 'fill' if color(fill) else 'stroke')
    raw=quote(ET.tostring(st,encoding='unicode'),safe="~()*!.'-_").encode('ascii')
    return b64encode(zlib.compress(raw,9)[2:-4]).decode('ascii')

@lru_cache(None)
def font_file(family,bold):
    if family=='CuteNote':return cute_face(bold)[0]
    style='Bold' if bold else 'Regular'
    return subprocess.check_output(['fc-match','-f','%{file}',family+':style='+style],text=True)

@lru_cache(128)
def measure_font(family,bold,pt):
    return ImageFont.truetype(font_file(family,bold),round(pt*8))

def text_size(t,font,bold,size):
    f=measure_font(font,bold,size)
    return max((f.getlength(line)/8 for line in t.split('\n')),default=0),len(t.split('\n'))*size*1.16

def face(t,font):
    return 'Noto Sans CJK SC' if re.search('[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]',t) and font in ('Caveat','Nunito') else font

class Document:
    def __init__(self,w,h):
        self.prs=Presentation()
        self.prs.slide_width=Pt(w)
        self.prs.slide_height=Pt(h)
        self.xml=ET.Element('mxfile',host='app.diagrams.net',compressed='false')
        self.pages=[]
        self.fonts=set()
        self.w,self.h=w,h

    def page(self,name):
        page=Canvas(self,name)
        self.pages.append(page)
        return page

    def save(self,stem):
        embed(self.prs,self.fonts,font_file)
        self.prs.save(str(stem)+'.pptx')
        ET.indent(self.xml)
        ET.ElementTree(self.xml).write(str(stem)+'.drawio',encoding='utf-8',xml_declaration=True)

class Canvas:
    def __init__(self,doc,name):
        self.doc=doc
        self.slide=doc.prs.slides.add_slide(doc.prs.slide_layouts[6])
        self.slide.name=name
        self.sh=self.slide.shapes
        page=ET.SubElement(doc.xml,'diagram',name=name,id=f'page-{len(doc.pages)+1}')
        m=ET.SubElement(page,'mxGraphModel',page='1',pageScale='1',grid='0',guides='1',connect='1',arrows='1',
                        pageWidth=px(doc.w),pageHeight=px(doc.h),background='#FFFFFF',math='0')
        self.root=ET.SubElement(m,'root')
        ET.SubElement(self.root,'mxCell',id='0')
        ET.SubElement(self.root,'mxCell',id='1',parent='0')
        self.counter=1
        self.groups={}
        self.texts=[]
        self.mathematics={}
        self.math_boxes=[]
        self.issues=[]
        self.edges=[]

    def vertex(self,b,style,text='',parent=None,ident=None):
        self.counter+=1
        if parent:
            pid,off=parent
            b=[b[0]-off[0],b[1]-off[1],b[2],b[3]]
        else:pid='1'
        cell=ET.SubElement(self.root,'mxCell',id=ident or 'v'+str(self.counter),value=text,
                           style=style,vertex='1',parent=pid)
        geom(cell,b)
        return cell

    def group(self,key,b):
        cell=self.vertex(b,'group;connectable=1;recursiveResize=1;',ident='node-'+key)
        return cell.get('id'),b

    def finish(self,key,parts):
        group=self.sh.add_group_shape(parts)
        group.name='node-'+key
        self.groups[key]=group
        return group

    def box(self,b,fill='white',stroke=INK,weight=.8,r=5,dash=False,parent=None,name='Panel',shape='box'):
        typ={'box':MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE,
             'ellipse':MSO_SHAPE.OVAL,'diamond':MSO_SHAPE.DIAMOND}[shape]
        s=self.sh.add_shape(typ,*map(Pt,b))
        clean_shape(s)
        s.name=name
        if typ==MSO_SHAPE.ROUNDED_RECTANGLE:s.adjustments[0]=min(.5,r/min(b[2:]))
        paint(s,fill,stroke,weight,dash)
        kind={'ellipse':'ellipse;','diamond':'rhombus;','box':f'rounded={int(r>0)};absoluteArcSize=1;arcSize={px(2*r)};'}[shape]
        self.vertex(b,kind+f'fillColor={css(fill)};strokeColor={css(stroke)};strokeWidth={px(weight)};dashed={int(dash)};html=0;',parent=parent)
        return s

    def text(self,t,b,size,font='Nunito',bold=False,c=INK,align='center',parent=None,name='Label',runs=None):
        font=face(t,font)
        if font=='CuteNote':
            cmap=cute_face(bold)[1]
            missing=sorted({c for c in t if not c.isspace() and ord(c) not in cmap})
            if missing:raise ValueError(f'{name}: CuteNote lacks {missing}. Choose a covering face for the whole label.')
        self.doc.fonts.add(font)
        # Allow room for broader fallback lettering in the browser.
        web_face={'CuteNote':'CuteNote, Shantell Sans, Segoe Print, Arial, sans-serif',
                  'Caveat':'Caveat, Comic Sans MS, cursive','Nunito':'Nunito, Segoe UI, Arial, sans-serif',
                  'Noto Sans CJK SC':'Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif'}.get(font,font)
        web_size=size
        if font=='Caveat':
            fw=text_size(t,'Liberation Sans',True,size)[0]
            web_size=size*min(.94,.88*b[2]/max(1,fw))
            if web_size<.7*size:self.issues.append(f'{name}: allow more room for handwriting fallback')
        s=self.sh.add_textbox(*map(Pt,b))
        s.name=name+' | '+t.replace('\n',' ')[:60]
        s.fill.background()
        s.line.fill.background()
        tf=s.text_frame
        tf.clear()
        tf.auto_size=MSO_AUTO_SIZE.NONE
        tf.word_wrap=False
        tf.vertical_anchor=MSO_ANCHOR.MIDDLE
        tf.margin_left=tf.margin_top=tf.margin_right=tf.margin_bottom=0
        for n,line in enumerate(t.split('\n')):
            p=tf.add_paragraph() if n else tf.paragraphs[0]
            p.alignment=dict(center=PP_ALIGN.CENTER,left=PP_ALIGN.LEFT,right=PP_ALIGN.RIGHT)[align]
            p.space_before=p.space_after=Pt(0)
            p.line_spacing=Pt(size*1.16)
            for kind,chunk in (runs or [('',line)]):
                r=p.add_run()
                r.text=chunk
                r.font.name=font
                r.font.size=Pt(size)
                r.font.bold=bold
                if font=='CuteNote':r.font.italic=False
                r.font.color.rgb=rgb(c)
                if kind:
                    r._r.get_or_add_rPr().set('baseline','-23500' if kind=='sub' else '32000')
                sub(r._r.get_or_add_rPr(),'a:ea',typeface=font)
        style=('text;html=0;whiteSpace=nowrap;verticalAlign=middle;spacing=0;spacingTop=0;spacingBottom=0;'
               'spacingLeft=0;spacingRight=0;overflow=visible;strokeColor=none;fillColor=none;'
               f'align={align};fontSize={px(web_size)};fontStyle={int(bold)};fontColor={css(c)};fontFamily={web_face};')
        self.texts.append(t)
        mw,mh=text_size(t,font,bold,size)
        if runs:
            self.math_boxes.append((t,b))
            html=''.join(f'<{k}>{escape(s)}</{k}>' if k else escape(s) for k,s in runs)
            st=style.replace('html=0;', 'html=1;')
            if font=='Liberation Serif':st=st.replace('fontFamily=Liberation Serif;', 'fontFamily=Liberation Serif, Times New Roman, serif;')
            cell=self.vertex(b,st,html,parent)
            self.mathematics[s.name]=(cell.get('id'),runs,html)
            mw=sum(text_size(s,font,bold,size*(.84 if k else 1))[0] for k,s in runs)
            mh=size*1.32
        else:
            self.vertex(b,style,t,parent)
        if mw>b[2]+.75 or mh>b[3]+1:
            self.issues.append(f'{name}: {t!r} needs {mw:.1f} x {mh:.1f} pt, has {b[2]:.1f} x {b[3]:.1f}')
        return s

    def picture(self,key,b,custom=None,parent=None):
        paths=art(key,custom)
        parts=[]
        for i,(d,fill,stroke,w) in enumerate(paths):
            s=self.sh.add_shape(MSO_SHAPE.RECTANGLE,*map(Pt,b))
            clean_shape(s)
            office_path(s,commands(d))
            paint(s,fill,stroke,min(b[2:])*w/100)
            s.name=f'{key} | stroke {i+1}'
            parts.append(s)
        grp=self.sh.add_group_shape(parts)
        grp.name='Illustration | '+key
        style='shape=stencil('+stencil(key,paths)+');strokeColor=#24243B;fillColor=#FFFFFF;html=0;'
        self.vertex(b,style,parent=parent)
        return grp

    def connect(self,key,src,dst,start,end,points,c,width,dash,tip):
        # Each leg is a PowerPoint connector. Keep the outside endpoints glued to the named groups.
        for i,(a,b) in enumerate(zip(points,points[1:])):
            s=self.sh.add_connector(MSO_CONNECTOR.STRAIGHT,*map(Pt,(*a,*b)))
            clean_shape(s)
            s.name=f'edge-{key}.{i+1}'
            if not i:s.begin_connect(self.groups[src],PORTS[start][0])
            last=(i==len(points)-2)
            if last:s.end_connect(self.groups[dst],PORTS[end][0])
            s.line.width=Pt(width)
            s.line.color.rgb=rgb(c)
            ln=s._element.spPr.get_or_add_ln()
            ln.set('cap','rnd')
            if dash:sub(ln,'a:prstDash',val='dash')
            sub(ln,'a:headEnd',type='none')
            sub(ln,'a:tailEnd',type=('triangle' if last and tip else 'none'),w='med',len='med')
        _,ex,ey=PORTS[start]
        _,ix,iy=PORTS[end]
        style=('edgeStyle=none;noEdgeStyle=1;rounded=0;html=0;exitPerimeter=0;entryPerimeter=0;'
               f'exitX={ex};exitY={ey};entryX={ix};entryY={iy};strokeColor={css(c)};strokeWidth={px(width)};'
               f'dashed={int(dash)};startArrow=none;endArrow={"block" if tip else "none"};endFill=1;endSize={px(width*3.3)};')
        cell=ET.SubElement(self.root,'mxCell',id='edge-'+key,source='node-'+src,target='node-'+dst,
                           style=style,edge='1',parent='1')
        g=ET.SubElement(cell,'mxGeometry',{'as':'geometry','relative':'1'})
        if len(points)>2:
            ar=ET.SubElement(g,'Array',{'as':'points'})
            for x,y in points[1:-1]:ET.SubElement(ar,'mxPoint',x=px(x),y=px(y))
        self.edges.append((key,src,dst,tip,len(points)-1))
