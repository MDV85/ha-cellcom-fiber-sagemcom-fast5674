<p align="center">
  <img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/logo.png" width="120" alt="Sagemcom F@st 5674 logo">
</p>

<h1 align="center">Sagemcom F@st 5674</h1>

<p align="center">
  <b>Fiber router for Home Assistant</b> · <b>נתב סיב ל-Home Assistant</b> · <b>Оптоволоконный роутер для Home Assistant</b>
</p>

<p align="center">
  <a href="https://hacs.xyz/"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom"></a>
  <a href="https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/releases"><img src="https://img.shields.io/github/v/release/MDV85/ha-cellcom-fiber-sagemcom-fast5674" alt="Release"></a>
  <img src="https://img.shields.io/github/license/MDV85/ha-cellcom-fiber-sagemcom-fast5674" alt="License">
</p>

<p align="center">
  Optics, internet, Wi-Fi, speed test and reboot for the Sagemcom FAST5674 fiber router. Local, no cloud.<br>
  סיב אופטי, אינטרנט, Wi-Fi, בדיקת מהירות ואתחול לנתב Sagemcom FAST5674. מקומי, ללא ענן.<br>
  Оптика, интернет, Wi-Fi, замер скорости и перезагрузка роутера Sagemcom FAST5674. Локально, без облака.
</p>

<p align="center">
  <a href="#en"><img src="https://img.shields.io/badge/README-English-7b2cbf?style=for-the-badge" alt="README English"></a>
  &nbsp;
  <a href="#he"><img src="https://img.shields.io/badge/README-%D7%A2%D7%91%D7%A8%D7%99%D7%AA-d6336c?style=for-the-badge" alt="README עברית"></a>
  &nbsp;
  <a href="#ru"><img src="https://img.shields.io/badge/README-%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-e01b24?style=for-the-badge" alt="README Русский"></a>
</p>

---

<a id="en"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/heading-en.png" height="45" alt="English"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-features.png" height="42" alt="Features"></h3>

- **Optics:** link, RX / TX power, signal quality, module temperature, voltage, laser current.
- **Internet:** status, public IP, connection type, total traffic and current speed.
- **Router:** uptime, CPU, memory, NAT, LAN ports (cable connected, speed), bridge mode.
- **Clients:** total, wired, main Wi-Fi, guest Wi-Fi, with a list of devices.
- **Wi-Fi switches:** main and guest, 2.4 and 5 GHz.
- **Speed test** built into the router: ping, download, upload, with live status.
- **Reboot** button and a **ping** action for any address.
- **Providers:** the integration talks only to the router, so the provider does not matter. Tested on **Cellcom** (Israel). It should work with any provider that supplies the FAST5674 with the same web interface; if it works for you with another provider, please tell us in [Issues](https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues) and we will add it here.
- **Local only**, no cloud. Status is read without logging in; actions log in, do one thing and log out right away.
- **Three languages** for setup: English, Hebrew, Russian. Entity names are in English, as in the router's web interface.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-entities.png" height="42" alt="Entities"></h3>

