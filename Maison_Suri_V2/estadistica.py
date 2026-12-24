"""Cálculos CEP, sin dependencias externas."""
import math, statistics as st
from statistics import NormalDist
META={'cintura':66,'temperatura':150,'defectuosas':.05,'costura':6}
LABEL={'cintura':'Cintura (cm)','temperatura':'Temperatura (°C)','defectuosas':'Proporción defectuosa','costura':'Defectos por 50 prendas'}
SPEC={'cintura':(65,67),'temperatura':(145,155)}
def baseline(rows,kind):
    if len(rows)<20: raise ValueError('Se necesitan al menos 20 observaciones de referencia verificadas.')
    if kind=='cintura':
        vals=[st.mean(r['values']) for r in rows]; ranges=[max(r['values'])-min(r['values']) for r in rows]
        cl=st.mean(vals); mr=st.mean(ranges)
        return {'cl':cl,'lo':cl-.577*mr,'hi':cl+.577*mr,'secondary':{'cl':mr,'lo':0,'hi':2.114*mr},'sigma':mr/2.326}
    if kind=='temperatura':
        vals=[r['values'][0] for r in rows]; mr=st.mean(abs(b-a) for a,b in zip(vals,vals[1:])); cl=st.mean(vals)
        return {'cl':cl,'lo':cl-2.66*mr,'hi':cl+2.66*mr,'secondary':{'cl':mr,'lo':0,'hi':3.267*mr},'sigma':mr/1.128}
    if kind=='defectuosas': return {'cl':sum(r['values'][0] for r in rows)/sum(r['n'] for r in rows)}
    cl=st.mean(r['values'][0] for r in rows)
    return {'cl':cl,'lo':max(0,cl-3*math.sqrt(cl)),'hi':cl+3*math.sqrt(cl)}
def streak(points,cl):
    run=[]; sign=0; flagged=set()
    for i,y in enumerate(points):
        s=(y>cl)-(y<cl)
        if s==0:run=[];sign=0;continue
        if s!=sign:run=[];sign=s
        run.append(i)
        if len(run)>=8:flagged.update(run)
    return flagged
def analyze(rows,kind,b):
    if not rows:return {'points':[],'secondary':[],'summary':{},'warnings':[]}
    p=[]; s=[]; vals=[]
    for i,r in enumerate(rows):
        a=r['values']; vals.extend(a)
        v=st.mean(a) if kind=='cintura' else a[0]/r['n'] if kind=='defectuosas' else a[0]
        if b:
            cl=b['cl']; lo=b.get('lo'); hi=b.get('hi')
            if kind=='defectuosas':
                d=3*math.sqrt(cl*(1-cl)/r['n']);lo=max(0,cl-d);hi=min(1,cl+d)
        else:cl=lo=hi=None
        p.append({'label':r['label'],'value':v,'cl':cl,'lo':lo,'hi':hi,'out':b is not None and (v<lo or v>hi),'run':False})
        if kind=='cintura' or (kind=='temperatura' and i and (r.get('source')!='simulado' or int(r['label'])-int(rows[i-1]['label'])==1)):
            v2=max(a)-min(a) if kind=='cintura' else abs(a[0]-rows[i-1]['values'][0]); q=b.get('secondary') if b else None
            s.append({'label':r['label'],'value':v2,'cl':q['cl'] if q else None,'lo':q['lo'] if q else None,'hi':q['hi'] if q else None,'out':q is not None and (v2<q['lo'] or v2>q['hi']),'run':False})
    if b:
        for i in streak([x['value'] for x in p],b['cl']):p[i]['run']=True
    signals=sum(x['out'] or x['run'] for x in p)+sum(x['out'] for x in s)
    mean=sum(r['values'][0] for r in rows)/sum(r['n'] for r in rows) if kind=='defectuosas' else st.mean(vals)
    summary={'mean':mean,'count':len(rows),'signals':signals if b else None}
    warnings=[]
    if kind in SPEC:
        L,U=SPEC[kind]; sd=st.stdev(vals) if len(vals)>1 else 0
        sig=(st.mean(max(r['values'])-min(r['values']) for r in rows)/2.326 if kind=='cintura' else st.mean(abs(x-y) for x,y in zip(vals,vals[1:]))/1.128 if len(vals)>1 else 0)
        for name,d in [('short',sig),('global',sd)]:
            if d>0:
                nd=NormalDist(mean,d);summary.update({('cp' if name=='short' else 'pp'):(U-L)/(6*d),('cpk' if name=='short' else 'ppk'):min(U-mean,mean-L)/(3*d),'ppm_'+name:(nd.cdf(L)+1-nd.cdf(U))*1e6})
        summary['observed_out']=sum(x<L or x>U for x in vals)
        warnings.append('Capacidad estimada con muestras de la fase seleccionada; PPM normal teórico, no defectos observados. Interpretar solo con estabilidad y normalidad.')
    if kind=='costura':summary['dhu']=mean*2
    if kind=='defectuosas':summary['units']=sum(r['n'] for r in rows);summary['defective']=sum(r['values'][0] for r in rows)
    if not b:warnings.append('Sin referencia aprobada: no se calculan señales de control.')
    elif signals:warnings.append('Hay señales de causas especiales: investigar antes de afirmar capacidad.')
    return {'points':p,'secondary':s,'summary':summary,'warnings':warnings}
