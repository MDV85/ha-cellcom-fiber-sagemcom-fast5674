<p align="center">
  <img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/logo.png" width="120" alt="Sagemcom F@st 5674 logo">
</p>

<h1 align="center">Sagemcom F@st 5674</h1>

<p align="center">
  <b>Home Assistant integration for the fiber router</b><br>
  <b>Интеграция Home Assistant для оптического роутера</b>
</p>

<p align="center">
  <a href="https://hacs.xyz/"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom"></a>
  <a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/releases"><img src="https://img.shields.io/github/v/release/MDV85/ha-cellcom-fiber-sagemcom-fast5674" alt="Release"></a>
  <img src="https://img.shields.io/github/license/MDV85/ha-cellcom-fiber-sagemcom-fast5674" alt="License">
</p>

<p align="center">
  Optics, internet, Wi-Fi, speed test and reboot, locally and without the cloud.<br>
  Оптика, интернет, Wi-Fi, замер скорости и перезагрузка, локально и без облака.
</p>

<p align="center">
  <a href="#en"><img src="https://img.shields.io/badge/README-English-7b2cbf?style=for-the-badge" alt="README English"></a>
  &nbsp;
  <a href="#ru"><img src="https://img.shields.io/badge/README-%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-e01b24?style=for-the-badge" alt="README Русский"></a>
</p>

---

<a id="en"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/heading-en.png" height="45" alt="English"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-features.png" height="42" alt="Features"></h3>

- **Optics:** RX / TX power, signal quality, module health.
- **Internet:** status, public IP, traffic, current speed.
- **Router:** uptime, CPU, memory, LAN ports, bridge mode.
- **Clients:** total, wired, main and guest Wi-Fi.
- **Switches:** main and guest Wi-Fi, 2.4 and 5 GHz.
- **Speed test** by the router: ping, download, upload.
- **Reboot** button and a **ping** action.
- **Local only**, no cloud.
- **Setup** in English, Hebrew and Russian.

<div align="center">
<table><tr><td align="center">
<b>Providers</b><br>
Any provider: the integration talks only to the router.<br>
Tested on <b>Cellcom</b> (Israel).<br>
Works for you elsewhere? Tell us in <a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues">Issues</a>.
</td></tr></table>
</div>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-entities.png" height="42" alt="Entities"></h3>

