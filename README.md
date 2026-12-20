<p align="center">
  <img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/logo.png" width="120" alt="Sagemcom F@st 5674 logo">
</p>

<h1 align="center">Sagemcom F@st 5674</h1>

<p align="center">
  <b>Home Assistant integration for the fiber router</b><br>
  <b>Интеграция Home Assistant для оптического роутера</b>
</p>

<p align="center">
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg" alt="Marketplace Custom"></a>
  <a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/releases"><img src="https://img.shields.io/github/v/release/MDV85/ha-cellcom-fiber-sagemcom-fast5674" alt="Release"></a>
  <img src="https://img.shields.io/github/license/MDV85/ha-cellcom-fiber-sagemcom-fast5674" alt="License">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/tagline.png" width="100%" alt="Optics, internet, Wi-Fi, speed test and reboot, locally and without the cloud.">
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
- **Presence:** a device tracker for every client of the router.
- **History:** internet outages and availability, optical signal trend (with a Repairs warning), speed test averages.
- **Automation:** scheduled speed test, internet watchdog, guest Wi-Fi on a timer, an event about a new device on the local network.
- **LAN port traffic:** totals and speed per port.
- **Local only**, no cloud.
- **Setup** in English and Russian.

<p align="center"><a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/box-en-providers.png" width="100%" alt="Providers"></a></p>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-entities.png" height="42" alt="Entities"></h3>

| Name | Entity | Info |
|---|---|---|
| Optical Link | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Fiber signal present |
| Optical Link Status | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL`, … |
| Optical Module RX Power | `sensor.cellcom_sagemcom_fast5674_optical_rx_power` | dBm |
| Optical Module TX Power | `sensor.cellcom_sagemcom_fast5674_optical_tx_power` | dBm |
| Optical Signal Quality | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Отличный … Критический |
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
| Speed Test Status | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Ожидание / Идёт: пинг, загрузка, отдача |
| Reboot | `button.cellcom_sagemcom_fast5674_reboot` | Restart router |
| LED Brightness * | `select.cellcom_sagemcom_fast5674_led_brightness` | Router lights |
| LED Dark Mode * | `switch.cellcom_sagemcom_fast5674_led_dark_mode` | Lights off |
| VPN WireGuard * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard` | VPN server |
| VPN IPsec * | `switch.cellcom_sagemcom_fast5674_vpn_ipsec` | VPN server |
| VPN Client * | `binary_sensor.cellcom_sagemcom_fast5674_vpn_client_connected` | Client connected |
| Device trackers | `device_tracker.<client name>` | Presence of every client, under the device Network clients |
| Last Internet Outage | `sensor.cellcom_sagemcom_fast5674_last_outage` | Minutes, with `history` |
| Internet Outages (24 h) | `sensor.cellcom_sagemcom_fast5674_outages_24h` | Count |
| Internet Availability (30 d) | `sensor.cellcom_sagemcom_fast5674_internet_availability_30d` | % |
| Optical Signal Change (24 h) | `sensor.cellcom_sagemcom_fast5674_optical_rx_change_24h` | dB, after 12 h of data |
| Speed Test Download (7 d average) | `sensor.cellcom_sagemcom_fast5674_speedtest_download_avg_7d` | Mbit/s |
| Speed Test Upload (7 d average) | `sensor.cellcom_sagemcom_fast5674_speedtest_upload_avg_7d` | Mbit/s |
| New Device | `event.cellcom_sagemcom_fast5674_new_device` | Fires for a client never seen before |
| Uptime (days) | `sensor.cellcom_sagemcom_fast5674_router_uptime_text` | as text: 4 d 5 h |
| IPv4 Online Duration (days) | `sensor.cellcom_sagemcom_fast5674_online_duration_text` | as text |
| Optical Link Last Change (days) | `sensor.cellcom_sagemcom_fast5674_optical_last_change_text` | as text |
| LAN1 Traffic To Device * | `sensor.cellcom_sagemcom_fast5674_lan1_received` | Total, GB (also LAN2–5) |
| LAN1 Traffic From Device * | `sensor.cellcom_sagemcom_fast5674_lan1_sent` | Total, GB |
| LAN1 Speed To / From Device * | `sensor.cellcom_sagemcom_fast5674_lan1_received_rate` / `_lan1_sent_rate` | Mbit/s, average per poll |

