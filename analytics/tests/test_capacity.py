from backend.capacity import cache_capacity

def test_capacity(tmp_path):
    assert not cache_capacity(tmp_path)['available']
    x=cache_capacity(tmp_path,True)
    assert x['available'] and x['scope']=='cache_filesystem'
    assert x['used_bytes']+x['free_bytes']+x['reserved_bytes']==x['total_bytes']>0
    assert 0<=x['used_pct']<=100 and ':' in x['device']

def test_missing_capacity(tmp_path):
    assert not cache_capacity(tmp_path/'missing',True)['available']