| Name | Entity | Info |
|---|---|---|
| Optical Link | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Fiber signal present |
| Optical Link Status | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL`, … |
| Optical Module RX Power | `sensor.cellcom_sagemcom_fast5674_optical_rx_power` | dBm |
| Optical Module TX Power | `sensor.cellcom_sagemcom_fast5674_optical_tx_power` | dBm |
| Optical Signal Quality | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Excellent … Critical |
| Optical Module Temperature | `sensor.cellcom_sagemcom_fast5674_optical_temperature` | °C |
| Optical Module Voltage * | `sensor.cellcom_sagemcom_fast5674_optical_voltage` | V |
| Optical Module Bias Current * | `sensor.cellcom_sagemcom_fast5674_optical_bias_current` | Laser current, mA |
| Optical Module Vendor * | `sensor.cellcom_sagemcom_fast5674_optical_vendor` | Module maker |
| Optical Link Last Change | `sensor.cellcom_sagemcom_fast5674_optical_last_change` | Since last change |
| Internet Status | `binary_sensor.cellcom_sagemcom_fast5674_internet` | Internet from provider |
| WAN Status | `sensor.cellcom_sagemcom_fast5674_wan_status` | `Up` / `Down` |
| Public IPv4 Address | `sensor.cellcom_sagemcom_fast5674_public_ip` | External IP |
| Connection Type * | `sensor.cellcom_sagemcom_fast5674_connection_type` | `PPPoE`, … |
| LAN IPv4 Address * | `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | Router LAN IP |
| IPv4 Online Duration | `sensor.cellcom_sagemcom_fast5674_online_duration` | Time online |
| Uptime | `sensor.cellcom_sagemcom_fast5674_router_uptime` | Since boot |
| CPU Load | `sensor.cellcom_sagemcom_fast5674_cpu_load` | % |
| Memory Usage | `sensor.cellcom_sagemcom_fast5674_memory_usage` | % |
| NAT Entries Used | `sensor.cellcom_sagemcom_fast5674_nat_connections` | Diagnostics |
| IPv4 Status | `sensor.cellcom_sagemcom_fast5674_ipv4_status` | Diagnostics |
| Telephone Line | `sensor.cellcom_sagemcom_fast5674_voice_line` | Phone port |
| WAN Received * | `sensor.cellcom_sagemcom_fast5674_wan_download` | Total, GB |
| WAN Transmitted * | `sensor.cellcom_sagemcom_fast5674_wan_upload` | Total, GB |
| WAN Download Rate * | `sensor.cellcom_sagemcom_fast5674_wan_download_rate` | Mbit/s |
| WAN Upload Rate * | `sensor.cellcom_sagemcom_fast5674_wan_upload_rate` | Mbit/s |
| Total Clients * | `sensor.cellcom_sagemcom_fast5674_connected_devices` | With `devices` list |
| Total Wired Clients * | `sensor.cellcom_sagemcom_fast5674_wired_clients` | Count |
| Total Main WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_main_wifi_clients` | Count |
| Total Guest WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_guest_wifi_clients` | Count |
| LAN1 Link … * | `binary_sensor.cellcom_sagemcom_fast5674_lan1_link` | Cable connected |
| LAN1 Speed … * | `sensor.cellcom_sagemcom_fast5674_lan1_speed` | Mbit/s |
| Bridge Mode * | `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Status only |
| Main WiFi 2.4 GHz | `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz` | On / Off |
| Main WiFi 5 GHz | `switch.cellcom_sagemcom_fast5674_wifi_5ghz` | On / Off |
| Guest WiFi 2.4 GHz | `switch.cellcom_sagemcom_fast5674_guest_2_4ghz` | On / Off |
| Guest WiFi 5 GHz | `switch.cellcom_sagemcom_fast5674_guest_5ghz` | On / Off |
| Speed Test | `button.cellcom_sagemcom_fast5674_speedtest` | Ping, down, up |
| Speed Test Download | `sensor.cellcom_sagemcom_fast5674_speedtest_download` | Mbit/s |
| Speed Test Upload | `sensor.cellcom_sagemcom_fast5674_speedtest_upload` | Mbit/s |
| Speed Test Ping | `sensor.cellcom_sagemcom_fast5674_speedtest_ping` | ms |
| Speed Test Last Run | `sensor.cellcom_sagemcom_fast5674_speedtest_last_run` | Time |
| Speed Test Status | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Idle / Running |
| Reboot | `button.cellcom_sagemcom_fast5674_reboot` | Restart router |
| LED Brightness * | `select.cellcom_sagemcom_fast5674_led_brightness` | Router lights |
| LED Dark Mode * | `switch.cellcom_sagemcom_fast5674_led_dark_mode` | Lights off |
| VPN WireGuard * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard` | VPN server |
| VPN IPsec * | `switch.cellcom_sagemcom_fast5674_vpn_ipsec` | VPN server |
| VPN Client * | `binary_sensor.cellcom_sagemcom_fast5674_vpn_client_connected` | Client connected |

<div align="center">
<table><tr><td align="center">
* Only if the router firmware provides it.<br>
Speed test: about 500 MB down, 100 MB up.
</td></tr></table>
</div>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-hacs.png" height="42" alt="Installation via HACS"></h3>

1. HACS → ⋮ → **Custom repositories**.
2. URL `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`
3. Type **Integration** → **Add**.
4. Find **Sagemcom F@st 5674** → **Download**.
5. Restart Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-setup.png" height="42" alt="Setup"></h3>

1. Settings → Devices & services → **Add integration**.
2. Choose **Sagemcom F@st 5674**.
3. Router address (Cellcom: `10.100.102.1`).
4. Username (Cellcom: `home`) and password.

<div align="center">
<table><tr><td align="center">
Polling intervals: integration options.<br>
New router password? HA will ask for it.
</td></tr></table>
</div>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-ping.png" height="42" alt="Ping action"></h3>

Pings any address from the router:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-remove.png" height="42" alt="Removal"></h3>

1. Devices & services → Sagemcom F@st 5674 → ⋮ → **Delete**.
2. HACS → Sagemcom F@st 5674 → ⋮ → **Remove**.
3. Restart Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-how.png" height="42" alt="How it works"></h3>