<p align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/box-en-note.png" width="100%" alt="\* Only if the router firmware provides it."></p>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-hacs.png" height="42" alt="Installation via Marketplace"></h3>

1. Marketplace → ⋮ → **Custom repositories**.
2. URL `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`
3. Type **Integration** → **Add**.
4. Find **Sagemcom F@st 5674** → **Download**.
5. Restart Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-setup.png" height="42" alt="Setup"></h3>

1. Settings → Devices & services → **Add integration**.
2. Choose **Sagemcom F@st 5674**.
3. Router address and username: see the sticker on the router.
4. Your router password.

<p align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/box-en-setup.png" width="100%" alt="Setup notes"></p>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-ping.png" height="42" alt="Ping action"></h3>

Pings any address from the router:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

#### Device trackers

Every client the router sees gets a `device_tracker`, all of them grouped under one device, **Network clients**. A client is **home** while the router lists it and goes **not home** only after two polls in a row without it, so a short gap does not flip it. Clients are polled with the login poll (Settings → Polling → *Clients, ports and traffic*, 5 minutes by default; lower it for faster presence).

#### Automation settings

Settings → **Automation** (both off by default):

- **Scheduled speed test:** every N hours. Each test downloads about 500 MB. Skipped while the internet is down.
- **Internet watchdog:** if there is no internet for N minutes while the optical link is up, the router restarts itself and a notification appears. At most once in 6 hours.

- **Language of names:** "System language" (default) shows entity names in the Home Assistant language, "English" keeps the original English names. Only names change; entity IDs never do.

#### Guest Wi-Fi on a timer

Turns the guest network on and off again by itself (survives a Home Assistant restart):

```yaml
action: cellcom_sagemcom_fast5674.guest_wifi_timer
data:
  band: both   # "2.4", "5" or both
  minutes: 120
```

#### New device event

`event.cellcom_sagemcom_fast5674_new_device` fires once for a client the router has not seen before (name, connection, and IP / MAC unless hidden in Settings → Privacy). Devices present at the first start count as known.

#### Router hiccups

If one poll fails, the sensors keep their last values and become *unavailable* only after 3 failed polls in a row. While the values are old, they have the attribute `data_stale_since`.

#### Speed test notes

A failed direction keeps its last good value; the sensor then has `last_test_ok: false`. The Cellcom test server refuses about two uploads in three at random, so the upload test is tried up to 4 times (Settings → Speed test → *Upload test attempts*); you can also set your own download / upload test addresses there (the upload server must accept HTTP PUT); empty means the router's server. Each failed try adds about 10 s. The 7-day averages use the saved history.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-remove.png" height="42" alt="Removal"></h3>

1. Devices & services → Sagemcom F@st 5674 → ⋮ → **Delete**.
2. Marketplace → Sagemcom F@st 5674 → ⋮ → **Remove**.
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
- **Присутствие:** трекер для каждого клиента роутера.
- **История:** простои и доступность интернета, тренд оптического сигнала (с предупреждением в «Ремонтах»), средние скорости теста.
- **Автоматика:** тест скорости по расписанию, сторож интернета, гостевой Wi-Fi на время, событие о новом устройстве в локальной сети.
- **Трафик LAN-портов:** итоги и скорость по каждому порту.
- **Только локально**, без облака.
- **Настройка** на английском и русском.

<p align="center"><a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/box-ru-providers.png" width="100%" alt="Providers"></a></p>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-entities.png" height="42" alt="Объекты"></h3>

