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

`wifi-reboot` inherits the same policy. Without a mode or with `mode: approval`,
the [monthly example](../../examples/homelab/openwrt-reboot.schedule.example.yml)
records a reminder at 04:00 on the last Sunday, even without an `approval` block.
Only an explicit `mode: automatic` allows the schedule to invoke the handler.
In that mode, omitting `--limit` selects `openwrt_router` as in the old monthly
job. The same waves, recovery checks and exclusive tmux session apply, and the
scheduled job waits for completion without asking for input. Before enabling
a real automatic restart, secure the separate operational approval. Use
`bin/control schedules --check` for a plan without a restart or Cron write.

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
    "bin/control.d/openwrt-reboot.json": "1b7366caa423eaa102b23d58ba8ab80a885af8ffc493b6c44d5da5b760e7e7f3",
    "bin/control.d/openwrt-reboot.sh": "7c9767f75c10c0a28e1eeb0f31836edfd9c098e6c308cf9e520f4a11763c796a",
    "playbooks/homelab/playbooks/network/openwrt/openwrt_reboot_worker.sh": "c2a222fe13ab2edb305df7e325846a99e965a0ae7d6a62111ceb68beeb295579",
    "playbooks/homelab/playbooks/network/openwrt/openwrt_reboot.yml": "5af5744507c8e8c30ae583208e60c96171b6579048bf8987b10974a30f2d36b1"
  },
  "i18n": {
    "de": {
      "title": "OpenWrt-Neustart",
      "description": "Manuelle Einzelfreigabe oder ausdrücklich automatisch konfigurierter Neustart-Zeitplan.",
      "fields": {}
    },
    "en": {
      "title": "OpenWrt restart",
      "description": "Manual individual approval or explicitly authorized automatic scheduling.",
      "fields": {}
    }
  }
}
```

</details>