- Status is read without logging in.
- Actions log in, do one thing, log out.
- Wi-Fi names and passwords never change.
- No PPPoE login or serials in HA.
- No reset, firmware or firewall functions.
- Diagnostics download hides all secrets.
- Not affiliated with Cellcom or Sagemcom.


---

<a id="ru"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/heading-ru.png" height="45" alt="Русский · Russian"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-features.png" height="42" alt="Возможности"></h3>

- **Оптика:** мощность RX / TX, качество сигнала, модуль.
- **Интернет:** статус, внешний IP, трафик, скорость.
- **Роутер:** аптайм, CPU, память, порты LAN, мост.
- **Клиенты:** всего, проводные, основной и гостевой Wi-Fi.
- **Переключатели:** основной и гостевой Wi-Fi, 2.4 и 5 ГГц.
- **Замер скорости** роутером: пинг, загрузка, отдача.
- Кнопка **перезагрузки** и действие **ping**.
- **Только локально**, без облака.
- **Настройка** на английском, иврите и русском.

<div align="center">
<table><tr><td align="center">
<b>Провайдеры</b><br>
Любой провайдер: интеграция говорит только с роутером.<br>
Проверено на <b>Cellcom</b> (Израиль).<br>
Работает у другого провайдера? Напишите в <a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues">Issues</a>.
</td></tr></table>
</div>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-entities.png" height="42" alt="Объекты"></h3>

| Название | Объект | Что это |
|---|---|---|
| Optical Link | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Есть сигнал оптики |
| Optical Link Status | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL`, … |
| Optical Module RX Power | `sensor.cellcom_sagemcom_fast5674_optical_rx_power` | дБм |
| Optical Module TX Power | `sensor.cellcom_sagemcom_fast5674_optical_tx_power` | дБм |
| Optical Signal Quality | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Excellent … Critical |
| Optical Module Temperature | `sensor.cellcom_sagemcom_fast5674_optical_temperature` | °C |
| Optical Module Voltage * | `sensor.cellcom_sagemcom_fast5674_optical_voltage` | В |
| Optical Module Bias Current * | `sensor.cellcom_sagemcom_fast5674_optical_bias_current` | Ток лазера, мА |
| Optical Module Vendor * | `sensor.cellcom_sagemcom_fast5674_optical_vendor` | Производитель |
| Optical Link Last Change | `sensor.cellcom_sagemcom_fast5674_optical_last_change` | С последнего изменения |
| Internet Status | `binary_sensor.cellcom_sagemcom_fast5674_internet` | Интернет от провайдера |
| WAN Status | `sensor.cellcom_sagemcom_fast5674_wan_status` | `Up` / `Down` |
| Public IPv4 Address | `sensor.cellcom_sagemcom_fast5674_public_ip` | Внешний IP |
| Connection Type * | `sensor.cellcom_sagemcom_fast5674_connection_type` | `PPPoE`, … |
| LAN IPv4 Address * | `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | IP роутера в сети |
| IPv4 Online Duration | `sensor.cellcom_sagemcom_fast5674_online_duration` | Время в сети |
| Uptime | `sensor.cellcom_sagemcom_fast5674_router_uptime` | С включения |
| CPU Load | `sensor.cellcom_sagemcom_fast5674_cpu_load` | % |
| Memory Usage | `sensor.cellcom_sagemcom_fast5674_memory_usage` | % |
| NAT Entries Used | `sensor.cellcom_sagemcom_fast5674_nat_connections` | Диагностика |
| IPv4 Status | `sensor.cellcom_sagemcom_fast5674_ipv4_status` | Диагностика |
| Telephone Line | `sensor.cellcom_sagemcom_fast5674_voice_line` | Телефонный порт |
| WAN Received * | `sensor.cellcom_sagemcom_fast5674_wan_download` | Всего, ГБ |
| WAN Transmitted * | `sensor.cellcom_sagemcom_fast5674_wan_upload` | Всего, ГБ |
| WAN Download Rate * | `sensor.cellcom_sagemcom_fast5674_wan_download_rate` | Мбит/с |
| WAN Upload Rate * | `sensor.cellcom_sagemcom_fast5674_wan_upload_rate` | Мбит/с |
| Total Clients * | `sensor.cellcom_sagemcom_fast5674_connected_devices` | Со списком `devices` |
| Total Wired Clients * | `sensor.cellcom_sagemcom_fast5674_wired_clients` | Количество |
| Total Main WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_main_wifi_clients` | Количество |
| Total Guest WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_guest_wifi_clients` | Количество |
| LAN1 Link … * | `binary_sensor.cellcom_sagemcom_fast5674_lan1_link` | Кабель подключён |
| LAN1 Speed … * | `sensor.cellcom_sagemcom_fast5674_lan1_speed` | Мбит/с |
| Bridge Mode * | `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Только статус |
| Main WiFi 2.4 GHz | `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz` | Вкл / Выкл |
| Main WiFi 5 GHz | `switch.cellcom_sagemcom_fast5674_wifi_5ghz` | Вкл / Выкл |
| Guest WiFi 2.4 GHz | `switch.cellcom_sagemcom_fast5674_guest_2_4ghz` | Вкл / Выкл |
| Guest WiFi 5 GHz | `switch.cellcom_sagemcom_fast5674_guest_5ghz` | Вкл / Выкл |
| Speed Test | `button.cellcom_sagemcom_fast5674_speedtest` | Пинг, загрузка, отдача |
| Speed Test Download | `sensor.cellcom_sagemcom_fast5674_speedtest_download` | Мбит/с |
| Speed Test Upload | `sensor.cellcom_sagemcom_fast5674_speedtest_upload` | Мбит/с |
| Speed Test Ping | `sensor.cellcom_sagemcom_fast5674_speedtest_ping` | мс |
| Speed Test Last Run | `sensor.cellcom_sagemcom_fast5674_speedtest_last_run` | Время |
| Speed Test Status | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Idle / Running |
| Reboot | `button.cellcom_sagemcom_fast5674_reboot` | Перезагрузка |
| LED Brightness * | `select.cellcom_sagemcom_fast5674_led_brightness` | Индикаторы |
| LED Dark Mode * | `switch.cellcom_sagemcom_fast5674_led_dark_mode` | Индикаторы выкл |
| VPN WireGuard * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard` | VPN-сервер |
| VPN IPsec * | `switch.cellcom_sagemcom_fast5674_vpn_ipsec` | VPN-сервер |
| VPN Client * | `binary_sensor.cellcom_sagemcom_fast5674_vpn_client_connected` | Клиент подключён |