| Название | Объект | Что это |
|---|---|---|
| Оптическая линия | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Есть сигнал оптики |
| Состояние оптической линии | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL`, … |
| Мощность приёма оптики (RX) | `sensor.cellcom_sagemcom_fast5674_optical_rx_power` | дБм |
| Мощность передачи оптики (TX) | `sensor.cellcom_sagemcom_fast5674_optical_tx_power` | дБм |
| Качество оптического сигнала | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Отличный … Критический |
| Температура оптического модуля | `sensor.cellcom_sagemcom_fast5674_optical_temperature` | °C |
| Напряжение оптического модуля * | `sensor.cellcom_sagemcom_fast5674_optical_voltage` | В |
| Ток смещения оптического модуля * | `sensor.cellcom_sagemcom_fast5674_optical_bias_current` | Ток лазера, мА |
| Производитель оптического модуля * | `sensor.cellcom_sagemcom_fast5674_optical_vendor` | Производитель |
| Последнее изменение оптической линии | `sensor.cellcom_sagemcom_fast5674_optical_last_change` | С последнего изменения |
| Интернет | `binary_sensor.cellcom_sagemcom_fast5674_internet` | Интернет от провайдера |
| Состояние WAN | `sensor.cellcom_sagemcom_fast5674_wan_status` | `Up` / `Down` |
| Внешний IP-адрес | `sensor.cellcom_sagemcom_fast5674_public_ip` | Внешний IP |
| Тип подключения * | `sensor.cellcom_sagemcom_fast5674_connection_type` | `PPPoE`, … |
| LAN IPv4-адрес * | `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | IP роутера в сети |
| Время онлайн (IPv4) | `sensor.cellcom_sagemcom_fast5674_online_duration` | Время в сети |
| Время работы роутера | `sensor.cellcom_sagemcom_fast5674_router_uptime` | С включения |
| Загрузка процессора | `sensor.cellcom_sagemcom_fast5674_cpu_load` | % |
| Использование памяти | `sensor.cellcom_sagemcom_fast5674_memory_usage` | % |
| Соединения NAT | `sensor.cellcom_sagemcom_fast5674_nat_connections` | Диагностика |
| Состояние IPv4 | `sensor.cellcom_sagemcom_fast5674_ipv4_status` | Диагностика |
| Телефонная линия | `sensor.cellcom_sagemcom_fast5674_voice_line` | Телефонный порт |
| WAN получено * | `sensor.cellcom_sagemcom_fast5674_wan_download` | Всего, ГБ |
| WAN передано * | `sensor.cellcom_sagemcom_fast5674_wan_upload` | Всего, ГБ |
| WAN скорость загрузки * | `sensor.cellcom_sagemcom_fast5674_wan_download_rate` | Мбит/с |
| WAN скорость отдачи * | `sensor.cellcom_sagemcom_fast5674_wan_upload_rate` | Мбит/с |
| Всего клиентов * | `sensor.cellcom_sagemcom_fast5674_connected_devices` | Со списком `devices` |
| Клиентов по кабелю * | `sensor.cellcom_sagemcom_fast5674_wired_clients` | Количество |
| Клиентов основного Wi-Fi * | `sensor.cellcom_sagemcom_fast5674_main_wifi_clients` | Количество |
| Клиентов гостевого Wi-Fi * | `sensor.cellcom_sagemcom_fast5674_guest_wifi_clients` | Количество |
| LAN1 связь … * | `binary_sensor.cellcom_sagemcom_fast5674_lan1_link` | Кабель подключён |
| LAN1 скорость связи … * | `sensor.cellcom_sagemcom_fast5674_lan1_speed` | Мбит/с |
| Режим моста * | `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Только статус |
| Основной Wi-Fi 2.4 ГГц | `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz` | Вкл / Выкл |
| Основной Wi-Fi 5 ГГц | `switch.cellcom_sagemcom_fast5674_wifi_5ghz` | Вкл / Выкл |
| Гостевой Wi-Fi 2.4 ГГц | `switch.cellcom_sagemcom_fast5674_guest_2_4ghz` | Вкл / Выкл |
| Гостевой Wi-Fi 5 ГГц | `switch.cellcom_sagemcom_fast5674_guest_5ghz` | Вкл / Выкл |
| Запустить тест скорости | `button.cellcom_sagemcom_fast5674_speedtest` | Пинг, загрузка, отдача |
| Тест скорости: загрузка | `sensor.cellcom_sagemcom_fast5674_speedtest_download` | Мбит/с |
| Тест скорости: отдача | `sensor.cellcom_sagemcom_fast5674_speedtest_upload` | Мбит/с |
| Тест скорости: пинг | `sensor.cellcom_sagemcom_fast5674_speedtest_ping` | мс |
| Тест скорости: последний запуск | `sensor.cellcom_sagemcom_fast5674_speedtest_last_run` | Время |
| Тест скорости: состояние | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Ожидание / Идёт: пинг, загрузка, отдача |
| Перезагрузка | `button.cellcom_sagemcom_fast5674_reboot` | Перезагрузка |
| Яркость индикаторов * | `select.cellcom_sagemcom_fast5674_led_brightness` | Индикаторы |
| Ночной режим индикаторов * | `switch.cellcom_sagemcom_fast5674_led_dark_mode` | Индикаторы выкл |
| VPN WireGuard * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard` | VPN-сервер |
| VPN IPsec * | `switch.cellcom_sagemcom_fast5674_vpn_ipsec` | VPN-сервер |
| VPN-клиент * | `binary_sensor.cellcom_sagemcom_fast5674_vpn_client_connected` | Клиент подключён |
| Device trackers | `device_tracker.<client name>` | Присутствие каждого клиента, в устройстве «Клиенты сети» |
| Последний простой интернета | `sensor.cellcom_sagemcom_fast5674_last_outage` | Минуты, в атрибутах `history` |
| Простоев интернета за 24 ч. | `sensor.cellcom_sagemcom_fast5674_outages_24h` | Количество |
| Доступность интернета за 30 д. | `sensor.cellcom_sagemcom_fast5674_internet_availability_30d` | % |
| Изменение оптического сигнала за 24 ч. | `sensor.cellcom_sagemcom_fast5674_optical_rx_change_24h` | дБ, после 12 ч. данных |
| Скорость загрузки, среднее за 7 д. | `sensor.cellcom_sagemcom_fast5674_speedtest_download_avg_7d` | Мбит/с |
| Скорость отдачи, среднее за 7 д. | `sensor.cellcom_sagemcom_fast5674_speedtest_upload_avg_7d` | Мбит/с |
| Новое устройство | `event.cellcom_sagemcom_fast5674_new_device` | Срабатывает на ранее не виденного клиента |
| Время работы роутера (в днях) | `sensor.cellcom_sagemcom_fast5674_router_uptime_text` | текстом: 4 д. 5 ч. |
| Время онлайн (IPv4) (в днях) | `sensor.cellcom_sagemcom_fast5674_online_duration_text` | текстом |
| Последнее изменение оптической линии (в днях) | `sensor.cellcom_sagemcom_fast5674_optical_last_change_text` | текстом |
| Время работы роутера (в днях) | `sensor.cellcom_sagemcom_fast5674_router_uptime_text` | as text: 4 d 5 h |
| Время онлайн (IPv4) (в днях) | `sensor.cellcom_sagemcom_fast5674_online_duration_text` | as text |
| Последнее изменение оптической линии (в днях) | `sensor.cellcom_sagemcom_fast5674_optical_last_change_text` | as text |
| LAN1 трафик к устройству * | `sensor.cellcom_sagemcom_fast5674_lan1_received` | Всего, ГБ (также LAN2–5) |
| LAN1 трафик от устройства * | `sensor.cellcom_sagemcom_fast5674_lan1_sent` | Всего, ГБ |
| LAN1 Speed To / From Device * | `sensor.cellcom_sagemcom_fast5674_lan1_received_rate` / `_lan1_sent_rate` | Мбит/с, среднее за опрос |

