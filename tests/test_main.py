import re

from mch.main import (
    MAC_PATTERN,
    get_interface_data,
    get_mac_address,
    get_mac_addresses_data,
    get_net_interfaces_data,
    list_net_interfaces,
)


class TestGetInterfacecData:
    def test_get_interfaces_data_output(self):
        result = get_net_interfaces_data()
        assert isinstance(result, list)
        assert len(result) > 0

    def test_get_interfaces_data_single_interface(self):
        output = get_net_interfaces_data()
        iface_data = output[0]

        assert isinstance(iface_data, dict)

        assert "ifname" in iface_data
        iface_name = iface_data.get("ifname")
        assert iface_name is not None
        assert isinstance(iface_name, str)

        assert "address" in iface_data
        iface_mac = iface_data.get("address")
        assert iface_mac is not None
        assert isinstance(iface_mac, str)


class TestListNetInterfaces:
    def test_list_net_interfaces_output(self):
        output = list_net_interfaces()
        assert isinstance(output, list)
        assert len(output) > 0
        assert isinstance(output[0], str)


class TestGetMacAddressesData:
    def test_get_mac_addresses_data_output(self):
        output = get_mac_addresses_data()
        assert isinstance(output, list)
        assert len(output) > 0

        mac_address_data = output[0]
        assert isinstance(mac_address_data, dict)
        assert "ifname" in mac_address_data
        assert "address" in mac_address_data

        mac_address = mac_address_data["address"]
        assert re.fullmatch(MAC_PATTERN, mac_address) is not None


class TestGetInterfaceData:
    def test_get_interface_data_output(self):
        ifaces_data = list_net_interfaces()
        iface = ifaces_data[0]
        output = get_interface_data(iface)
        assert output is not None
        assert isinstance(output, dict)
        assert "ifname" in output
        assert "address" in output


class TestGetMacAddress:
    def test_get_mac_address_output(self):
        ifaces_data = list_net_interfaces()
        iface = ifaces_data[0]
        output = get_mac_address(iface)
        assert output is not None
        assert isinstance(output, str)
        assert len(output) == 17
        assert re.fullmatch(MAC_PATTERN, output) is not None
