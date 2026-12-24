import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
import app as m
class TestSystem(unittest.TestCase):
 def test_flow(self):
  with tempfile.TemporaryDirectory() as tmp:
   m.DB=Path(tmp)/'test.sqlite';os.environ['MAISON_ADMIN_PASSWORD']='PruebaSegura2026!'
   with TestClient(m.app) as c:
    self.assertEqual(c.get('/api/dashboard').status_code,401)
    r=c.post('/api/login',json={'username':'admin','password':'PruebaSegura2026!'});self.assertEqual(r.status_code,200);h={'x-csrf-token':r.json()['csrf']}
    j=c.get('/api/dashboard?kind=cintura&phase=II').json()
    self.assertEqual(len(j['points']),10);self.assertEqual(sum(p['out'] for p in j['points']),6)
    self.assertAlmostEqual(j['summary']['mean'],66.3244,4)
    j=c.get('/api/dashboard?kind=defectuosas&phase=III').json();self.assertAlmostEqual(j['summary']['mean'],90/3050)
    j=c.get('/api/dashboard?kind=costura&phase=III').json();self.assertAlmostEqual(j['summary']['dhu'],8.8)
    self.assertEqual(c.post('/api/users',json={'username':'operario','password':'Operario12345','role':'operario'},headers=h).status_code,200)
    self.assertEqual(c.post('/api/measurements',json={},headers=h).status_code,400)
    for i in range(20):
     r=c.post('/api/measurements',headers=h,json={'kind':'cintura','phase':'I','label':f'L{i}','values':[65.8,66,66.1,66.2,65.9]});self.assertEqual(r.status_code,200)
    self.assertEqual(c.post('/api/baseline',headers=h,json={'kind':'cintura','confirmed':True}).status_code,200)
    self.assertEqual(c.post('/api/measurements',headers=h,json={'kind':'cintura','phase':'II','label':'L21','values':[66.8]*5}).status_code,200)
    self.assertTrue(c.get('/api/dashboard?source=real&phase=II').json()['points'][0]['out'])
    self.assertEqual(c.get('/api/export?source=real').status_code,200)
    self.assertEqual(c.post('/api/logout',json={},headers=h).status_code,200)
    u=c.post('/api/login',json={'username':'operario','password':'Operario12345'}).json();oh={'x-csrf-token':u['csrf']}
    self.assertEqual(c.get('/api/users').status_code,403)
    self.assertEqual(c.post('/api/baseline',headers=oh,json={'kind':'cintura','confirmed':True}).status_code,403)
    self.assertEqual(c.post('/api/measurements',json={'kind':'costura','phase':'II','label':'test','values':[4]}).status_code,403)
    self.assertEqual(c.post('/api/measurements',headers=oh,json={'kind':'costura','phase':'II','label':'test','values':[4]}).status_code,200)
    self.assertEqual(c.post('/api/measurements',headers=oh,json={'kind':'defectuosas','phase':'II','label':'bad','values':[12],'n':10}).status_code,400)
if __name__=='__main__':unittest.main()