<p align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/box-ru-note.png" width="100%" alt="\* Только если прошивка роутера это отдаёт."></p>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-hacs.png" height="42" alt="Установка через Marketplace"></h3>

1. Marketplace → ⋮ → **Пользовательские репозитории**.
2. URL `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`
3. Тип **Интеграция** → **Добавить**.
4. Найдите **Sagemcom F@st 5674** → **Скачать**.
5. Перезапустите Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-setup.png" height="42" alt="Настройка"></h3>

1. Настройки → Устройства и службы → **Добавить интеграцию**.
2. Выберите **Sagemcom F@st 5674**.
3. Адрес и логин роутера: смотрите наклейку на роутере.
4. Ваш пароль от роутера.

<p align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/box-ru-setup.png" width="100%" alt="Setup notes"></p>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-ping.png" height="42" alt="Действие Ping"></h3>

Пингует любой адрес с роутера:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

#### Трекеры устройств

Каждый клиент, которого видит роутер, получает `device_tracker`, все они собраны в одном устройстве **Клиенты сети**. Клиент **дома**, пока роутер его показывает, и становится **не дома** только после двух опросов подряд без него, так что короткий провал не переключает состояние. Клиенты читаются опросом с входом (Настройки → Опрос → *Клиенты, порты и трафик*, по умолчанию 5 минут; чем меньше, тем быстрее реакция).

