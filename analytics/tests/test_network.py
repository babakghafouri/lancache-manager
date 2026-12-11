from backend.network import NetworkSampler, parse_netdev, preferred

def test_netdev_and_preference():
    data=parse_netdev("eth0: 100 0 0 0 0 0 0 0 200 0 0 0 0 0 0 0\nveth1: 900 0 0 0 0 0 0 0 900 0 0 0 0 0 0 0")
    assert data=={'eth0':(100,200),'veth1':(900,900)}
    assert preferred(data)=='eth0'

def test_rates_reset_and_interface_removal():
    s=NetworkSampler()
    s.sample({'eth0':(100,200)},10,'a')
    assert s.snapshot()['points']==[]
    s.sample({'eth0':(300,600)},12,'b')
    assert s.snapshot()['points']==[{'ts':'b','rx_bps':800,'tx_bps':1600}]
    s.sample({'eth0':(1,2)},13,'c')
    assert not s.snapshot()['points']
    s.sample({'eth1':(10,20)},14,'d')
    assert s.snapshot('eth0')['interface']=='eth1'

def test_missing_source(tmp_path):
    s=NetworkSampler(str(tmp_path/'missing'))
    s.read()
    assert not s.snapshot()['available']