| Name | Entity | Description |
|---|---|---|
| Optical Link | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Fiber signal is present |
| Internet Status | `binary_sensor.cellcom_sagemcom_fast5674_internet` | The router has internet from the provider |
| Optical Link Status | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL`, etc. |
| Optical Module RX / TX Power | `sensor.cellcom_sagemcom_fast5674_optical_rx_power / …_tx_power` | Optical power, dBm |
| Optical Signal Quality | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Excellent / Good / Weak / Critical by RX power |
| Optical Module Temperature | `sensor.cellcom_sagemcom_fast5674_optical_temperature` | °C |
| Optical Module Voltage / Bias Current / Vendor * | `sensor.cellcom_sagemcom_fast5674_optical_voltage / …_bias_current / …_vendor` | Module voltage (V), laser current (mA), vendor |
| Optical Link Last Change | `sensor.cellcom_sagemcom_fast5674_optical_last_change` | Time since the optical status changed |
| WAN Status | `sensor.cellcom_sagemcom_fast5674_wan_status` | `Up` / `Down` |
| Public IPv4 Address | `sensor.cellcom_sagemcom_fast5674_public_ip` | Public IP |
| Connection Type * | `sensor.cellcom_sagemcom_fast5674_connection_type` | `PPPoE` / `Dynamic IP` / `Static IP` (VLAN, MTU) |
| LAN IPv4 Address * | `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | Router address in the home network |
| IPv4 Online Duration / Uptime | `sensor.cellcom_sagemcom_fast5674_online_duration / …_router_uptime` | Time online / since boot |
| CPU Load / Memory Usage | `sensor.cellcom_sagemcom_fast5674_cpu_load / …_memory_usage` | % |
| NAT Entries Used, IPv4 Status, Telephone Line | `sensor.cellcom_sagemcom_fast5674_nat_connections / …_ipv4_status / …_voice_line` | Diagnostics |
| WAN Received / Transmitted * | `sensor.cellcom_sagemcom_fast5674_wan_download / …_wan_upload` | Total traffic, GB |
| WAN Download / Upload Rate * | `sensor.cellcom_sagemcom_fast5674_wan_download_rate / …_wan_upload_rate` | Current speed, Mbit/s |
| Total Clients * | `sensor.cellcom_sagemcom_fast5674_connected_devices` | Connected devices (with a `devices` list: name, IP, MAC, port) |
| Total Wired / Main WiFi / Guest WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_wired_clients / …_main_wifi_clients / …_guest_wifi_clients` | Clients by connection |
| LAN1 Link / LAN1 Speed … * | `binary_sensor.cellcom_sagemcom_fast5674_lan1_link / sensor.cellcom_sagemcom_fast5674_lan1_speed` | Every LAN port: cable connected, speed |
| Bridge Mode * | `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Status only |
| Main WiFi 2.4 / 5 GHz | `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz / …_wifi_5ghz` | Turn the main Wi-Fi on / off |
| Guest WiFi 2.4 / 5 GHz | `switch.cellcom_sagemcom_fast5674_guest_2_4ghz / …_guest_5ghz` | Turn the guest Wi-Fi on / off |
| Speed Test | `button.cellcom_sagemcom_fast5674_speedtest` | Ping, download, upload measured by the router |
| Speed Test Download / Upload / Ping / Last Run | `sensor.cellcom_sagemcom_fast5674_speedtest_download / …_upload / …_ping / …_last_run` | Results (kept after restart) |
| Speed Test Status | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Idle / Running: Ping / Download / Upload |
| Reboot | `button.cellcom_sagemcom_fast5674_reboot` | Restart the router (internet down 2–3 min) |
| LED Brightness, LED Dark Mode * | `select.cellcom_sagemcom_fast5674_led_brightness / switch.cellcom_sagemcom_fast5674_led_dark_mode` | Router lights |
| VPN WireGuard / IPsec, VPN Client * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard / …_vpn_ipsec` | Router VPN server |

\* Created only if the router firmware exposes this data. The speed test downloads about 500 MB and uploads 100 MB per run.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-hacs.png" height="42" alt="Installation via HACS"></h3>

1. HACS → ⋮ → **Custom repositories**.
2. URL `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`, type **Integration** → **Add**.
3. Find **Sagemcom F@st 5674** → **Download**.
4. Restart Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-setup.png" height="42" alt="Setup"></h3>

1. Settings → Devices & services → **Add integration** → **Sagemcom F@st 5674**.
2. Router address (Cellcom: `10.100.102.1`), username (Cellcom: `home`) and the router password.
3. Polling intervals can be changed in the integration options. If the router password changes, Home Assistant asks for the new one.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-ping.png" height="42" alt="Ping action"></h3>

Pings any address from the router over WAN and returns the result:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-remove.png" height="42" alt="Removal"></h3>

1. Settings → Devices & services → Sagemcom F@st 5674 → ⋮ → **Delete**.
2. HACS → Sagemcom F@st 5674 → ⋮ → **Remove**.
3. Restart Home Assistant. Nothing is left in `configuration.yaml`.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-en-how.png" height="42" alt="How it works"></h3>

- Status comes from the router's public pages, the same data its login page shows.
- Wi-Fi names and passwords are never changed. The PPPoE login and serial numbers are never read into Home Assistant.
- No dangerous functions: factory reset, firmware, backup / restore, firewall, port forwarding, GPON settings.
- **Diagnostics:** ⋮ → Download diagnostics, with all secrets removed.
- Not affiliated with Cellcom or Sagemcom. Use at your own risk.


---

<a id="he"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/heading-he.png" height="45" alt="עברית · Hebrew"></h2>

<div dir="rtl">

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-features.png" height="42" alt="תכונות"></h3>

- **סיב אופטי:** חיבור, עוצמת RX / TX, איכות אות, טמפרטורת המודול, מתח, זרם לייזר.
- **אינטרנט:** מצב, IP ציבורי, סוג חיבור, תעבורה כוללת ומהירות נוכחית.
- **נתב:** זמן פעילות, מעבד, זיכרון, NAT, פורטי LAN (כבל מחובר, מהירות), מצב גשר.
- **לקוחות:** סה"כ, קווי, Wi-Fi ראשי, Wi-Fi אורחים, כולל רשימת מכשירים.
- **מתגי Wi-Fi:** ראשי ואורחים, 2.4 ו-5 GHz.
- **בדיקת מהירות** מובנית בנתב: פינג, הורדה, העלאה, עם מצב בזמן אמת.
- כפתור **אתחול** ופעולת **ping** לכל כתובת.
- **ספקים:** האינטגרציה מדברת רק עם הנתב, ולכן הספק לא משנה. נבדק על **סלקום**. אמורה לעבוד עם כל ספק שמספק FAST5674 עם אותו ממשק; אם היא עובדת אצלכם עם ספק אחר, ספרו לנו ב-[Issues](https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues) ונוסיף אותו כאן.
- **מקומי בלבד**, ללא ענן. המצב נקרא בלי התחברות; פעולות מתחברות, מבצעות פעולה אחת ומתנתקות מיד.
- **שלוש שפות** להגדרה: אנגלית, עברית, רוסית. שמות הישויות באנגלית, כמו בממשק הנתב.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-entities.png" height="42" alt="ישויות"></h3>

| שם | ישות | תיאור |
|---|---|---|
| Optical Link | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | יש אות סיב אופטי |
| Internet Status | `binary_sensor.cellcom_sagemcom_fast5674_internet` | לנתב יש אינטרנט מהספק |
| Optical Link Status | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL` וכו' |
| Optical Module RX / TX Power | `sensor.cellcom_sagemcom_fast5674_optical_rx_power / …_tx_power` | עוצמה אופטית, dBm |
| Optical Signal Quality | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | מצוין / טוב / חלש / קריטי לפי עוצמת RX |
| Optical Module Temperature | `sensor.cellcom_sagemcom_fast5674_optical_temperature` | °C |
| Optical Module Voltage / Bias Current / Vendor * | `sensor.cellcom_sagemcom_fast5674_optical_voltage / …_bias_current / …_vendor` | מתח המודול (V), זרם הלייזר (mA), יצרן |
| Optical Link Last Change | `sensor.cellcom_sagemcom_fast5674_optical_last_change` | זמן מאז שינוי מצב הסיב |
| WAN Status | `sensor.cellcom_sagemcom_fast5674_wan_status` | `Up` / `Down` |
| Public IPv4 Address | `sensor.cellcom_sagemcom_fast5674_public_ip` | כתובת IP ציבורית |
| Connection Type * | `sensor.cellcom_sagemcom_fast5674_connection_type` | `PPPoE` / `Dynamic IP` / `Static IP` (VLAN, MTU) |
| LAN IPv4 Address * | `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | כתובת הנתב ברשת הביתית |
| IPv4 Online Duration / Uptime | `sensor.cellcom_sagemcom_fast5674_online_duration / …_router_uptime` | זמן מקוון / מאז ההפעלה |
| CPU Load / Memory Usage | `sensor.cellcom_sagemcom_fast5674_cpu_load / …_memory_usage` | % |
| NAT Entries Used, IPv4 Status, Telephone Line | `sensor.cellcom_sagemcom_fast5674_nat_connections / …_ipv4_status / …_voice_line` | אבחון |
| WAN Received / Transmitted * | `sensor.cellcom_sagemcom_fast5674_wan_download / …_wan_upload` | תעבורה כוללת, GB |
| WAN Download / Upload Rate * | `sensor.cellcom_sagemcom_fast5674_wan_download_rate / …_wan_upload_rate` | מהירות נוכחית, Mbit/s |
| Total Clients * | `sensor.cellcom_sagemcom_fast5674_connected_devices` | מכשירים מחוברים (כולל רשימת `devices`: שם, IP, MAC, פורט) |
| Total Wired / Main WiFi / Guest WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_wired_clients / …_main_wifi_clients / …_guest_wifi_clients` | לקוחות לפי סוג חיבור |
| LAN1 Link / LAN1 Speed … * | `binary_sensor.cellcom_sagemcom_fast5674_lan1_link / sensor.cellcom_sagemcom_fast5674_lan1_speed` | כל פורט LAN: כבל מחובר, מהירות |
| Bridge Mode * | `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | מצב בלבד |
| Main WiFi 2.4 / 5 GHz | `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz / …_wifi_5ghz` | הפעלה / כיבוי של ה-Wi-Fi הראשי |
| Guest WiFi 2.4 / 5 GHz | `switch.cellcom_sagemcom_fast5674_guest_2_4ghz / …_guest_5ghz` | הפעלה / כיבוי של Wi-Fi האורחים |
| Speed Test | `button.cellcom_sagemcom_fast5674_speedtest` | פינג, הורדה והעלאה שהנתב מודד בעצמו |
| Speed Test Download / Upload / Ping / Last Run | `sensor.cellcom_sagemcom_fast5674_speedtest_download / …_upload / …_ping / …_last_run` | תוצאות (נשמרות אחרי הפעלה מחדש) |
| Speed Test Status | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Idle / Running: Ping / Download / Upload |
| Reboot | `button.cellcom_sagemcom_fast5674_reboot` | אתחול הנתב (האינטרנט ינותק ל-2–3 דקות) |
| LED Brightness, LED Dark Mode * | `select.cellcom_sagemcom_fast5674_led_brightness / switch.cellcom_sagemcom_fast5674_led_dark_mode` | נוריות הנתב |
| VPN WireGuard / IPsec, VPN Client * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard / …_vpn_ipsec` | שרת ה-VPN של הנתב |

