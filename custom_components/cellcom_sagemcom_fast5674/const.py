"""Constants for the Cellcom Fiber for Sagemcom FAST5674 integration."""

DOMAIN = "cellcom_sagemcom_fast5674"

CONF_SCAN_INTERVAL = "scan_interval"
CONF_DETAIL_INTERVAL = "detail_interval"
CONF_PING_HOST = "ping_host"
CONF_UPLOAD_SIZE = "upload_size"
CONF_SKIP_UPLOAD = "skip_upload"
CONF_UPLOAD_ATTEMPTS = "upload_attempts"
CONF_DOWNLOAD_URL = "download_url"
CONF_UPLOAD_URL = "upload_url"
DEFAULT_UPLOAD_ATTEMPTS = 4
CONF_PAUSE_LOGIN = "pause_login"
CONF_HIDE_PRIVATE = "hide_private"
CONF_Q_EXCELLENT = "quality_excellent"
CONF_Q_GOOD = "quality_good"
CONF_Q_WEAK = "quality_weak"
CONF_SPEEDTEST_EVERY = "speedtest_every_hours"
CONF_WATCHDOG = "watchdog_minutes"
CONF_NAMES_LANGUAGE = "names_language"  # "system" | "english"

DEFAULT_PING_HOST = "8.8.8.8"
UPLOAD_SIZES = ["25", "50", "100"]  # MB
DEFAULT_UPLOAD_SIZE = "100"
# optical RX thresholds, dBm: >= excellent, >= good, >= weak, below = critical
DEFAULT_Q_EXCELLENT = -20.0
DEFAULT_Q_GOOD = -24.0
DEFAULT_Q_WEAK = -27.0

DEFAULT_HOST = "10.100.102.1"
DEFAULT_USERNAME = "home"
DEFAULT_SCAN_INTERVAL = 30
MIN_SCAN_INTERVAL = 10
MAX_SCAN_INTERVAL = 300
DEFAULT_DETAIL_INTERVAL = 300
MIN_DETAIL_INTERVAL = 60
MAX_DETAIL_INTERVAL = 3600

MANUFACTURER = "Sagemcom"
DEFAULT_MODEL = "FAST5674"

# Wi-Fi switches: entity key -> (key in /api/v1/open, path in /api/v2/wireless/<path>)
WIFI_BANDS = {
    "wifi_2_4ghz": ("wifi_24", "24"),
    "wifi_5ghz": ("wifi_5", "5"),
    "guest_2_4ghz": ("guest_24", "guest24"),
    "guest_5ghz": ("guest_5", "guest5"),
}

# VPN switches: entity key -> router vpn_type
VPN_TYPES = {
    "vpn_wireguard": "WIREGUARD",
    "vpn_ipsec": "IPSEC",
}

# the watchdog never reboots the router more often than this
WATCHDOG_COOLDOWN = 6 * 3600
