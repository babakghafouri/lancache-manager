from datetime import datetime
import pytest
from fastapi import HTTPException
from backend.main import window, conditions, timeseries
def test_window():
    assert window('15m')[2]==900
    with pytest.raises(HTTPException): window('bad')
    with pytest.raises(HTTPException): window('custom',datetime.now(),datetime.now())
def test_filters():
    w,p,*_=conditions('1h',None,None,'192.168.1.9/24',"' OR 1=1",'HIT',"' UNION SELECT")
    assert p['ip']=='192.168.1.0/24' and 'OR 1=1' not in w and 'UNION SELECT' not in w
def test_timeseries(monkeypatch):
    import backend.main as api
    monkeypatch.setattr(api,'query',lambda *a,**k:[])
    assert all(p['hit_bps']==0 for p in timeseries('15m')['points'])

def test_buckets():
    from backend.main import bucket
    assert bucket(900,True)==1 and bucket(3600,True)==1 and bucket(2592000)>=3600
def test_kpi_response(monkeypatch):
    import backend.main as api
    def fake(sql,params):
        if 'max(rate)' in sql:return [{'peak_bps':8000}]
        return [{'total_bytes':1500,'hit_bytes':1000,'miss_bytes':500,'requests':2,'unique_ips':1}]
    monkeypatch.setattr(api,'query',fake)
    result=api.kpi('15m');assert result['peak_bps']==8000 and result['peak_bucket_seconds']==1 and result['total_bytes']==1500