\* נוצרת רק אם קושחת הנתב מספקת את הנתונים. בדיקת מהירות מורידה כ-500 MB ומעלה 100 MB בכל הרצה.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-hacs.png" height="42" alt="התקנה דרך HACS"></h3>

1. HACS → ⋮ → **Custom repositories**.
2. כתובת `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`, סוג **Integration** → **Add**.
3. חפשו **Sagemcom F@st 5674** → **Download**.
4. הפעילו מחדש את Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-setup.png" height="42" alt="הגדרה"></h3>

1. הגדרות → מכשירים ושירותים → **הוספת אינטגרציה** → **Sagemcom F@st 5674**.
2. כתובת הנתב (סלקום: `10.100.102.1`), שם משתמש (סלקום: `home`) וסיסמת הנתב.
3. את מרווחי העדכון אפשר לשנות באפשרויות האינטגרציה. אם סיסמת הנתב משתנה, Home Assistant יבקש את החדשה.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-ping.png" height="42" alt="פעולת Ping"></h3>

שולח פינג מהנתב דרך ה-WAN לכל כתובת ומחזיר את התוצאה:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-remove.png" height="42" alt="הסרה"></h3>

1. הגדרות → מכשירים ושירותים → Sagemcom F@st 5674 → ⋮ → **מחיקה**.
2. HACS → Sagemcom F@st 5674 → ⋮ → **Remove**.
3. הפעילו מחדש את Home Assistant. שום דבר לא נשאר ב-`configuration.yaml`.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-he-how.png" height="42" alt="איך זה עובד"></h3>

