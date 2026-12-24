import os, json, sqlite3, hashlib, secrets, hmac, time, csv, io
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from estadistica import baseline, analyze, LABEL
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('MAISON_DB',ROOT/'maison.sqlite3'))
ROLES={'administrador','supervisor','operario'}
def conn():
    c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;return c
def hashpw(p,s):return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),310000).hex()
def adduser(c,u,p,role):
    s=secrets.token_hex(16);c.execute('INSERT INTO users VALUES (?,?,?,?)',(u,s,hashpw(p,s),role))
def init():
    with conn() as c:
        c.executescript("""CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,salt TEXT,hash TEXT,role TEXT);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,username TEXT,csrf TEXT,expires INTEGER);
        CREATE TABLE IF NOT EXISTS measurements(id INTEGER PRIMARY KEY,source TEXT,phase TEXT,kind TEXT,label TEXT,vals TEXT,n INTEGER,author TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS baselines(kind TEXT PRIMARY KEY,limits TEXT,author TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,author TEXT,action TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);""")
        if not c.execute('SELECT 1 FROM users').fetchone():
            pw=os.environ.get('MAISON_ADMIN_PASSWORD') or secrets.token_urlsafe(12);adduser(c,'admin',pw,'administrador');print('Usuario inicial: admin | contraseña:',pw,flush=True)
        if not c.execute("SELECT 1 FROM measurements WHERE source='simulado'").fetchone():
            j=json.loads((ROOT/'datos/original.json').read_text())['datos']; k=json.loads((ROOT/'datos/mejora.json').read_text())
            for kind,key in [('cintura','w'),('temperatura','t'),('defectuosas','d'),('costura','c')]:
                for data,phase3 in [(j,False),(k,True)]:
                    for i,v in enumerate(data[key]):
                        phase='III' if phase3 else 'I' if i<(30 if kind=='temperatura' else 25) else 'II'
                        c.execute('INSERT INTO measurements(source,phase,kind,label,vals,n,author) VALUES(?,?,?,?,?,?,?)',('simulado',phase,kind,str(i+1),json.dumps(v if isinstance(v,list) else [v]),data['n'][i] if kind=='defectuosas' else 50 if kind=='costura' else None,'importación original'))
@asynccontextmanager
async def lifespan(app):init();yield
app=FastAPI(lifespan=lifespan)
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
@app.get('/')
def home():return FileResponse(ROOT/'static/index.html')
def auth(req,roles=None,write=False):
    token=req.cookies.get('maison_session','')
    with conn() as c:r=c.execute('SELECT s.csrf,u.username,u.role FROM sessions s JOIN users u ON s.username=u.username WHERE token=? AND expires>?',(token,int(time.time()))).fetchone()
    if not r:raise HTTPException(401,'Inicia sesión.')
    if roles and r['role'] not in roles:raise HTTPException(403,'No tienes permiso.')
    if write and not hmac.compare_digest(req.headers.get('x-csrf-token',''),r['csrf']):raise HTTPException(403,'Solicitud no autorizada.')
    return dict(r)
@app.post('/api/login')
async def login(req:Request):
    j=await req.json(); u=str(j.get('username','')); p=str(j.get('password',''))
    with conn() as c:
        r=c.execute('SELECT * FROM users WHERE username=?',(u,)).fetchone()
        if not r or len(p)>256 or not hmac.compare_digest(hashpw(p,r['salt']),r['hash']):raise HTTPException(401,'Credenciales incorrectas.')
        t=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(24); c.execute('DELETE FROM sessions WHERE expires<?',(int(time.time()),));c.execute('INSERT INTO sessions VALUES(?,?,?,?)',(t,u,csrf,int(time.time())+28800))
    resp=JSONResponse({'username':u,'role':r['role'],'csrf':csrf});resp.set_cookie('maison_session',t,httponly=True,samesite='strict',secure=os.environ.get('MAISON_SECURE')=='1',max_age=28800);return resp
@app.get('/api/me')
def me(req:Request):return auth(req)
@app.post('/api/logout')
def logout(req:Request):
    auth(req,write=True)
    with conn() as c:c.execute('DELETE FROM sessions WHERE token=?',(req.cookies.get('maison_session'),))
    r=JSONResponse({'ok':True});r.delete_cookie('maison_session');return r
def rows(c,source,phase,kind):
    a=c.execute('SELECT * FROM measurements WHERE source=? AND phase=? AND kind=? ORDER BY id',(source,phase,kind)).fetchall()
    return [dict(x)|{'values':json.loads(x['vals'])} for x in a]
def demo_ref(kind):
    j=json.loads((ROOT/'datos/original.json').read_text());v=j['V'+str(list(LABEL).index(kind)+1)]
    if kind=='defectuosas':return {'cl':v['pbar']}
    if kind=='costura':lo,cl,hi=v['lim'];return dict(lo=lo,cl=cl,hi=hi)
    lo,cl,hi,l2,c2,h2=v['dep'];return dict(lo=lo,cl=cl,hi=hi,secondary=dict(lo=l2,cl=c2,hi=h2))
