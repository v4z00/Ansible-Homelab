# Install and update Homelab-Addon

Start with a standalone Allgm 1.1.12+ controller on Debian 12 or 13. Once signed releases are available for both modules and the channel's publisher key has been independently verified, use Allgm's installer from the controller:

```sh
bin/control addon add Homelab-Addon=https://github.com/v4z00/Ansible-Homelab.git \
  --publisher-key Homelab-Addon=/path/to/reviewed-public-key
```

Review the plan; use the same command with `--apply PLAN_SHA256` only after approval. `Homelab-Addon` is the release identity; `Homelab` identifies the former overlay. A staging branch commit alone is not a signed release. This add-on has no separate installer or trust store.

Validate with `bin/control doctor`, `bin/control modules-check` and `bin/control update-check --check --offline`. Merge only the needed values from the private [settings example](examples/homelab/settings.example.yml). Later, use Allgm's `bin/control update-check --remote` and `--apply` for the shared signed plan. For an isolated staging controller use `--staging` consistently with the staging publisher policy.

Existing overlays are handled separately by the operator: verify the controller backup and restore, review all active module settings and Cron entries, then prepare a clean Allgm installation and add the optional module. The add-on does not detect, alter or convert an overlay or its Cron entries.
