import pytest

from mch.main import (
    get_interface_data,
    get_mac_address,
    get_mac_addresses_data,
    get_net_interfaces_data,
    list_net_interfaces,
)
from tests.conf import vni_in_test

pytestmark = pytest.mark.vni


vni_name = vni_in_test["ifname"]
vni_mac = vni_in_test["address"]


class TestVNIAvailability:
    def test_vni_is_available(self):
        iface_data = get_interface_data(iface=vni_name)
        assert vni_name == iface_data.get("ifname")
        assert vni_mac == iface_data.get("address")

    def test_vni_get_mac_address(self):
        mac_address = get_mac_address(iface=vni_name)
        assert vni_mac == mac_address

    def test_vni_in_get_interfaces_data(self):
        ifaces_data = get_net_interfaces_data()
        vni_is_available = False
        for item in ifaces_data:
            if item.get("ifname") == vni_name:
                vni_is_available = True
                break
        assert vni_is_available

    def test_vni_in_list_net_interfaces(self):
        ifaces_list = list_net_interfaces()
        assert vni_name in ifaces_list

    def test_vni_in_mac_addresses_data(self):
        vni_mac_is_available = False
        mac_addresses_data = get_mac_addresses_data()
        for mac_data in mac_addresses_data:
            if vni_mac == mac_data.get("address"):
                vni_mac_is_available = True
                break
        assert vni_mac_is_available
