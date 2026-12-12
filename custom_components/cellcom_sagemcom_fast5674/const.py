"""Constants for the Cellcom Fiber for Sagemcom FAST5674 integration."""

DOMAIN = "cellcom_sagemcom_fast5674"

CONF_SCAN_INTERVAL = "scan_interval"
CONF_DETAIL_INTERVAL = "detail_interval"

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