- המצב נקרא מהדפים הציבוריים של הנתב, אותם נתונים שמוצגים בדף הכניסה שלו.
- שמות וסיסמאות ה-Wi-Fi לא משתנים לעולם. פרטי ה-PPPoE והמספרים הסידוריים לא נקראים ל-Home Assistant.
- אין פעולות מסוכנות: איפוס, קושחה, גיבוי / שחזור, חומת אש, הפניית פורטים, הגדרות GPON.
- **אבחון:** ⋮ → הורדת אבחון, בלי סודות.
- לא קשור לסלקום או ל-Sagemcom. השימוש באחריותכם.

</div>


---

<a id="ru"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/heading-ru.png" height="45" alt="Русский · Russian"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-features.png" height="42" alt="Возможности"></h3>

- **Оптика:** линия, мощность RX / TX, качество сигнала, температура, напряжение и ток лазера модуля.
- **Интернет:** статус, внешний IP, тип подключения, трафик всего и текущая скорость.
- **Роутер:** аптайм, CPU, память, NAT, порты LAN (кабель подключён, скорость), режим моста.
- **Клиенты:** всего, проводные, основной Wi-Fi, гостевой Wi-Fi, со списком устройств.
- **Переключатели Wi-Fi:** основной и гостевой, 2.4 и 5 ГГц.
- **Замер скорости** самим роутером: пинг, загрузка, отдача, со статусом в реальном времени.
- Кнопка **перезагрузки** и действие **ping** до любого адреса.
- **Провайдеры:** интеграция общается только с роутером, поэтому провайдер не важен. Проверено на **Cellcom** (Израиль). Должна работать с любым провайдером, который выдаёт FAST5674 с таким же веб-интерфейсом; если у вас работает с другим провайдером, напишите в [Issues](https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/issues), и мы добавим его сюда.
- **Только локально**, без облака. Статус читается без входа; действия входят в роутер, делают одно и сразу выходят.
- **Три языка** настройки: английский, иврит, русский. Названия объектов на английском, как в интерфейсе роутера.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-entities.png" height="42" alt="Объекты"></h3>

