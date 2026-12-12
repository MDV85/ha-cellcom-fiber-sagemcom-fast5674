# Cellcom Fiber for Sagemcom FAST5674 для Home Assistant

Интеграция **Cellcom Fiber for Sagemcom FAST5674**: статус оптики, интернета, сам роутер и переключатели Wi-Fi.
Работает локально, без облака.

[English below](#english)

## Что умеет

**Сенсоры** (работают без входа в роутер):

| Сенсор | Пример |
|---|---|
| Оптика: статус | `OPERATIONAL` |
| Оптика: сигнал Rx / мощность Tx | `-22.22 dBm` / `3.54 dBm` |
| Оптика: температура модуля | `36.9 °C` |
| Статус WAN | `Up` |
| Публичный IP | `203.0.113.10` |
| Время в сети / аптайм роутера | `1 д 2 ч` |
| Загрузка CPU / память | `5 %` / `67 %` |
| Соединения NAT, статус IPv4, телефонная линия | диагностика |

**Бинарные сенсоры:** «Оптическая линия» (есть сигнал от Cellcom) и «Интернет» (роутер получил интернет от Cellcom).

**Переключатели** (нужен логин администратора): Wi-Fi 2.4 ГГц, Wi-Fi 5 ГГц, гостевой Wi-Fi 2.4 / 5 ГГц.

## Объекты

| Объект | Что показывает |
|---|---|
| `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Есть ли сигнал по оптике от Cellcom |
| `binary_sensor.cellcom_sagemcom_fast5674_internet` | Получил ли роутер интернет от Cellcom |
| `sensor.cellcom_sagemcom_fast5674_optical_status` | Статус оптики (`OPERATIONAL` и т. п.) |
| `sensor.cellcom_sagemcom_fast5674_optical_rx_power` | Сигнал оптики Rx, dBm |
| `sensor.cellcom_sagemcom_fast5674_optical_tx_power` | Мощность передачи Tx, dBm |
| `sensor.cellcom_sagemcom_fast5674_optical_temperature` | Температура оптического модуля, °C |
| `sensor.cellcom_sagemcom_fast5674_optical_last_change` | Сколько прошло с последнего изменения статуса оптики |
| `sensor.cellcom_sagemcom_fast5674_wan_status` | Статус WAN (`Up` / `Down`) |
| `sensor.cellcom_sagemcom_fast5674_public_ip` | Публичный IPv4 |
| `sensor.cellcom_sagemcom_fast5674_ipv4_status` | Статус IPv4 |
| `sensor.cellcom_sagemcom_fast5674_online_duration` | Время в сети |
| `sensor.cellcom_sagemcom_fast5674_router_uptime` | Аптайм роутера |
| `sensor.cellcom_sagemcom_fast5674_cpu_load` | Загрузка CPU, % |
| `sensor.cellcom_sagemcom_fast5674_memory_usage` | Память, % |
| `sensor.cellcom_sagemcom_fast5674_nat_connections` | Активные соединения NAT |
| `sensor.cellcom_sagemcom_fast5674_voice_line` | Телефонная линия (по умолчанию выключен) |
| `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz` | Wi-Fi 2.4 ГГц |
| `switch.cellcom_sagemcom_fast5674_wifi_5ghz` | Wi-Fi 5 ГГц |
| `switch.cellcom_sagemcom_fast5674_guest_2_4ghz` | Гостевой Wi-Fi 2.4 ГГц |
| `switch.cellcom_sagemcom_fast5674_guest_5ghz` | Гостевой Wi-Fi 5 ГГц |
| `button.cellcom_sagemcom_fast5674_reboot` | Перезагрузка роутера (интернет пропадёт на 2–3 минуты) |
| `button.cellcom_sagemcom_fast5674_speedtest` | Замер встроенными тестами роутера: пинг, загрузка, отдача |
| `sensor.cellcom_sagemcom_fast5674_speedtest_download` | Результат замера: загрузка, Мбит/с |
| `sensor.cellcom_sagemcom_fast5674_speedtest_upload` | Результат замера: отдача, Мбит/с (`unknown`, если роутер вернул неверный результат) |
| `sensor.cellcom_sagemcom_fast5674_speedtest_ping` | Пинг от роутера до 8.8.8.8 через WAN, мс (в атрибутах: мин., макс., потери %) |
| `sensor.cellcom_sagemcom_fast5674_speedtest_last_run` | Время последнего замера |
| `sensor.cellcom_sagemcom_fast5674_connected_devices` | Устройства, подключённые к роутеру Cellcom (в атрибутах: проводные / беспроводные) |
| `sensor.cellcom_sagemcom_fast5674_wan_download` / `…_wan_upload` | Трафик WAN всего, ГБ * |
| `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Режим моста, только статус * |
| `select.cellcom_sagemcom_fast5674_led_brightness` | Яркость индикаторов * |
| `switch.cellcom_sagemcom_fast5674_led_dark_mode` | Ночной режим индикаторов * |
| `switch.cellcom_sagemcom_fast5674_vpn_wireguard` | VPN-сервер WireGuard * |
| `switch.cellcom_sagemcom_fast5674_vpn_ipsec` | VPN-сервер IPsec * |
| `binary_sensor.cellcom_sagemcom_fast5674_vpn_client_connected` | Подключён ли клиент WireGuard * |

\* Создаются только если прошивка роутера отдаёт эти данные. Если Cellcom их скрыл, объектов просто не будет.

**Замер скорости** скачивает около 500 МБ и отправляет 100 МБ за раз. Не запускайте его по расписанию чаще, чем нужно.
Роутер запускает только один тип VPN за раз: включение WireGuard выключает IPsec, и наоборот.
Режим моста намеренно сделан без переключателя: после включения роутер перестаёт быть доступен для Home Assistant.

**Опрос.** Статус читается каждые 30 секунд без входа в роутер. Устройства, LED, VPN и трафик требуют входа, поэтому читаются реже: раз в 5 минут (меняется в «Настройках» интеграции, от 60 до 3600 секунд).

У переключателей Wi-Fi в атрибуте `ssid` — текущее имя сети.

Значок интеграции встроен (папка `brand/`) и показывается в Home Assistant 2026.3 и новее.

## Установка через HACS

1. HACS → ⋮ → **Пользовательские репозитории**.
2. Ссылка: `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`, тип: **Интеграция** → «Добавить».
3. Найдите **Cellcom Fiber for Sagemcom FAST5674** → «Скачать».
4. Перезапустите Home Assistant.
5. Настройки → Устройства и службы → **+ Добавить интеграцию** → «Cellcom Fiber for Sagemcom FAST5674».
6. Адрес роутера (обычно `10.100.102.1`), логин (обычно `home`) и пароль администратора.

Интервал опроса меняется в «Параметрах» интеграции (по умолчанию 30 секунд).

## Полное удаление

1. Настройки → Устройства и службы → Cellcom Fiber for Sagemcom FAST5674 → ⋮ → **Удалить**.
2. HACS → Cellcom Fiber for Sagemcom FAST5674 → ⋮ → **Удалить**.
3. Перезапустите Home Assistant.

Никаких строк в `configuration.yaml` интеграция не добавляет.

## Как это работает

- Статусы читаются из открытых страниц роутера `/api/v1/open` и `/api/v1/ui/SimpleDeviceInfo` (так же их показывает страница входа роутера).
- Для Wi-Fi, LED, VPN, перезагрузки и замера скорости интеграция входит в роутер так же, как его веб-интерфейс (SHA-512), делает одно действие и сразу выходит. Название сети и пароль Wi-Fi не меняются.
- Опасных функций нет и не будет: сброс к заводским, прошивка, резервные копии, файрвол, проброс портов, параметры GPON.

> Используйте на свой страх и риск. Интеграция не связана с Cellcom или Sagemcom.

---

## English

Local Home Assistant integration **Cellcom Fiber for Sagemcom FAST5674**.

- Sensors (no login needed): optical status, Rx/Tx power, optical module temperature, WAN status, public IP, online duration, uptime, CPU, memory, NAT connections.
- Binary sensors: optical link, internet.
- Switches (admin login): Wi-Fi 2.4 GHz, Wi-Fi 5 GHz, guest Wi-Fi 2.4/5 GHz.
- Buttons: reboot, built-in tests: ping (8.8.8.8 over WAN), download, upload. Results are kept across restarts; one run downloads about 500 MB and uploads 100 MB.
- Connected devices count.
- Created only if the firmware exposes them: WAN traffic totals, bridge mode (status only), LED brightness, LED dark mode, VPN WireGuard / IPsec switches, VPN client connected.
- Pages that need a login are polled every 5 minutes by default (configurable in the integration options).

Install via HACS as a custom repository (type: Integration), restart, then add **Cellcom Fiber for Sagemcom FAST5674** in *Settings → Devices & services*.
Remove: delete the integration entry, then remove it in HACS and restart.
