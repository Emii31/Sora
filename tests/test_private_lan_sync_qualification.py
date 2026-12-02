from pathlib import Path
import pytest
from scripts.qualify_native_memory_sync import lan_address, qualify
from scripts.qualify_memory_sync import Backend


@pytest.mark.parametrize('address',['0.0.0.0','8.8.8.8','100.64.0.1','169.254.1.2','example.com','::1'])
def test_test_listener_refuses_wildcard_public_linklocal_and_names(tmp_path,address):
    directory=tmp_path/'must-not-exist'
    with pytest.raises(ValueError):Backend(directory,private_bind=address)
    assert not directory.exists()
    with pytest.raises(ValueError):lan_address(address)


def test_lan_mode_requires_both_private_endpoints_before_device_access(tmp_path,monkeypatch):
    import scripts.qualify_native_memory_sync as q
    monkeypatch.setattr(q,'apk_identity',lambda *_:pytest.fail('Must validate LAN before ADB'))
    for host,phone in [('192.168.1.2',None),(None,'192.168.1.3'),('8.8.8.8','192.168.1.3')]:
        with pytest.raises(ValueError):qualify(Path('app'),Path('test'),Path('aapt'),tmp_path,lan_host=host,phone_wifi=phone)


def test_default_owner_backend_still_binds_loopback(tmp_path):
    backend=Backend(tmp_path/'owner')
    assert backend.private_bind=='127.0.0.1'
    assert lan_address('192.168.1.2')=='192.168.1.2'
    assert lan_address('10.1.2.3')=='10.1.2.3'
    assert lan_address('172.16.1.2')=='172.16.1.2'


@pytest.mark.parametrize('port',[-1,65536,True,'19443'])
def test_test_port_rejected_before_any_listener_or_files(tmp_path,port):
    directory=tmp_path/'must-not-exist'
    with pytest.raises(ValueError):Backend(directory,private_port=port)
    assert not directory.exists()