<div align="center">
<table><tr><td align="center">
* Только если прошивка роутера это отдаёт.<br>
Замер скорости: ~500 МБ загрузки, 100 МБ отдачи.
</td></tr></table>
</div>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-hacs.png" height="42" alt="Установка через HACS"></h3>

1. HACS → ⋮ → **Пользовательские репозитории**.
2. URL `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`
3. Тип **Интеграция** → **Добавить**.
4. Найдите **Sagemcom F@st 5674** → **Скачать**.
5. Перезапустите Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-setup.png" height="42" alt="Настройка"></h3>

1. Настройки → Устройства и службы → **Добавить интеграцию**.
2. Выберите **Sagemcom F@st 5674**.
3. Адрес роутера (Cellcom: `10.100.102.1`).
4. Логин (Cellcom: `home`) и пароль.

<div align="center">
<table><tr><td align="center">
Интервалы опроса: настройки интеграции.<br>
Сменили пароль роутера? HA сам спросит новый.
</td></tr></table>
</div>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-ping.png" height="42" alt="Действие Ping"></h3>

Пингует любой адрес с роутера:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-remove.png" height="42" alt="Удаление"></h3>

1. Устройства и службы → Sagemcom F@st 5674 → ⋮ → **Удалить**.
2. HACS → Sagemcom F@st 5674 → ⋮ → **Удалить**.
3. Перезапустите Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-how.png" height="42" alt="Как это работает"></h3>

- Статус читается без входа в роутер.
- Действия: вход, одно действие, выход.
- Имена и пароли Wi-Fi не меняются.
- Логин PPPoE и серийники в HA не попадают.
- Нет сброса, прошивки и файрвола.
- В диагностике все секреты скрыты.
- Не связано с Cellcom или Sagemcom.

---

## License · Лицензия

[MIT](LICENSE)
