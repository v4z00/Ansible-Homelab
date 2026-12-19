# OpenWrt restart in approved waves / OpenWrt-Neustart in freigegebenen Wellen

With `features.openwrt: true`, preview the exact selection:

```sh
bin/control openwrt-reboot --limit AP --check
```

After obtaining explicit approval for that selection and time, the operator
can run `bin/control openwrt-reboot --limit AP --confirm-approved`. The worker
uses tmux and checks for a new boot ID and ubus reachability. Reattach with
`tmux attach -t ansible-openwrt-reboot` after a disconnect. Numbered waves run
in order; unnumbered APs run individually, then the admin APs last. A failed
wave prevents subsequent waves. See the [inventory example](../../examples/homelab/openwrt-reboot.inventory.example.yml).

`wifi-reboot` is an alias with the same `schedule_policy: approval`. The
[monthly example](../../examples/homelab/openwrt-reboot.schedule.example.yml)
records an approval reminder at 04:00 on the last Sunday. Allgm's scheduler never
calls the handler. Review the reminder's target, reason, outage and manual
actions and get the separate approval before any restart.

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "command",
  "ref": "openwrt-reboot",
  "title": "OpenWrt-Neustart in freigegebenen Wellen",
  "documented": true,
  "fields": [],
  "sources": [
    "bin/control.d/openwrt-reboot.json",
    "bin/control.d/openwrt-reboot.sh",
    "playbooks/homelab/playbooks/network/openwrt/openwrt_reboot_worker.sh",
    "playbooks/homelab/playbooks/network/openwrt/openwrt_reboot.yml"
  ],
  "source_hashes": {
    "bin/control.d/openwrt-reboot.json": "8c0f64abf0111056c3bf94a68f618cede7fea366fec403bfff4be80ad3e75d4c",
    "bin/control.d/openwrt-reboot.sh": "793fcfcf1fd4c972a2f673b9552640298af1edf938dbc06b1fd30058241f11b7",
    "playbooks/homelab/playbooks/network/openwrt/openwrt_reboot_worker.sh": "c2a222fe13ab2edb305df7e325846a99e965a0ae7d6a62111ceb68beeb295579",
    "playbooks/homelab/playbooks/network/openwrt/openwrt_reboot.yml": "5af5744507c8e8c30ae583208e60c96171b6579048bf8987b10974a30f2d36b1"
  },
  "i18n": {
    "de": {
      "title": "OpenWrt-Neustart",
      "description": "Neustart erst nach Einzelfreigabe.",
      "fields": {}
    },
    "en": {
      "title": "OpenWrt restart",
      "description": "Restart only after individual approval.",
      "fields": {}
    }
  }
}
```

</details>
