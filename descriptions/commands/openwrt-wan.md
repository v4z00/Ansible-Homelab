# OpenWrt WAN check / OpenWrt-WAN-Prüfung

`bin/control openwrt-wan [--limit AP]` checks the configured WAN URL from the
OpenWrt router group when `features.openwrt` is enabled. Allgm's `wan-check`
invokes it with the same selection. Keep the default TLS verification enabled.
