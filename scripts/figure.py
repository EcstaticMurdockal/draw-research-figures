#!/usr/bin/env python3
"""Build both research layouts from a reviewed map. Use --proof for the second review."""
import argparse, json, math, re, tempfile
from pathlib import Path
from itertools import combinations
from native import Document, PORTS, INK, face, text_size
from audit import verify, render
import insets

def require(ok,msg):
    if not ok:raise ValueError(msg)

def object_at(x):
    return {'b':x} if isinstance(x,list) else dict(x)

def intersects(a,b,slack=.15):
    return min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])>slack and min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])>slack

def intrudes(p,q,b,margin=.35):
    # Clip the segment to the open interior of the bounding rectangle.
    lo,hi=0.,1.
    for k in range(2):
        a,z=b[k]+margin,b[k]+b[k+2]-margin
        d=q[k]-p[k]
        if abs(d)<1e-9:
            if p[k]<=a or p[k]>=z:return False
            continue
        l,r=sorted(((a-p[k])/d,(z-p[k])/d))
        lo,hi=max(lo,l),min(hi,r)
    return lo<hi-1e-8

def port(b,side):
    _,x,y=PORTS[side]
    return b[0]+b[2]*x,b[1]+b[3]*y

def views(spec,which):
    v=spec[which]
    return v if isinstance(v,list) else [v]

def validate(spec):
    ns,es=spec['nodes'],spec['edges']
    require(ns,'No components')
    data=spec.get('insets',{})
    insets.check(data)
    require(not any('inset-'+k in ns for k in data),'Inset and node name collision')
    for key,obj in list(ns.items())+list(es.items()):
        require(re.fullmatch(r'[A-Za-z0-9_-]+',key),'Use stable IDs for '+key)
        require(obj.get('source','').strip(),f'{key} has no source locator')
    for key,n in ns.items():
        require(n.get('title','').strip(),f'{key} requires a label')
    for key,e in es.items():
        require(e['src'] in ns and e['dst'] in ns and e.get('meaning','').strip(),f'Invalid relation {key}')
        require(e.get('kind','flow') in ('flow','return','condition','association','leader'),f'Invalid kind for {key}')
    require(len(views(spec,'paper'))==1,'Use a separate specification per paper figure')
    # Only scope approved elaborations. A typo cannot silently suppress coverage.
    optional = spec.get('paper_only',{})
    if 'paper_only' in spec:
        require(isinstance(optional,dict) and optional.get('reason','').strip(),
                'Document the approved reason for paper-only details')
        require(set(optional)<={'nodes','edges','insets','reason'}, 'Unknown paper-only field')
        for name, registry in [('nodes',ns), ('edges',es), ('insets',data)]:
            names = optional.get(name,[])
            require(isinstance(names,list) and len(set(names))==len(names) and set(names)<=registry.keys(),
                    'Unknown or repeated paper-only '+name)
    for which in ('paper','talk'):
        excluded=optional if which=='talk' else {}
        vn,ve,vi=set(),set(),set()
        for layout in views(spec,which):
            w,h=layout.get('size',[960,540])
            if which=='talk':require(abs(w/h-16/9)<.002,'Expected widescreen slide')
            vi.update(layout.get('inset_boxes',{}))
            keys=set(layout['boxes'])
            require(keys<=ns.keys(),f'Unexpected components {keys-ns.keys()}')
            vn|=keys
            for key,route in layout.get('routes',{}).items():
                e=es[key]
                require({e['src'],e['dst']}<=keys,f'{key}: place both endpoints on the same page')
                require(route.get('start','R') in PORTS and route.get('end','L') in PORTS,f'{key}: invalid port')
                require(not e.get('label') or 'label_box' in route,f'{key}: place the approved edge label')
                ve.add(key)
        for kind,seen,registry in [('nodes',vn,ns),('edges',ve,es),('insets',vi,data)]:
            expected=set(registry)-set(excluded.get(kind,[]))
            require(seen==expected,f'{which}: check {kind} IDs {seen^expected}')
        require(vn,'Each view needs at least one component')