| Название | Объект | Описание |
|---|---|---|
| Optical Link | `binary_sensor.cellcom_sagemcom_fast5674_optical_link` | Есть сигнал по оптике |
| Internet Status | `binary_sensor.cellcom_sagemcom_fast5674_internet` | Роутер получает интернет от провайдера |
| Optical Link Status | `sensor.cellcom_sagemcom_fast5674_optical_status` | `OPERATIONAL` и т. п. |
| Optical Module RX / TX Power | `sensor.cellcom_sagemcom_fast5674_optical_rx_power / …_tx_power` | Мощность оптики, дБм |
| Optical Signal Quality | `sensor.cellcom_sagemcom_fast5674_optical_signal_quality` | Excellent / Good / Weak / Critical по уровню RX |
| Optical Module Temperature | `sensor.cellcom_sagemcom_fast5674_optical_temperature` | °C |
| Optical Module Voltage / Bias Current / Vendor * | `sensor.cellcom_sagemcom_fast5674_optical_voltage / …_bias_current / …_vendor` | Напряжение модуля (В), ток лазера (мА), производитель |
| Optical Link Last Change | `sensor.cellcom_sagemcom_fast5674_optical_last_change` | Время с последнего изменения статуса оптики |
| WAN Status | `sensor.cellcom_sagemcom_fast5674_wan_status` | `Up` / `Down` |
| Public IPv4 Address | `sensor.cellcom_sagemcom_fast5674_public_ip` | Внешний IP |
| Connection Type * | `sensor.cellcom_sagemcom_fast5674_connection_type` | `PPPoE` / `Dynamic IP` / `Static IP` (VLAN, MTU) |
| LAN IPv4 Address * | `sensor.cellcom_sagemcom_fast5674_lan_ipv4` | Адрес роутера в домашней сети |
| IPv4 Online Duration / Uptime | `sensor.cellcom_sagemcom_fast5674_online_duration / …_router_uptime` | Время в сети / с включения |
| CPU Load / Memory Usage | `sensor.cellcom_sagemcom_fast5674_cpu_load / …_memory_usage` | % |
| NAT Entries Used, IPv4 Status, Telephone Line | `sensor.cellcom_sagemcom_fast5674_nat_connections / …_ipv4_status / …_voice_line` | Диагностика |
| WAN Received / Transmitted * | `sensor.cellcom_sagemcom_fast5674_wan_download / …_wan_upload` | Трафик всего, ГБ |
| WAN Download / Upload Rate * | `sensor.cellcom_sagemcom_fast5674_wan_download_rate / …_wan_upload_rate` | Текущая скорость, Мбит/с |
| Total Clients * | `sensor.cellcom_sagemcom_fast5674_connected_devices` | Подключённые устройства (со списком `devices`: имя, IP, MAC, порт) |
| Total Wired / Main WiFi / Guest WiFi Clients * | `sensor.cellcom_sagemcom_fast5674_wired_clients / …_main_wifi_clients / …_guest_wifi_clients` | Клиенты по типу подключения |
| LAN1 Link / LAN1 Speed … * | `binary_sensor.cellcom_sagemcom_fast5674_lan1_link / sensor.cellcom_sagemcom_fast5674_lan1_speed` | Каждый порт LAN: кабель подключён, скорость |
| Bridge Mode * | `binary_sensor.cellcom_sagemcom_fast5674_bridge_mode` | Только статус |
| Main WiFi 2.4 / 5 GHz | `switch.cellcom_sagemcom_fast5674_wifi_2_4ghz / …_wifi_5ghz` | Включить / выключить основной Wi-Fi |
| Guest WiFi 2.4 / 5 GHz | `switch.cellcom_sagemcom_fast5674_guest_2_4ghz / …_guest_5ghz` | Включить / выключить гостевой Wi-Fi |
| Speed Test | `button.cellcom_sagemcom_fast5674_speedtest` | Пинг, загрузка, отдача — меряет сам роутер |
| Speed Test Download / Upload / Ping / Last Run | `sensor.cellcom_sagemcom_fast5674_speedtest_download / …_upload / …_ping / …_last_run` | Результаты (сохраняются после перезапуска) |
| Speed Test Status | `sensor.cellcom_sagemcom_fast5674_speedtest_status` | Idle / Running: Ping / Download / Upload |
| Reboot | `button.cellcom_sagemcom_fast5674_reboot` | Перезагрузка роутера (интернет пропадёт на 2–3 мин) |
| LED Brightness, LED Dark Mode * | `select.cellcom_sagemcom_fast5674_led_brightness / switch.cellcom_sagemcom_fast5674_led_dark_mode` | Индикаторы роутера |
| VPN WireGuard / IPsec, VPN Client * | `switch.cellcom_sagemcom_fast5674_vpn_wireguard / …_vpn_ipsec` | VPN-сервер роутера |

