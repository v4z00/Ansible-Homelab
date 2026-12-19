# Install and update Homelab-Addon

Start with a standalone Allgm controller on Debian 12 or 13. Installation requires a signed pair in the same release channel: Allgm 1.1.12 or later **with `Homelab-Addon` in its signed publisher catalog**, and a signed `Homelab-Addon` release at or above 1.0.0. The Staging CI commits alone are not installable releases.

Once the pair is available and the Allgm publisher has been independently verified for that channel, run from the installed controller directory:

```sh
sudo bin/control addon add Homelab-Addon=https://github.com/v4z00/Ansible-Homelab.git
```

Allgm recognizes this repository and module ID from its signed catalog. It verifies the listed predecessor `Homelab` tag against the existing Homelab policy in that channel and requires the new tag to have the identical SSH signature fingerprint. A second key allowed for Allgm is insufficient. No separate publisher-key file is needed. The add-on command uses the installed Allgm release's channel. Review the plan before running the same command with `--apply PLAN_SHA256`.

The Allgm 1.1.4 and 1.1.11 bootstraps can install the signed Allgm base alone on a separate Staging test target with provisioned Staging trust. They cannot enroll `Homelab-Addon`; run `addon add` from the updated Allgm installation. To test offline, the add-on bundle must include both the new tag and the pinned predecessor tag.

Validate with `bin/control doctor`, `bin/control modules-check` and `bin/control update-check --check --offline`. Merge only the needed values from the private [settings example](examples/homelab/settings.example.yml). Later, use Allgm's `bin/control update-check --remote` and `--apply` for the shared signed plan. For an isolated staging controller use `--staging` consistently with the staging publisher policy.

## Former overlay

`Homelab-Addon` is the module ID in the new signed tags; `Homelab` identifies the former overlay. The IDs share the same repository and tag namespace but are not interchangeable. When a channel's newest tag belongs to `Homelab-Addon`, an old `Homelab` client rejects it and does not fall back to an older tag.

Existing overlays require a separately approved manual cutover: verify the controller backup and restore procedure, review active module settings and Cron entries, then prepare a clean Allgm installation and add the optional module. There is no automatic conversion.
