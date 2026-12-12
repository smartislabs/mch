import argparse
import json
import re
import subprocess
import sys

MAC_PATTERN = re.compile(
    r"[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}",
    flags=re.IGNORECASE,
)


class MacChangerError(RuntimeError):
    """Base exception for MAC changer operations."""


class NetworkInterfaceError(MacChangerError):
    """Raised when a network interface operation fails"""


class NetworkPermissionError(NetworkInterfaceError):
    """Raised when there is not enough permissions to perform network operation"""


class MacAddressError(MacChangerError):
    """Raised when MAC address is invalid"""


class MissingDependencyError(MacChangerError):
    """Raised when a required external dependency is unavailable."""


def get_net_interfaces_data() -> list[dict]:
    try:
        cpo = subprocess.run(["ip", "-j", "link"], capture_output=True, text=True, check=True)
    except FileNotFoundError:
        raise MissingDependencyError("iproute2 is required but was not found") from None
    except subprocess.CalledProcessError as exc:
        raise NetworkInterfaceError(
            f"Failed to obtain interfaces data: \n{exc.stderr.strip()}"
        ) from None
    return json.loads(cpo.stdout)


def list_net_interfaces(include_altnames: bool = False) -> list[str]:
    ifaces_data = get_net_interfaces_data()
    ifaces = []
    for item in ifaces_data:
        iface = item.get("ifname")
        ifaces.append(iface)
        if include_altnames:
            altnames = item.get("altnames", [])
            ifaces.extend(altnames)
    return ifaces


def get_mac_addresses_data() -> list[dict]:
    mac_addresses_data = []
    ifaces_data = get_net_interfaces_data()
    for iface_data in ifaces_data:
        mac_address_data = {"ifname": iface_data["ifname"], "address": iface_data.get("address")}
        mac_addresses_data.append(mac_address_data)
    return mac_addresses_data


def get_interface_data(iface: str) -> dict:
    try:
        cpo = subprocess.run(
            ["ip", "-j", "link", "show", "dev", iface], capture_output=True, text=True, check=True
        )
    except FileNotFoundError:
        raise MissingDependencyError("iproute2 is required but was not found") from None
    except subprocess.CalledProcessError as exc:
        raise NetworkInterfaceError(
            f"Failed to obtain interface data: \n{exc.stderr.strip()}"
        ) from None
    return json.loads(cpo.stdout)[0]


def get_mac_address(iface: str) -> str | None:
    iface_data = get_interface_data(iface)
    return iface_data.get("address")


def change_mac(iface: str, new_mac: str) -> None:
    if not MAC_PATTERN.fullmatch(new_mac):
        raise MacAddressError(f"Invalid MAC address format: {new_mac}")

    try:
        subprocess.run(
            ["ip", "link", "set", "dev", iface, "down"], check=True, capture_output=True, text=True
        )
        subprocess.run(
            ["ip", "link", "set", "dev", iface, "address", new_mac],
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            ["ip", "link", "set", "dev", iface, "up"], check=True, capture_output=True, text=True
        )
    except FileNotFoundError:
        raise MissingDependencyError("iproute2 is required but was not found") from None
    except subprocess.CalledProcessError as exc:
        error_message = (exc.stderr or "").strip()
        if "operation not permitted" in error_message.lower():
            raise NetworkPermissionError(
                "Insufficient permissions to perform the operation"
            ) from None
        else:
            raise NetworkInterfaceError(
                f"Operation error. Failed to change MAC address of {iface} to {new_mac}: \n{exc}"
            ) from None


def app() -> None:
    if len(sys.argv) == 1:
        # list MAC addresses data
        try:
            system_mac_addresses = get_mac_addresses_data()
        except MissingDependencyError as exc:
            print(f"Error:\n    {exc}", file=sys.stderr)
            print("Try to install iproute2 and then try again\n", file=sys.stderr)
            exit(-1)
        except NetworkInterfaceError as exc:
            print(f"\nError:\n    {exc}\n", file=sys.stderr)
            exit(-2)

        print("\nSystem MAC Address Data:")
        for mac_data in system_mac_addresses:
            print(f"    {mac_data['ifname']}: {mac_data['address']}\n")
        exit(0)

    parser = argparse.ArgumentParser(
        prog="mch",
        description="mch is a simple and easy to use MAC address changer written in Python.",
        color=True,
    )

    parser.add_argument("iface", help="network interface name")
    parser.add_argument("-m", "--mac", help="new MAC address")
    args = parser.parse_args()

    iface_name = args.iface
    mac_address = args.mac

    try:
        current_mac = get_mac_address(iface_name)
    except MissingDependencyError as exc:
        print(f"\nError:\n    {exc}\n", file=sys.stderr)
        print("Try to install iproute2 and then try again\n", file=sys.stderr)
        exit(-1)
    except NetworkInterfaceError as exc:
        print(f"\nError:\n    {exc}\n", file=sys.stderr)
        exit(-2)

    # display selected interface data
    print("\nNetwork Interface:")
    print(f"    {iface_name}: {current_mac}\n")

    if mac_address:
        try:
            print(f"Changing the interface {iface_name} MAC address to {mac_address}")
            change_mac(iface=iface_name, new_mac=mac_address)
        except NetworkInterfaceError as exc:
            print(f"\nError:\n    {exc}\n", file=sys.stderr)
            exit(-2)
        except MacAddressError as exc:
            print(f"\nError:\n    {exc}\n")
            exit(-3)
        print(f"    {iface_name} MAC successfully changed to: {mac_address}\n")
