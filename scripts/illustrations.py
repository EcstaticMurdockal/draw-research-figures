"""Editable comic motifs. Paths use a square 100-unit viewBox and absolute commands."""
import re

INK, TEAL, DARK, BUTTER, CORAL, SKY, LILAC = ('24243B','8AE0CA','479C98','FFD273','FF957C','A4CBFF','B9AEF4')
WHITE, PAPER, SHADE = 'FFFFFF','FFFCF5','DCE2EE'

def path(d, fill=None, stroke=INK, width=2.5):
    return [d, fill, stroke, width]

def oval(x,y,rx,ry,fill,stroke=INK,width=2.5):
    a,b=rx*.552285,ry*.552285
    return path(f'M{x-rx} {y} C{x-rx} {y-b} {x-a} {y-ry} {x} {y-ry} C{x+a} {y-ry} {x+rx} {y-b} {x+rx} {y} C{x+rx} {y+b} {x+a} {y+ry} {x} {y+ry} C{x-a} {y+ry} {x-rx} {y+b} {x-rx} {y} Z',fill,stroke,width)

def rect(x,y,w,h,r,fill,stroke=INK,width=2.5):
    b,e=x+w,y+h
    return path(f'M{x+r} {y} L{b-r} {y} Q{b} {y} {b} {y+r} L{b} {e-r} Q{b} {e} {b-r} {e} L{x+r} {e} Q{x} {e} {x} {e-r} L{x} {y+r} Q{x} {y} {x+r} {y} Z',fill,stroke,width)

def commands(d):
    if re.search(r'[^MLQCZ0-9.,+\s-]',d):
        raise ValueError('Use absolute M L Q C Z commands with a command for each segment')
    tokens=iter(re.findall(r'[MLQCZ]|[-+]?(?:\d+\.?\d*|\.\d+)',d))
    for op in tokens:
        if op not in ('M','L','C','Q','Z'):
            raise ValueError(f'Expected an explicit path command, found {op}')
        pts=[(float(next(tokens)),float(next(tokens))) for _ in range(dict(M=1,L=1,Q=2,C=3,Z=0)[op])]
        yield op,pts

def guide(action):
    # A little ink-drop field researcher with two sprouting leaves.
    a=[oval(47,89,36,5,SHADE,None),
       path('M45 31 Q38 7 25 8 Q23 23 45 31 Z',TEAL),
       path('M44 30 Q47 5 67 5 Q65 22 44 30 Z',BUTTER),
       path('M40 28 Q11 30 15 66 Q8 83 24 84 Q26 94 38 85 Q49 91 59 85 Q75 94 74 81 Q88 73 78 57 Q77 25 40 28 Z',TEAL),
       path('M18 58 Q19 39 32 35',None,WHITE,3.5),
       oval(33,65,6,3,'FFAD95',None),oval(70,63,5,3,'FFAD95',None)]
    if action=='think':
        a.extend([path('M34 44 Q38 39 44 42 M56 41 L64 39',None,INK,2.3),
                  oval(40,52,3.4,5,INK,None),oval(61,49,3.4,5,INK,None),
                  oval(53,61,3.3,3.3,WHITE),path('M68 76 Q54 65 47 71 Q43 79 59 80',TEAL),
                  path('M75 23 Q70 8 85 10 C98 12 91 23 86 24 Q82 25 83 30',None,INK,4),
                  oval(84,36,2.5,2.5,INK,None)])
    elif action=='read':
        a.extend([path('M32 51 Q38 58 44 51 M57 50 Q63 57 69 50 M48 57 Q51 61 54 57'),
                  path('M13 61 Q32 60 49 72 Q67 59 89 61 L88 86 Q64 85 49 95 Q31 85 13 86 Z',PAPER),
                  path('M49 72 L49 95 M21 69 L38 74 M21 75 L34 79 M59 75 L81 69 M59 81 L75 77',None,INK,1.8),
                  oval(15,76,6,7,TEAL),oval(87,76,6,7,TEAL)])
    else:
        a.extend([oval(40,52,3.4,5,INK,None),oval(61,51,3.4,5,INK,None),path('M46 61 Q51 67 56 61')])
        if action=='inspect':
            a.extend([path('M73 61 L92 79 Q98 89 88 89 L68 67 Z',BUTTER),
                      oval(63,51,18.5,18.5,'A8B3DA'),oval(63,51,14,14,'E3FCFF'),
                      oval(65,52,5,7,INK,None),oval(67,49,1.8,2,WHITE,None),
                      path('M53 49 Q54 43 60 41',None,WHITE,3),oval(79,77,6,6,TEAL),
                      path('M82 33 L90 27 M86 43 L96 41 M73 27 L76 19')])
        else:
            a.extend([path('M63 78 L82 37 L92 42 L72 82 L61 90 Z',BUTTER),
                      path('M82 37 L85 30 Q88 25 96 34 L92 42 Z',CORAL),
                      path('M63 78 L72 82 M61 90 L63 83 L67 86 Z',INK),
                      oval(69,71,7,6,TEAL)])
    return a

