🇬🇧 [English](README.md) | 🇩🇪 [Deutsch](README.de.md)

# Ansible-Homelab

[![CI (staging)](https://github.com/v4z00/Ansible-Homelab/actions/workflows/ci.yml/badge.svg?branch=staging)](https://github.com/v4z00/Ansible-Homelab/actions/workflows/ci.yml?query=branch%3Astaging)

An infrastructure overlay for [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm/blob/main/README.md), not an independent controller replacement. It adds backup, OpenWrt and storage maintenance. Development and testing happen on `staging`; stable releases come from `main`. AI assists development; report unexpected behavior with a sanitized example and version.

## Contents

- [Architecture](#architecture)
- [Requirements and installation](#requirements-and-installation)
- [Usage and examples](#usage-and-examples)
- [Updates and troubleshooting](#updates-and-troubleshooting)
- [Security and documentation](#security-and-documentation)
- [Ecosystem](#ecosystem)

## Architecture

| Directory | Purpose |
|---|---|
| `bin/` | Controller command extensions |
| `examples/` | Example configuration, not an inventory for your network |
| `playbooks/` | Backup, network and storage entry points |
| `roles/` | Tasks used by playbooks |
| `scripts/` | Supporting scripts |
| `tools/` | Controller tooling |
| `update_check/` | Profile and update metadata |

## Requirements and installation

Use Debian 12 or 13 with the Allgm controller prerequisites, administrative rights, network access to the release sources, and independently provisioned release trust. See [installation](INSTALL.md) and the [Allgm installation guide](https://github.com/v4z00/Ansible-Allgm/blob/main/INSTALL.md). The public source requires no token. A fresh Homelab installation includes the base; its installer requires the separately provisioned bootstrap and keys.

After following the prerequisites, the signed bootstrap can install the profile:

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang en
```

Check the result from the installed controller directory:

```sh
cd /root/ansible
bin/control module-versions
bin/control list
```

## Usage and examples

Keep actual inventory, site variables, credentials and backup destinations outside the examples. Review targets, permissions, restore procedures and network connectivity before executing jobs. Backups and storage operations can change or expose data; router and access-point maintenance can interrupt access. For AP restarts, arrange waves and identify the administrative AP so it is handled last; a controller-side tmux session can survive a laptop Wi-Fi interruption. See [OpenWrt restart and scheduling](descriptions/commands/openwrt-reboot.md).

| Area | References |
|---|---|
| Backups | [Command](descriptions/commands/backup.md), [playbooks](playbooks/backup/) for controller configuration, cron, fstab and OpenWrt |
| Network | [OpenWrt playbooks](playbooks/network/openwrt/) for configuration, packages and wireless clients |
| Storage | [TrueNAS routing](descriptions/commands/truenas-routing.md), [ZFS properties](descriptions/commands/zfs-optimize.md) |

The wrapper `install.sh` selects `--profile Homelab` internally; `install-controller --allgm PATH` selects a local Allgm checkout. They have different trust and execution requirements; see [installation](INSTALL.md) for options and the explicit local-checkout caveat.

## Updates and troubleshooting

Preview an update and inspect its plan and conflicts before applying the exact plan hash. Include previously registered modules. Back up the controller and test restoration first. `bin/control module-versions` and `bin/control list` help identify the installed state; consult [installation](INSTALL.md#update-verification-and-rollback) for verification and rollback. A rollback writes controller code and does not undo changes made to managed hosts. Missing bootstrap or keys require provisioning trust, not bypassing verification.

## Security and documentation

Never publish credentials, inventories or private data. Limit SSH and privilege escalation to approved targets. Review job-specific effects before running; do not assume a check or preview reverses changes. Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

[Installation](INSTALL.md) · [Existing Debian installation and migration guide](descriptions/configurations/installation-homelab.md) · [Commands](descriptions/commands/) · [Playbooks](descriptions/playbooks/) · [Roles](descriptions/roles/) · [Changelog](descriptions/releases/homelab.md) · [Releases](https://github.com/v4z00/Ansible-Homelab/releases) · [MIT license](LICENSE)

## Ecosystem

| Project | Purpose |
|---|---|
| [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm/blob/main/README.md) | Controller, inventory and signed updates |
| [Ansible-Homelab](README.md) | Additional infrastructure roles for the controller |
| [Ansible-TUI](https://github.com/v4z00/Ansible-TUI/blob/main/README.md) | Terminal interface, catalog and jobs |
| [Ansible-SSS](https://github.com/v4z00/Ansible-SSS/blob/main/README.md) | Secret sharing as a separate project or add-on |
| [Windows-Core-DC](https://github.com/v4z00/Windows-Core-DC/blob/main/README.md) | PowerShell tools for domain controllers |
| [V4Z00-Mail-Relay](https://github.com/v4z00/V4Z00-Mail-Relay/blob/main/README.md) | SMTP relay with Postfix and Compose (WIP) |