@app.get('/api/dashboard')
def dashboard(req:Request,source:str='simulado',phase:str='II',kind:str='cintura'):
    auth(req)
    if source not in ('simulado','real') or kind not in LABEL or phase not in ('I','II','III'):raise HTTPException(400,'Filtro inválido.')
    with conn() as c:
        rr=rows(c,source,phase,kind); ref=c.execute('SELECT limits FROM baselines WHERE kind=?',(kind,)).fetchone()
        b=demo_ref(kind) if source=='simulado' else json.loads(ref[0]) if ref else None
        if source=='simulado' and phase=='I':
            j=json.loads((ROOT/'datos/original.json').read_text());excluded=j['V'+str(list(LABEL).index(kind)+1)]['quitados'];rr=[r for r in rr if int(r['label']) not in excluded]
        result=analyze(rr,kind,b)
        result.update({'records':rr,'baseline':b,'pareto':json.loads((ROOT/'datos/original.json').read_text())['V4']['pareto'] if source=='simulado' else {},'source':source,'phase':phase})
    return result
@app.post('/api/measurements')
async def register(req:Request):
    a=auth(req,write=True);j=await req.json()
    try:
        kind=j['kind'];phase=j['phase'];label=str(j['label']).strip();v=[float(x) for x in j['values']];n=int(j.get('n') or 0)
        import math
        if kind not in LABEL or phase not in ('I','II','III') or not label or len(label)>80 or len(v)!=(5 if kind=='cintura' else 1) or not all(math.isfinite(x) and 0<=x<=100000 for x in v):raise ValueError()
        if kind=='defectuosas' and (not 0<n<=100000 or not v[0].is_integer() or v[0]>n):raise ValueError()
        if kind=='costura' and not v[0].is_integer():raise ValueError()
    except (KeyError,ValueError,TypeError,OverflowError):raise HTTPException(400,'Medición inválida. Revisa cantidad, rango y tamaño de muestra.')
    with conn() as c:
        c.execute('INSERT INTO measurements(source,phase,kind,label,vals,n,author) VALUES(?,?,?,?,?,?,?)',('real',phase,kind,label,json.dumps(v),n if kind=='defectuosas' else 50 if kind=='costura' else None,a['username']))
        c.execute('INSERT INTO audit(author,action) VALUES(?,?)',(a['username'],'Registro '+kind+' '+label))
    return {'ok':True}
@app.post('/api/baseline')
async def approve(req:Request):
    a=auth(req,{'administrador','supervisor'},True);j=await req.json();kind=j.get('kind')
    if kind not in LABEL or j.get('confirmed') is not True:raise HTTPException(400,'Confirma que verificaste la estabilidad y las causas especiales de Fase I.')
    with conn() as c:
        rr=rows(c,'real','I',kind)
        try:b=baseline(rr,kind)
        except ValueError as e:raise HTTPException(400,str(e))
        c.execute('INSERT INTO baselines(kind,limits,author) VALUES(?,?,?) ON CONFLICT(kind) DO UPDATE SET limits=excluded.limits,author=excluded.author,created=CURRENT_TIMESTAMP',(kind,json.dumps(b),a['username']))
        c.execute('INSERT INTO audit(author,action) VALUES(?,?)',(a['username'],'Referencia aprobada '+kind))
    return {'ok':True}
@app.get('/api/users')
def users(req:Request):
    auth(req,{'administrador'})
    with conn() as c:return [dict(r) for r in c.execute('SELECT username,role FROM users')]
@app.post('/api/users')
async def useradd(req:Request):
    a=auth(req,{'administrador'},True);j=await req.json();u=str(j.get('username','')).strip();p=str(j.get('password',''));role=j.get('role')
    if not u or len(u)>50 or not 10<=len(p)<=256 or role not in ROLES:raise HTTPException(400,'Usuario, rol o contraseña incorrectos (mínimo 10 caracteres).')
    try:
        with conn() as c:adduser(c,u,p,role);c.execute('INSERT INTO audit(author,action) VALUES(?,?)',(a['username'],'Alta usuario '+u))
    except sqlite3.IntegrityError:raise HTTPException(409,'El usuario ya existe.')
    return {'ok':True}
@app.get('/api/audit')
def audit(req:Request):
    auth(req,{'administrador','supervisor'})
    with conn() as c:return [dict(r) for r in c.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 100')]
@app.get('/api/export')
def export(req:Request,source:str='simulado'):
    auth(req)
    if source not in ('real','simulado'):raise HTTPException(400,'Origen inválido.')
    b=io.StringIO();w=csv.writer(b);w.writerow(['id','origen','fase','variable','lote','mediciones','n','usuario','fecha'])
    def safe(v):
        return "'"+v if isinstance(v,str) and v[:1] in ('=','+','-','@','\t','\r') else v
    with conn() as c:
        for r in c.execute('SELECT id,source,phase,kind,label,vals,n,author,created FROM measurements WHERE source=? ORDER BY id',(source,)):w.writerow([safe(v) for v in r])
    return Response(b.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=maison.csv'})
if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=int(os.environ.get('PORT','8000')))
