import subprocess

import pytest

from mch.main import (
    MacAddressError,
    MissingDependencyError,
    NetworkInterfaceError,
    change_mac,
    get_mac_address,
)
from tests.conf import vni_in_test

pytestmark = pytest.mark.vni

valid_mac = "22:22:22:22:22:22"

invalid_mac_addresses = [
    "00:11:22",
    "00-11-22-33-44-55",
    "001122334455",
    "invalid_value"
]

@pytest.fixture
def vni():
    vni_name = vni_in_test["ifname"]
    vni_mac = vni_in_test["address"]

    yield vni_in_test

    # Teardown
    change_mac(iface=vni_name, new_mac=vni_mac)


class TestChangeMac:
    def test_change_to_valid_mac_address(self, vni):
        iface_name = vni.get("ifname")
        new_mac_address = valid_mac
        initial_mac_address = get_mac_address(iface=iface_name)
        assert vni.get("address") == initial_mac_address

        change_mac(iface=iface_name, new_mac=new_mac_address)

        updated_mac = get_mac_address(iface=iface_name)
        assert updated_mac == new_mac_address

    def test_changing_to_the_same_mac_is_allowed(self, vni):
        iface_name = vni.get("ifname")
        initial_mac_address = get_mac_address(iface=iface_name)
        assert vni.get("address") == initial_mac_address

        change_mac(iface=iface_name, new_mac=initial_mac_address)

        updated_mac = get_mac_address(iface=iface_name)
        assert updated_mac == initial_mac_address

    @pytest.mark.parametrize("invalid_mac", invalid_mac_addresses)
    def test_change_to_invalid_mac_address(self, vni, invalid_mac):
        iface_name = vni.get("ifname")
        initial_mac_address = get_mac_address(iface=iface_name)
        assert vni.get("address") == initial_mac_address

        with pytest.raises(MacAddressError):
            change_mac(iface=iface_name, new_mac=invalid_mac)

    def test_change_mac_on_non_existing_iface(self):
        fake_iface_name = "eth999"
        new_mac_address = valid_mac

        with pytest.raises(NetworkInterfaceError):
            change_mac(iface=fake_iface_name, new_mac=new_mac_address)

    def test_change_mac_when_dependency_is_missing(self, vni, monkeypatch):
        iface_name = vni.get("ifname")
        new_mac_address = valid_mac
        initial_mac_address = get_mac_address(iface=iface_name)
        assert vni.get("address") == initial_mac_address

        def missing_iproute2_dependency(*args, **kwargs): # noqa
            raise FileNotFoundError(2, "No such file of directory", "ip")

        with monkeypatch.context() as mp:
            mp.setattr(subprocess, "run", missing_iproute2_dependency)

            with pytest.raises(MissingDependencyError):
                change_mac(iface=iface_name, new_mac=new_mac_address)
