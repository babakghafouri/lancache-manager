import pytest
from collector.parser import parse_line, service_for, Spool, Tailer
def line(size=100):
    return f'[steam] 192.168.1.10 / - - - [11/Dec/2026:20:00:00 +0330] "GET /depot/a?token=x HTTP/1.1" 206 {size} "-" "agent" "HIT" "cache.steamcontent.com" "bytes=0-99"\n'
def test_parse():
    e=parse_line(line())
    assert e['bytes']==100 and e['subnet']=='192.168.1.0/24' and e['path']=='/depot/a'
def test_invalid():
    with pytest.raises(ValueError): parse_line('bad line')
def test_service():
    assert service_for('generic','cdn.epicgames.com')=='Epic Games'
    assert service_for('generic','fakeepicgames.com')=='Other'
class Geo:
    def lookup(self,ip): return dict(country='Unknown',region='Unknown',city='Unknown',asn=0,isp='Unknown')
def test_rotation(tmp_path):
    p=tmp_path/'access.log';p.write_text(line())
    sp=Spool(tmp_path/'state.sqlite');t=Tailer(p,sp,Geo())
    t.step(10);p.rename(tmp_path/'access.log.1');p.write_text(line(200))
    t.step(10);t.step(10)
    assert sp.count()==2
    t.close();sp.db.close()
