# OpenWrt DNS check / OpenWrt-DNS-Prüfung

`bin/control openwrt-dns [--limit AP]` checks DNS from the OpenWrt router group
when `features.openwrt` is enabled. Allgm's `dns-check` invokes it with the same
selection. A lookup error remains visible in the command's status and configured
operations reports; other selected routers remain independent.
