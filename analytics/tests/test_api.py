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