\* Создаётся, только если прошивка роутера отдаёт эти данные. Замер скорости скачивает около 500 МБ и отправляет 100 МБ за раз.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-hacs.png" height="42" alt="Установка через HACS"></h3>

1. HACS → ⋮ → **Пользовательские репозитории**.
2. URL `https://github.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674`, тип **Интеграция** → **Добавить**.
3. Найдите **Sagemcom F@st 5674** → **Скачать**.
4. Перезапустите Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-setup.png" height="42" alt="Настройка"></h3>

1. Настройки → Устройства и службы → **Добавить интеграцию** → **Sagemcom F@st 5674**.
2. Адрес роутера (Cellcom: `10.100.102.1`), логин (Cellcom: `home`) и пароль роутера.
3. Интервалы опроса меняются в настройках интеграции. Если пароль роутера поменяется, Home Assistant сам попросит новый.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-ping.png" height="42" alt="Действие Ping"></h3>

Пингует любой адрес с роутера через WAN и возвращает результат:

```yaml
action: cellcom_sagemcom_fast5674.ping
data:
  host: 1.1.1.1
  count: 4
response_variable: result
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-remove.png" height="42" alt="Удаление"></h3>

1. Настройки → Устройства и службы → Sagemcom F@st 5674 → ⋮ → **Удалить**.
2. HACS → Sagemcom F@st 5674 → ⋮ → **Удалить**.
3. Перезапустите Home Assistant. В `configuration.yaml` ничего не остаётся.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-cellcom-fiber-sagemcom-fast5674/main/images/h-ru-how.png" height="42" alt="Как это работает"></h3>

- Статус берётся с открытых страниц роутера — те же данные, что на его странице входа.
- Имена и пароли Wi-Fi никогда не меняются. Логин PPPoE и серийные номера в Home Assistant не попадают.
- Опасных функций нет: сброс, прошивка, резервные копии, файрвол, проброс портов, параметры GPON.
- **Диагностика:** ⋮ → Скачать диагностику, все секреты вырезаны.
- Не связано с Cellcom или Sagemcom. Используйте на свой страх и риск.

---

## License · רישיון · Лицензия

[MIT](LICENSE)
