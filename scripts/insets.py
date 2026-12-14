"""Shared, source-linked equations, numeric matrices and plots for both views."""
import math
import re
from itertools import pairwise

from native import text_size, INK, color as rgb

def need(test, problem):
    if not test:
        raise ValueError(problem)

def runs(expr):
    """Turn one line of x_{i} and y^{2} notation into native text runs."""
    need(isinstance(expr, str) and expr.strip() and '\n' not in expr, 'Use one equation per inset')
    out = []
    for match in re.finditer(r'([_^])\{([^{}]+)\}|[^_^{}]+|.', expr):
        kind, value = match.groups()
        if kind:
            need(out and value.strip(), 'An index needs a base and content')
            out.append(('sub' if kind == '_' else 'sup', value))
        else:
            need(match[0] not in '{}_^', 'Use _{i} or ^{2}. Nested layout requires a dedicated equation.')
            out.append(('', match[0]))
    return out

def check(data):
    for key, item in data.items():
        need(re.fullmatch(r'[A-Za-z0-9_-]+', key), 'Invalid inset ID '+key)
        need(item.get('source','').strip(), 'Missing source for '+key)
        kind = item['type']
        if kind == 'equation':
            runs(item['text'])
        elif kind == 'label':
            need(item.get('text','').strip(), 'Empty label '+key)
        elif kind == 'matrix':
            cols, rows, vals = item['columns'], item['rows'], item['values']
            for axis in (cols,rows):
                need(axis and len(axis)==len(set(axis)) and all(isinstance(s,str) and s.strip() for s in axis),
                     'Missing or duplicate axis label in '+key)
            need(len(rows)==len(vals) and all(len(row)==len(cols) for row in vals), 'Wrong dimensions in '+key)
            need(all(type(x) in (float,int) and math.isfinite(x) for row in vals for x in row),
                 'Use finite numbers in '+key)
            for series,c in item.get('series_colors',{}).items():
                need(series in rows and rgb(c), 'Unknown series or color in '+key)
            need(item.get('best') in (None, 'min', 'max'), 'Specify min or max in '+key)
            need(item.get('unit','').strip(), 'Give units or a dimensionless scale for '+key)
            need(isinstance(item.get('digits',2), int) and 0<=item.get('digits',2)<=10, 'Invalid precision in '+key)
        elif kind == 'plot':
            src = data.get(item['matrix'],{})
            need(src.get('type')=='matrix', 'Plot needs a named matrix in '+key)
            rows = item['rows']
            need(0<len(rows)<=4 and len(set(rows))==len(rows) and set(rows)<=set(src['rows']), 'Check series in '+key)
            palette = src.get('series_colors',{})
            for r,c in item.get('colors',{}).items():
                need(r in rows and rgb(c), 'Unknown series or color in '+key)
                need(r not in palette or rgb(c)==rgb(palette[r]), 'Legend disagrees with plot '+key)
            need(len(src['columns'])>=2, 'Plot needs at least two categories')
            ticks = item['ticks']
            need(len(ticks)>=2 and all(math.isfinite(t) for t in ticks) and
                 all(x<y for x,y in pairwise(ticks)), 'Check axis ticks in '+key)
            need(all(ticks[0]<=v<=ticks[-1] for r in rows for v in src['values'][src['rows'].index(r)]),
                 'Data outside plot axis in '+key)
        else:
            raise ValueError('Unknown inset type '+str(kind))

def box_label(p, text, b, size, family, bold, color, align, parent, name, fill=None):
    shapes=[]
    if fill:
        shapes.append(p.box(b,fill,None,0,0,False,parent,name+' backing'))
    shapes.append(p.text(text,b,size,family,bold,color,align,parent,name))
    return shapes

