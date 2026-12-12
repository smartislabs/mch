# Assignment: MAC Address Changer

Write a program that allows to change MAC Address of the selected network interface.

## Implementation idea

Almost all popular Linux distributions support `iproute2`. The iproute2 contains the
module called `ip-link`. With the help of `ip-link` the MAC change done as follows:

```shell
# disable selected network interface
ip link set dev <net_iface_name> down
# change mac address on the selected network interface
ip link set dev <net_iface_name> address new_mac_address
# enable selected network interface
ip link set dev <net_iface_name> up
```

The Python `subprocess` module allows to spawn new processes, connect to their
input, output, and error pipes, and obtain their return codes.

Python's `subprocess` also allows to run shell commands and manage external processes.

With the help of `subprocess` we can run `ip link` commands inside our Python program
and implement the MAC address changer.
