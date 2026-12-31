"""which moving parts of the kitchen touch something on their way: roof 0..1, lids 0..1 (also one alone), ovens"""
import bpy, os, sys; HERE=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(HERE,'tfk_pictures.py'),encoding='utf8').read(); sys.argv=['x','--','none']; exec(compile(src,os.path.join(HERE,'tfk_pictures.py'),'exec'))
from mathutils.bvhtree import BVHTree
import itertools
def trees():
    bpy.context.view_layer.update(); T={}
    for o in O:
        p=o.get('part')
        if p in (None,'') or p.startswith('fan') and o.hide_render or o.type!='MESH': continue
        v,f=T.setdefault(p,([],[])); k=len(v); v+= [o.matrix_world@q.co for q in o.data.vertices]; m=len(f); f+=[tuple(i+k for i in q.vertices) for q in o.data.polygons]; N.setdefault(p,[]).extend([o.name]*len(o.data.polygons))
    return {p:BVHTree.FromPolygons(v,f) for p,(v,f) in T.items()}
from collections import Counter
def test(tag,roof,lids,only=None,left=1):
    global N; N={}; move(roof,lids,left)
    if only:
        for o in O:
            if (o.get('part') or '').startswith(('lid','oven')) and o['part'] not in only: o.matrix_world=Matrix()
    T=trees(); C=Counter()
    for a,b in itertools.combinations(T,2):
        if not ({a,b}&{*TFK,*TFK_FAN}): continue
        for i,j in T[a].overlap(T[b]): C[(N[a][i],N[b][j])]+=1
    return C
rest=test('rest',0,0); print('CLASH rest', [(k,v) for k,v in rest.most_common(60)])
for tag,r,l,o in [('r.1',.1,0,None),('r.3',.3,0,None),('r.5',.5,0,None),('r.8',.8,0,None),('r1',1,0,None),('l.3',1,.3,None),('l.6',1,.6,None),('l1',1,1,None),('one',1,1,['lid_fl']),('s.3',.3,0,None),('s.6',.6,0,None),('s1',1,1,None)]:
    C=test(tag,r,l,o,0 if tag[0]=='s' else 1); print('CLASH',tag,[(k,v) for k,v in C.most_common(200) if k not in rest and k[::-1] not in rest][:30])
