# Sagemcom F@st 5674 (Cellcom Fiber)

Home Assistant integration for the **Sagemcom FAST5674** fiber router supplied by Cellcom (Israel).
It reads optical, WAN and router status, switches Wi-Fi networks, runs the router's built-in speed test and can reboot the router.
Everything works locally, without any cloud.

**Any provider:** the integration talks only to the router itself, so it works with any internet provider that supplies the Sagemcom FAST5674 with the same web interface. Tested on Cellcom. If your provider uses a different router address or username, just enter them during setup.

## Features

**Sensors** (read from public router pages, no login needed):

| Sensor | Example |
|---|---|
| Optical Link Status | `OPERATIONAL` |
| Optical Module RX Power / TX Power | `-22.22 dBm` / `3.54 dBm` |
| Optical Module Temperature | `36.9 °C` |
| WAN Status | `Up` |
| Public IPv4 Address | `203.0.113.10` |
| IPv4 Online Duration / Uptime | `1 d 2 h` |
| CPU Load / Memory Usage | `5 %` / `67 %` |
| NAT Entries Used, IPv4 Status, Telephone Line | diagnostic |

**Binary sensors:** Optical Link (fiber signal from the provider) and Internet Status (the router got internet from the provider).

**Switches** (admin login required): Main WiFi 2.4 GHz, Main WiFi 5 GHz, Guest WiFi 2.4 GHz, Guest WiFi 5 GHz.

**Buttons:** Reboot and Speed Test (ping, download and upload, measured by the router itself).

## Entities

| Entity | Description |
|---|---|
| `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Fiber signal is present |
| `binary_sensor.cellcom_sagemcom_fast5674_internet` | The router has internet from the provider |
| `sensor.cellcom_sagemcom_fast5674_optical_status` | Optical link status (`OPERATIONAL`, etc.) |
| `sensor.cellcom_sagemcom_fast5674_optical_rx_power` | Optical module RX power, dBm |
| `sensor.cellcom_sagemcom_fast5674_optical_tx_power` | Optical module TX power, dBm |
| `sensor.cellcom_sagemcom_fast5674_optical_temperature` | Optical module temperature, °C |
| `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Optical signal quality: Excellent (−8…−20 dBm), Good (−20…−24), Weak (−24…−27), Critical (below −27, above −8 or no signal) |
| `sensor.cellcom_sagemcom_fast5674_optical_voltage` | Optical module supply voltage, V * |
| `sensor.cellcom_sagemcom_fast5674_optical_bias_current` | Optical module laser bias current, mA * |
| `sensor.cellcom_sagemcom_fast5674_optical_vendor` | Optical module vendor * |
| `sensor.cellcom_sagemcom_fast5674_optical_last_change` | Time since the optical status last changed |
| `sensor.cellcom_sagemcom_fast5674_wan_status` | WAN status (`Up` / `Down`) |
| `sensor.cellcom_sagemcom_fast5674_public_ip` | Public IPv4 address |
| `sensor.cellcom_sagemcom_fast5674_ipv4_status` | IPv4 status |
| `sensor.cellcom_sagemcom_fast5674_connection_type` | WAN connection type (`PPPoE`, `Dynamic IP`, `Static IP`; attributes: VLAN, MTU). The PPPoE username and password are never read into Home Assistant |
| `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | Router LAN IPv4 address (attribute: subnet mask) |
| `sensor.cellcom_sagemcom_fast5674_online_duration` | IPv4 online duration |
| `sensor.cellcom_sagemcom_fast5674_router_uptime` | Router uptime |
| `sensor.cellcom_sagemcom_fast5674_cpu_load` | CPU load, % |
| `sensor.cellcom_sagemcom_fast5674_memory_usage` | Memory usage, % |
| `sensor.cellcom_sagemcom_fast5674_nat_connections` | NAT entries in use |
| `sensor.cellcom_sagemcom_fast5674_voice_line` | Telephone line status (disabled by default) |
| `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz` | Main WiFi 2.4 GHz |
| `switch.cellcom_sagemcom_fast5674_wifi_5ghz` | Main WiFi 5 GHz |
| `switch.cellcom_sagemcom_fast5674_guest_2_4ghz` | Guest WiFi 2.4 GHz |
| `switch.cellcom_sagemcom_fast5674_guest_5ghz` | Guest WiFi 5 GHz |
| `button.cellcom_sagemcom_fast5674_reboot` | Reboot the router (internet is down for 2–3 minutes) |
| `button.cellcom_sagemcom_fast5674_speedtest` | Run the router's built-in tests: ping, download, upload |
| `sensor.cellcom_sagemcom_fast5674_speedtest_download` | Speed test download, Mbit/s |
| `sensor.cellcom_sagemcom_fast5674_speedtest_upload` | Speed test upload, Mbit/s (`unknown` if the router returned an invalid result) |
| `sensor.cellcom_sagemcom_fast5674_speedtest_ping` | Ping from the router to 8.8.8.8 over WAN, ms (attributes: min, max, packet loss %) |
| `sensor.cellcom_sagemcom_fast5674_speedtest_last_run` | Time of the last speed test |
| `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Speed test status: Idle / Running: Ping / Running: Download / Running: Upload |
| `sensor.cellcom_sagemcom_fast5674_wired_clients` / `…_main_wifi_clients` / `…_guest_wifi_clients` | Clients by connection: wired, main Wi-Fi, guest Wi-Fi |
| `sensor.cellcom_sagemcom_fast5674_connected_devices` | Total clients: devices connected to the router (attributes: wired / wireless count and a `devices` list with name, IP, MAC, connection, port) |
| `sensor.cellcom_sagemcom_fast5674_wan_download` / `…_wan_upload` | WAN received / transmitted total, GB * |
| `sensor.cellcom_sagemcom_fast5674_wan_download_rate` / `…_wan_upload_rate` | Current WAN throughput, Mbit/s (average since the previous poll) * |
| `binary_sensor.cellcom_sagemcom_fast5674_lan1_link` (one per port) | A cable is plugged into the LAN port and the link is up * |
| `sensor.cellcom_sagemcom_fast5674_lan1_speed` (one per port) | LAN port link speed, Mbit/s (0 when nothing is plugged in) * |
| `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Bridge mode, status only * |
| `select.cellcom_sagemcom_fast5674_led_brightness` | LED brightness * |
| `switch.cellcom_sagemcom_fast5674_led_dark_mode` | LED dark mode * |
| `switch.cellcom_sagemcom_fast5674_vpn_wireguard` | WireGuard VPN server * |
| `switch.cellcom_sagemcom_fast5674_vpn_ipsec` | IPsec VPN server * |
| `binary_sensor.cellcom_sagemcom_fast5674_vpn_client_connected` | A WireGuard client is connected * |

\* Created only if the router firmware exposes this data. If the provider has disabled it, the entity is simply not created.

**Speed test** downloads about 500 MB and uploads 100 MB per run. Do not schedule it more often than you need.
The router runs only one VPN type at a time: turning WireGuard on turns IPsec off, and vice versa.
Bridge mode is intentionally status only: once enabled, the router is no longer reachable from Home Assistant.

**Polling.** Status is read every 30 seconds without logging in. Connected devices, LAN ports, LED, VPN and traffic need a login, so they are read less often: every 5 minutes by default (configurable in the integration options, 60–3600 seconds).

Wi-Fi switches have an `ssid` attribute with the current network name.

The integration icon is built in (`brand/` folder) and is shown in Home Assistant 2026.3 and newer.

## Password change

If the router password is changed, Home Assistant shows a **Sign in again** notification. Enter the new password there; nothing else needs to be reconfigured.

## Ping action

`cellcom_sagemcom_fast5674.ping` pings any host from the router over WAN and returns the result:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
# result: {host, average_ms, min_ms, max_ms, packet_loss_percent}
```

