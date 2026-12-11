import ipaddress

from gatepilot.__main__ import lan_addresses, lan_hostnames


def test_lan_addresses_are_private_and_never_loopback():
    for raw in lan_addresses():
        ip = ipaddress.ip_address(raw)
        assert ip.is_private and not ip.is_loopback and not ip.is_link_local


def test_lan_hostnames_include_a_local_name():
    names = lan_hostnames()
    assert names and all(n == n.lower() for n in names) and "." in names[-1]
