"""Read-only public deployment smoke checks; POST only empty probes to blocked model routes."""
import argparse
import json
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

EXPECTED = {'battery','motor','inverter','thermal','charging'}

def verify(base):
    def request(path, payload=None):
        req = Request(base.rstrip('/')+path, data=None if payload is None else json.dumps(payload).encode(),
                      headers={'Content-Type':'application/json','User-Agent':'HealthCar-release-smoke/1'})
        try:
            with urlopen(req,timeout=30) as r:
                return r.status,r.read()
        except HTTPError as e:
            return e.code,e.read()
    checks=[]
    def check(name,fn):
        try:
            fn()
            checks.append({'check':name,'status':'PASS'})
        except Exception as e:
            checks.append({'check':name,'status':'FAIL','reason':str(e)})
    def obj(path):
        code,b=request(path)
        assert code==200, f'{path}: HTTP {code}'
        return json.loads(b)
    def health():
        d=obj('/api/health')
        assert d['status']=='ok' and d['version']=='3.9.0', 'Unexpected service version'
    def page():
        code,b=request('/models')
        assert code==200 and b'RECORDED LOCAL VERIFICATION' in b, 'Updated UI not served'
    def catalog():
        d=obj('/api/models')
        assert d['product_version']=='3.9.0' and d['field_validated'] is False
        rows=d['components'];m={r['id']:r for r in rows}
        assert len(rows)==d['component_count']==5 and set(m)==EXPECTED
        assert all(r['field_validated'] is False and r['status']!='unavailable' for r in rows)
        for state in ('historical_inference','archive_only','unavailable'):
            assert d['counts'][state]==sum(r['status']==state for r in rows)
        for k,n in [('thermal',7629),('charging',155841)]:
            p=m[k]['local_verification']
            assert m[k]['status']=='archive_only'
            assert p['status']=='recorded_local_parity' and p['rows']==n
            assert 0<=p['max_abs_delta']<=1e-9 and p['server_inference_verified'] is False and p['field_validated'] is False
    def metadata(path):
        d=obj(path)
        assert d['field_validated'] is False
    def blocked(path):
        code,b=request(path,{})
        assert code==503 and 'error' in json.loads(b), f'Unexpected HTTP {code}'
    check('Health / version',health)
    check('Model Center HTML',page)
    check('Five-component catalog and scoped parity',catalog)
    for path in ('/api/ml/original','/api/ml/motor','/api/ml/inverter','/api/ml/thermal','/api/ml/charging'):
        check('GET '+path,lambda p=path:metadata(p))
    for path in ('/api/ml/thermal','/api/ml/charging'):
        check('POST blocked '+path,lambda p=path:blocked(p))
    return checks

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',default='https://healthcar-telemetry.onrender.com')
    a=parser.parse_args();checks=verify(a.base)
    print(json.dumps({'checks':checks,'passed':sum(c['status']=='PASS' for c in checks),'total':len(checks)},indent=2))
    sys.exit(0 if all(c['status']=='PASS' for c in checks) else 1)