def node(p,key,n,pos,s,custom,talk):
    x,y,w,h=b=pos['b']
    parent=p.group(key,b)
    parts=[]
    def opt(k,default):return pos.get(k,n.get(k,default))
    def wording(k):
        return n.get('talk_'+k,n.get(k,'')) if talk else n.get(k,'')
    title,detail=wording('title'),wording('detail')
    title=pos.get('wrap',title)
    normalize=lambda t:re.sub(r'\s+','',t)
    require(normalize(title)==normalize(wording('title')),f'{key}: line breaks must preserve the approved wording')
    radius=opt('radius',4*s)
    parts.append(p.box(b,opt('fill','white'),opt('stroke',INK),opt('weight',.76*s),radius,
                       opt('dash',False),parent,'Frame | '+key,opt('shape','box')))
    pic=opt('art',None)
    pad=opt('pad',3.4*s)
    gap=opt('gap',2*s)
    side=opt('axis','left')
    align=opt('align','left' if side=='left' and pic else 'center')
    tx,ty,tw,th=x+pad,y+pad,w-2*pad,h-2*pad
    title_size=opt('size',10*s)
    detail_size=opt('detail_size',8.2*s)
    title_font=opt('font','Nunito')
    detail_font=opt('detail_font','Nunito')
    title_height=title_size*1.16*(title.count('\n')+1)
    math_detail=opt('math_detail',False)
    detail_runs=insets.runs(detail) if math_detail else None
    if detail_runs:
        detail=''.join(value for _,value in detail_runs)
    detail_height=detail_size*(1.36 if math_detail else 1.16)*(detail.count('\n')+1) if detail else 0
    textgap=opt('text_gap',1.3*s) if detail else 0
    total=title_height+detail_height+textgap
    if pic and pic!='none':
        require(side in ('left','top','right'),f'Invalid art axis on {key}')
        if side=='top':
            q=opt('art_size',min(tw,th-total-gap))
            aw=opt('art_width',q)
            require(aw>0,f'{key}: use a positive illustration width')
            ab=[x+(w-aw)/2,ty+(th-total-gap-q)/2,aw,q]
            ty=ab[1]+q+gap
            th=total
        else:
            q=opt('art_size',min(th,tw*.32))
            ab=[tx if side=='left' else x+w-pad-q,y+(h-q)/2,q,q]
            if side=='left':tx+=q+gap
            tw-=q+gap
        require(q>0 and tw>0,f'{key}: enlarge the area for the illustration')
        if min(ab[0]-x,ab[1]-y,x+w-ab[0]-ab[2],y+h-ab[1]-ab[3])<-.1:p.issues.append(f'{key}: art exceeds node')
        parts.append(p.picture(pic,ab,custom,parent))
    ty+=(th-total)/2
    if ty<y+pad-.75 or ty+total>y+h-pad+.75:p.issues.append(f'{key}: increase height or reduce line count')
    parts.append(p.text(title,[tx,ty,tw,title_height],title_size,title_font,opt('bold',True),opt('color',INK),align,parent,key))
    if detail:parts.append(p.text(detail,[tx,ty+title_height+textgap,tw,detail_height],detail_size,detail_font,False,opt('detail_color','soft'),align,parent,key,runs=detail_runs))
    p.finish(key,parts)