def art(key,custom=None):
    if custom and key in custom: return custom[key]
    if key in ('read','think','inspect','write'): return guide(key)
    if key=='timer':
        return [rect(41,5,20,8,2,CORAL),rect(46,13,10,9,1,WHITE),path('M74 29 L82 19 L90 26 L82 36 Z',BUTTER),
                oval(50,56,37,37,SKY),oval(50,56,30,30,PAPER),path('M50 30 L50 56 L74 66 Q87 37 50 30 Z',BUTTER,None),
                path('M50 30 L50 35 M50 77 L50 82 M25 56 L30 56 M70 56 L75 56 M50 56 L62 38',None,INK,3.3),oval(50,56,3,3,CORAL),
                path('M8 17 L16 26 M21 11 L26 18 M5 32 L12 35')]
    if key in ('cards','masked','reveal'):
        a=[path('M9 23 L74 9 L88 66 L23 85 Z',LILAC),path('M22 12 L92 23 L81 78 L11 67 Z',BUTTER),
           rect(9,29,80,55,6,PAPER),rect(16,37,66,40,4,WHITE,INK,1.6),
           path('M25 47 L46 47 M25 54 L40 54 M25 61 L44 61',None,INK,2.6)]
        if key=='masked':
            a += [rect(50,39,30,36,3,SKY),path('M59 51 Q60 44 66 46 C75 47 71 55 66 57 L65 61'),oval(65,66,1.8,1.8,INK,None)]
        else:
            a += [path('M55 58 Q55 46 66 47 Q78 48 75 62 Q70 74 65 68 Q54 72 55 58 Z',CORAL),path('M65 50 Q68 38 76 42 Q72 49 65 50 Z',TEAL)]
            if key=='reveal': a += [path('M83 20 L89 10 M89 27 L97 22 M74 18 L74 9')]
        return a
    if key in ('record','form','checklist'):
        a=[rect(15,15,66,78,7,SKY),rect(22,22,52,64,3,PAPER),rect(32,10,31,16,5,BUTTER),
           oval(47,12,6,6,BUTTER),path('M45 38 L65 38 M45 54 L62 54 M45 70 L59 70')]
        for y in (33,49,65):
            a += [rect(29,y,10,10,2,TEAL if key=='checklist' else WHITE)]
            if key=='checklist':a += [path(f'M30 {y+4} L34 {y+8} L41 {y-1}')]
        if key=='record':a += [path('M59 71 L83 28 L93 34 L69 77 L57 85 Z',BUTTER),path('M83 28 L86 23 Q90 19 96 29 L93 34 Z',CORAL),path('M59 71 L69 77 M58 84 L62 77')]
        return a
    if key=='people':
        a=[]
        for x,y,c,hair in [(23,39,LILAC,INK),(76,38,BUTTER,'AB634F'),(50,54,TEAL,'62403F')]:
            a+=[rect(x-17,y+9,34,26,12,c),oval(x,y,13,14,'FFD6AF'),
                path(f'M{x-13} {y+1} Q{x-19} {y-18} {x} {y-16} Q{x+15} {y-17} {x+14} {y-3} Q{x+3} {y-4} {x-1} {y-10} Q{x-4} {y-2} {x-13} {y+1} Z',hair),
                oval(x-5,y+1,1.5,2,INK,None),oval(x+5,y+1,1.5,2,INK,None),path(f'M{x-3} {y+7} Q{x} {y+9} {x+3} {y+7}',None,INK,1.6)]
        return a
    if key=='state':
        return [path('M14 22 L14 76 C14 98 86 98 86 76 L86 22 Z',LILAC),
                oval(50,22,36,12,'E4DEFF'),path('M14 42 C14 64 86 64 86 42 M14 60 C14 82 86 82 86 60'),
                path('M23 39 L23 43 M23 58 L23 62 M23 76 L23 80',None,WHITE,3.5)]
    if key=='filter':
        return [path('M10 32 L41 69 L41 92 L59 84 L59 69 L90 32 Z',LILAC),oval(50,32,40,9,'E2DCFD'),
                oval(26,13,7,7,TEAL),rect(45,14,12,12,2,BUTTER),oval(72,11,7,7,CORAL),path('M32 49 L44 63',None,WHITE,3)]
    if key=='model':
        return [path('M14 50 L6 50 M86 50 L94 50 M49 28 L49 12 M32 80 L32 92 M68 80 L68 92',None,INK,4),
                oval(49,11,6,6,CORAL),rect(10,24,80,58,14,SKY),rect(19,32,62,40,10,PAPER),
                oval(34,49,4,6,INK,None),oval(66,49,4,6,INK,None),path('M43 56 Q50 65 57 56'),path('M25 60 L32 60 M68 60 L75 60',None,CORAL,4)]
    if key=='compare':
        return [path('M11 29 L89 29 M50 22 L50 83 M32 85 L68 85',None,INK,4),
                path('M8 62 L24 30 L41 62 M59 62 L76 30 L92 62'),oval(50,28,6,6,BUTTER),
                path('M5 61 Q25 88 44 61 Z',SKY),path('M56 61 Q76 88 95 61 Z',CORAL)]
    if key=='lens':
        return [path('M56 65 L80 90 Q86 96 93 84 L66 57 Z',LILAC),oval(42,42,33,33,TEAL),
                oval(42,42,26,26,'EFFBFF'),path('M24 36 Q26 26 38 23',None,WHITE,5),path('M34 38 L34 48 M49 38 L49 48',None,INK,3)]
    if key=='none':return []
    raise ValueError('Unknown illustration '+str(key)+'. Add a custom path motif or supply an existing one.')