def draw(p, key, data, pos, scale):
    item = data[key]
    kind = item['type']
    x,y,w,h = b = pos['b']
    name = 'inset-'+key
    group = p.group(name,b)
    parts = [p.box(b,pos.get('fill'),pos.get('stroke'),pos.get('weight',.65*scale),
                   pos.get('radius',3*scale),False,group,name+' bounds')]
    size = pos.get('size', (9 if kind=='equation' else 8)*scale)
    font = pos.get('font','Liberation Serif' if kind=='equation' else 'Nunito')
    color = pos.get('color',INK)
    bold = pos.get('bold',False)
    if kind in ('equation','label'):
        rr = runs(item['text']) if kind=='equation' else None
        text = ''.join(s for _,s in rr) if rr else item['text']
        parts.append(p.text(text,b,size,font,bold,color,pos.get('align','center'),group,name,runs=rr))
    elif kind == 'matrix':
        rows, cols = item['rows'],item['columns']
        values, digits = item['values'],item.get('digits',2)
        dh = h/(len(rows)+1)
        left = pos.get('label_width',w*.31)
        cw = (w-left)/len(cols)
        need(min(cw,left)>0, 'Check row label width for '+key)
        shade, accent = pos.get('header','ink'),pos.get('accent','BCEBD9')
        for j,title in enumerate([item.get('corner','')]+cols):
            cell = [x+left+(j-1)*cw,y,cw,dh] if j else [x,y,left,dh]
            parts.extend(box_label(p,title,cell,size,font,True,pos.get('header_text','white'),'center',group,name,shade))
        for i,r in enumerate(rows):
            top = y+(i+1)*dh
            band = pos.get('band','grey') if i%2 else 'white'
            series = item.get('series_colors',{}).get(r)
            row_x = x
            if series:
                lead = size*.95
                a = size*.25
                parts.append(p.box([x,top,lead,dh],band,None,0,0,False,group,name+' key'))
                parts.append(p.box([x+lead*.61-a,top+dh/2-a,2*a,2*a],
                                   'white' if i%2 else series,series,size*.12,0,False,group,name+' marker',
                                   ['ellipse','diamond','box','ellipse'][i%4]))
                row_x += lead
            parts.extend(box_label(p,r,[row_x,top,left-(row_x-x),dh],size,font,True,series or color,'center',group,name,band))
            for j,v in enumerate(values[i]):
                label = f'{v:.{digits}f}'
                col = [round(row[j],digits) for row in values]
                best = item.get('best')
                win = bool(best) and round(v,digits)==(min(col) if best=='min' else max(col))
                cell = [x+left+j*cw,top,cw,dh]
                parts.extend(box_label(p,label,cell,size,font,win,color,'center',group,name,accent if win else band))
    else:
        src = data[item['matrix']]
        cols, ticks = src['columns'],item['ticks']
        sw = pos.get('weight',.75*scale)
        gap = size*1.21
        gutter = max(text_size(str(t),font,False,size)[0] for t in ticks)+size*.65
        pad = max(text_size(t,font,False,size)[0] for t in cols)/2
        l,r,top,bot = x+gutter+pad, x+w-pad, y+gap*.5, y+h-1.37*gap
        dx = (r-l)/(len(cols)-1)
        need(dx>2*pad and bot-top>=(len(ticks)-1)*gap, 'Enlarge the plot '+key)
        at = lambda v:bot-(v-ticks[0])/(ticks[-1]-ticks[0])*(bot-top)
        for t in ticks:
            yy = at(t)
            parts.append(p.text(str(t),[x,yy-gap/2,gutter,gap],size,font,False,color,'right',group,name))
            parts.append(p.box([l,yy-sw*.25,r-l,sw*.5],'AEBAC4',None,0,0,False,group,name+' rule'))
        for j,col in enumerate(cols):
            parts.append(p.text(col,[l+j*dx-pad,y+h-gap,2*pad,gap],size,font,False,color,'center',group,name))
        for i,series in enumerate(item['rows']):
            vs = src['values'][src['rows'].index(series)]
            points = [(l+j*dx,at(v)) for j,v in enumerate(vs)]
            i = src['rows'].index(series)%4 if series in src.get('series_colors',{}) else i
            ink = src.get('series_colors',{}).get(series) or item.get('colors',{}).get(series,['teal','red','ocean','violet'][i])
            line = ' '.join(('M' if j==0 else 'L')+f'{(u-x)*100/w:.4f} {(v-y)*100/h:.4f}' for j,(u,v) in enumerate(points))
            parts.append(p.picture(name+'-'+str(i),b,{name+'-'+str(i):[[line,None,ink,100*sw/min(w,h)]]},group))
            a = size*.26
            for u,v in points:
                parts.append(p.box([u-a,v-a,2*a,2*a],'white' if i%2 else ink,ink,.88*sw,0,False,
                                   group,name+' '+series,['ellipse','diamond','box','ellipse'][i]))
    p.finish(name,parts)
