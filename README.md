# Ansible-Homelab

[English](README.md) · [Deutsch](README.de.md) · [Staging CI](https://github.com/v4z00/Ansible-Homelab/actions/workflows/ci.yml?query=branch%3Astaging)

`Homelab-Addon` is an optional add-on for [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm), version 1.1.12 or later. It provides OpenWrt checks, configuration and backup, TrueNAS host-name overrides, and a Zsh deployment. Allgm owns the controller installer, general backups, notifications, ZFS and schedules.

| What | Where |
|---|---|
| Install and update | [Installation and signed updates](INSTALL.md) |
| Configure features | [Private settings example](examples/homelab/settings.example.yml); all features default to off |
| OpenWrt backup | [`bin/control openwrt-backup --limit HOST`](descriptions/commands/openwrt-backup.md) |
| OpenWrt restart | [Individual approval and monthly reminder](descriptions/commands/openwrt-reboot.md) |
| TrueNAS and Zsh | [TrueNAS routing](descriptions/commands/truenas-routing.md) · [Zsh](descriptions/commands/zsh.md) |
| Maintainers | [Security and automation rules](SECURITY-BALANCE.md) · [Changelog](descriptions/releases/homelab.md) |

The add-on installs below `playbooks/homelab/`, exports distinct commands and hooks, and declares no replacements. An existing Homelab overlay requires a separately approved manual cutover after a verified backup.

Install only from the [signed pair](INSTALL.md): the Allgm release must list `Homelab-Addon` as a known source and the Homelab release must be signed for that module ID. Allgm reuses the authorized channel key.