#### Настройки автоматики

Настройки → **Автоматика** (по умолчанию всё выключено):

- **Тест скорости по расписанию:** раз в N ч. Каждый тест загружает около 500 МБ. Пока интернета нет, тест пропускается.
- **Сторож интернета:** если интернета нет дольше N мин., а оптика в порядке, роутер перезагружается сам и появляется уведомление. Не чаще раза в 6 ч.

- **Язык названий:** «Как в системе» (по умолчанию) показывает названия сущностей на языке Home Assistant, «English» оставляет исходные английские. Меняются только названия, ID сущностей не меняются.

#### Гостевой Wi-Fi на время

Включает гостевую сеть и сама выключает её (переживает перезапуск Home Assistant):

```yaml
action: cellcom_sagemcom_fast5674.guest_wifi_timer
data:
  band: both   # "2.4", "5" или both
  minutes: 120
```

#### Событие нового устройства

`event.cellcom_sagemcom_fast5674_new_device` срабатывает один раз для клиента, которого роутер раньше не видел (имя, подключение, а также IP и MAC, если не скрыты в Настройки → Приватность). Устройства, которые есть при первом запуске, считаются известными.

#### Сбои роутера

Если один опрос не удался, сенсоры сохраняют последние значения и становятся «недоступными» только после 3 неудачных опросов подряд. Пока значения старые, у них есть атрибут `data_stale_since`.

#### Про тест скорости

Если одно из направлений не удалось, остаётся его последнее удачное значение, а у сенсора атрибут `last_test_ok: false`. Тестовый сервер Cellcom случайно отказывает примерно в двух тестах отдачи из трёх, поэтому тест пробуется до 4 раз (Настройки → Тест скорости → *Попыток теста отдачи*); там же можно задать свои адреса тестов скачивания и отдачи (сервер отдачи должен принимать HTTP PUT); пусто = сервер роутера. Каждая неудачная попытка добавляет около 10 с. Средние за 7 д. считаются по сохранённой истории.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-remove.png" height="42" alt="Удаление"></h3>

1. Устройства и службы → Sagemcom F@st 5674 → ⋮ → **Удалить**.
2. Marketplace → Sagemcom F@st 5674 → ⋮ → **Удалить**.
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