## Diagnostics

Settings → Devices & services → Sagemcom F@st 5674 → ⋮ → **Download diagnostics**. Passwords, serial numbers, IP and MAC addresses and network names are removed from the file.

## Languages

English, Hebrew and Russian setup screens. Entity names and states are in English, the same as in the router's web interface.

## Installation via HACS

1. HACS → ⋮ → **Custom repositories**.
2. Repository: `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`, type: **Integration** → **Add**.
3. Find **Sagemcom F@st 5674** → **Download**.
4. Restart Home Assistant.
5. Settings → Devices & services → **+ Add integration** → **Sagemcom F@st 5674**.
6. Enter the router address (usually `10.100.102.1`), username (usually `home`) and admin password.

Polling intervals can be changed in the integration options.

## Removal

1. Settings → Devices & services → Sagemcom F@st 5674 → ⋮ → **Delete**.
2. HACS → Sagemcom F@st 5674 → ⋮ → **Remove**.
3. Restart Home Assistant.

The integration does not add anything to `configuration.yaml`.

## How it works

- Status is read from the router's public pages `/api/v1/open` and `/api/v1/ui/SimpleDeviceInfo` (the same data the router's login page shows).
- For Wi-Fi, LED, VPN, reboot and speed test the integration logs in the same way as the router's web interface (SHA-512), performs one action and logs out right away. Wi-Fi names and passwords are never changed.
- No dangerous functions are included, and none will be: factory reset, firmware upgrade, backup / restore, firewall, port forwarding, GPON settings.

> Use at your own risk. This integration is not affiliated with Cellcom or Sagemcom.
