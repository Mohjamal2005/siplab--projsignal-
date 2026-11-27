# Component inventory

| Component | Software | Version | Address / role |
|---|---|---|---|
| Host laptop | Windows 10 22H2 (build 19045), Intel Core i5-8265U, about 4 GB RAM | | 192.168.178.187; hosts the VM, the desktop client and Wireshark |
| Hypervisor | Oracle VirtualBox | 7.2.22 | VM network bridged to the Wi-Fi adapter |
| PBX server (VM) | Ubuntu Server | 26.04.1 LTS | 192.168.178.188; 30 GB disk ,2 CPUs |
| PBX | Asterisk (PJSIP) | 22.5.2 | UDP 5060 |
| Capture (VM) | TShark | 4.6.4 | |
| Capture and analysis (host) | Wireshark | 4.6.9 | |
| Desktop client | Linphone | 6.2.4 | account 1000 |
| Mobile client | Linphone | 6.2.4 | account 1001|
| Router | FRITZ!Box 7590 | | 192.168.178.0/24 |

## Components sharing a physical host
The VM, the desktop client and Wireshark run on the same laptop. Traffic between the desktop client and the PBX stays on the laptop's own network stack, so its timings do not reflect a real network. The phone connects over Wi-Fi.