def compose(doc,spec,v,which,i):
    talk=which=='talk'
    s=doc.w/480 if talk else doc.w/510
    p=doc.page(v.get('name',which.title()+f' {i}'))
    custom=spec.get('art',{})
    ns,es=spec['nodes'],spec['edges']
    boxes={k:object_at(x) for k,x in v['boxes'].items()}
    parts={k:x['b'] for k,x in boxes.items()}
    def bound(key,b):
        x,y,w,h=b
        require(w>0 and h>0 and x>=0 and y>=0 and x+w<=doc.w+.1 and y+h<=doc.h+.1,f'{key} out of bounds {b}')
    def label(item,key,default_size,default_font,default_bold):
        b=item['b']
        bound(key,b)
        if item.get('fill'):
            p.box(b,item['fill'],item.get('stroke'),item.get('weight',s*.65),item.get('radius',2*s),name=key+' ground')
        p.text(item['text'],b,item.get('size',default_size),item.get('font',default_font),
               item.get('bold',default_bold),item.get('color',INK),item.get('align','center'),name=key)
    for j,obj in enumerate(v.get('panels',[])):
        x,y,w,h=b=obj['b']
        bound('panel',b)
        if 'art' in obj:
            require(set(obj)=={'art','b'}, 'Use a separate panel for background art and headings')
            p.picture(obj['art'],b,custom)
            continue
        p.box(b,obj.get('fill','blue'),obj.get('stroke','soft'),obj.get('weight',.8*s),obj.get('radius',7*s),obj.get('dash',False),name='Region | '+obj.get('title',str(j)))
        if 'title' in obj:
            index='heading:'+str(j)
            tb=obj.get('title_box',[x+5*s,y+1.5*s,w-10*s,18*s])
            parts[index]=tb
            label({**obj,'text':obj['title'],'b':tb,'fill':None},index,13*s,'Caveat',True)
    for key,pos in boxes.items():
        bound(key,pos['b'])
        if v.get('math_font') and pos.get('math_detail',ns[key].get('math_detail')):
            pos={'detail_font':v['math_font'],**pos}
        node(p,key,ns[key],pos,s,custom,talk)
    for key,item in v.get('inset_boxes',{}).items():
        pos=object_at(item)
        bound(key,pos['b'])
        parts['inset:'+key]=pos['b']
        if v.get('math_font') and spec['insets'][key]['type']=='equation':
            pos={'font':v['math_font'],**pos}
        insets.draw(p,key,spec['insets'],pos,s)
    tracks=[]
    for key,r in v.get('routes',{}).items():
        e=es[key]
        src,dst=e['src'],e['dst']
        start,end=r.get('start','R'),r.get('end','L')
        pts=[port(parts[src],start),*r.get('via',[]),port(parts[dst],end)]
        for a,b in zip(pts,pts[1:]):
            require(math.dist(a,b)>.01,f'{key}: repeated waypoint')
            for x,y in (a,b):require(0<=x<=doc.w and 0<=y<=doc.h,f'{key}: route outside page')
            tracks.append((key,a,b))
        kind=e.get('kind','flow')
        p.connect(key,src,dst,start,end,pts,e.get('color','teal' if kind=='return' else INK),
                  r.get('weight',e.get('weight',1.35)*s),e.get('dash',kind in ('return','condition')),
                  kind not in ('association','leader'))
        if e.get('label'):
            lb=r['label_box']
            parts['edge-label:'+key]=lb
            label({'text':e['label'],'b':lb,'color':e.get('color',INK),'fill':r.get('ground','white')},
                  'edge-label:'+key,r.get('size',8*s),'Nunito',True)
    for j,a in enumerate(v.get('extras',[])):
        key='extra:'+str(j)
        b=a['b']
        bound(key,b)
        if not a.get('overlay'):parts[key]=b
        if 'art' in a:p.picture(a['art'],b,custom)
        else:label(a,key,9*s,'Nunito',False)
    for (a,b),(c,d) in combinations(parts.items(),2):
        if intersects(b,d):p.issues.append(f'{a} overlaps {c}')
    for edge,x,y in tracks:
        for key,b in parts.items():
            if key!='edge-label:'+edge and intrudes(x,y,b):
                p.issues.append(f'{edge} passes through {key}')
    for (i1,a,b),(i2,c,d) in combinations(tracks,2):
        if i1==i2:continue
        def turn(r,t,u):return (t[0]-r[0])*(u[1]-r[1])-(t[1]-r[1])*(u[0]-r[0])
        if turn(a,b,c)*turn(a,b,d)<0 and turn(c,d,a)*turn(c,d,b)<0:
            p.issues.append(f'crossing between {i1} and {i2}')
    if v.get('caption'):p.slide.notes_slide.notes_text_frame.text=v['caption']
    if p.issues:raise ValueError(f'{which} page {i}\n'+'\n'.join(dict.fromkeys(p.issues)))

def build(spec,which):
    layouts=views(spec,which)
    w,h=layouts[0].get('size',[960,540])
    doc=Document(w,h)
    for i,v in enumerate(layouts,1):
        require(v.get('size',[960,540])==[w,h],'Page sizes in a deck must match')
        compose(doc,spec,v,which,i)
    for key,phrase in spec.get('required_text',{}).items():
        squish=lambda t:re.sub(r'\s+','',t)
        require(any(squish(phrase) in squish(t) for page in doc.pages for t in page.texts),
                f'{which}: required wording missing ({key}) {phrase!r}')
    return doc

def unique(items):
    out={}
    for k,v in items:
        require(k not in out,'Duplicate key '+str(k))
        out[k]=v
    return out

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('map',type=Path)
    cli.add_argument('out',type=Path)
    modes=cli.add_mutually_exclusive_group(required=True)
    for mode in ('check','proof','final'):modes.add_argument('--'+mode,action='store_true')
    args=cli.parse_args()
    spec=json.loads(args.map.read_text(encoding='utf-8'),object_pairs_hook=unique)
    validate(spec)
    tag=spec.get('slug','figure')
    require(re.fullmatch(r'[A-Za-z0-9_-]+',tag),'Invalid slug')
    docs={which:build(spec,which) for which in ('paper','talk')}
    print(f'Both layouts cover {len(spec["nodes"])} nodes and {len(spec["edges"])} relations. Geometry checks passed.')
    if args.check:return
    args.out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        for which,doc in docs.items():
            stem=Path(temp)/(tag+'-'+which)
            doc.save(stem)
            verify(stem,doc)
            render(stem,doc,args.out,proof=args.proof)
    print('Proofs only.' if args.proof else 'Exported editable sources, vector PDFs and PNGs.')

if __name__=='__main__':main()
