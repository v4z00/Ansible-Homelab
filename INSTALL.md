🇬🇧 [English](INSTALL.md) | 🇩🇪 [Deutsch](INSTALL.de.md)

# Install Ansible-Homelab

[Back to README](README.md)

## Contents

- [Prerequisites](#prerequisites)
- [Signed installation](#signed-installation)
- [Local checkout](#local-checkout)
- [Update, verification and rollback](#update-verification-and-rollback)
- [Troubleshooting and operation](#troubleshooting-and-operation)

## Prerequisites

Homelab is an Allgm overlay, not a standalone controller. Follow the [Allgm installation guide](https://github.com/v4z00/Ansible-Allgm/blob/main/INSTALL.md), including Debian 12 or 13 preparation, administrative access, network access and independent provisioning of the trusted bootstrap and per-module release keys. See [signed release provisioning](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md). The bootstrap verifies SSH-signed releases and SHA-256 manifests; do not treat a hash downloaded alongside untrusted code as an independent trust anchor.

The public release source does not require a token. If a separate private add-on needs one, use a short-lived fine-grained token restricted to that repository with Contents: Read-only. Avoid tokens in URLs, arguments, shell history, Git configuration and logs. The supported `--addon-token-file NAME=PATH` option necessarily reads a token from a file: protect and remove that file according to your credential policy. `--addon-url NAME=HTTPS_URL` selects an add-on source. Do not copy private URLs or credentials into reports.

## Signed installation

After provisioning trust, run on the intended controller:

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang en
```

Alternatively, this repository's `install.sh --lang en` calls the already provisioned bootstrap with `--profile Homelab` itself. It fails if the bootstrap is missing; the script alone does not establish trust. The bootstrap can also receive signed offline Git bundles with `--bundle NAME=PATH` for each supplied module. It creates a fresh checkout from verified commits. See the [existing installation and migration guide](descriptions/configurations/installation-homelab.md) and Allgm documentation for bundle and release details.

## Local checkout

`install-controller` finds a sibling `Ansible-Allgm` checkout, or `Allgm` if the former is absent. `--allgm PATH` must appear first and chooses a different Allgm checkout; remaining arguments are passed to its `bin/install-controller`. It sets `ANSIBLE_STAGING_SOURCE` to this checkout and `ANSIBLE_STAGING_OVERLAY=Homelab`. The base installer can use `CONTROLLER_PYTHON` to select its Python interpreter; it requires Python 3.10 or later for copying and Python 3.11–3.13 for Ansible.

Local checkout installation is not equivalent to a verified signed release. Review the source and Allgm's local installation procedure before using `--unverified-local-checkout`; never use it to bypass a failed signature check. A fresh installation can install missing Debian packages and write to the target. For actual options and target handling consult the [Allgm installation guide](https://github.com/v4z00/Ansible-Allgm/blob/main/INSTALL.md).

## Update, verification and rollback

Back up the controller and test restoration before adoption or updates. Supply all previously registered modules. Preview first:

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update
```

Inspect the plan and resolve conflicts. Only after approval, pass its exact hash as `--apply PLAN_SHA256` together with `--update`; the apply operation writes changes. Do not type the placeholder as a real hash.

```sh
cd /root/ansible
bin/control module-versions
bin/control list
bin/control update-check --remote
```

Installed modules are recorded in `versions.txt`; module versions, application versions and signed release tags are distinct. The installer reports a backup ID. `bin/control update-check --rollback BACKUP_ID` restores previous controller code and is a **writing** operation; it cannot reverse changes already performed on managed hosts. Verify configuration and operation afterwards. See [update approval and archive](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).

## Troubleshooting and operation

- Missing bootstrap: provision trust using Allgm instructions; rerun only after verifying the keys.
- Missing Allgm checkout or executable installer: supply a valid checkout with `--allgm PATH`; do not confuse this route with signed installation.
- Signature, hash or plan conflict: stop, inspect the source and plan, and resolve the discrepancy rather than disabling checks.
- Missing permissions or connectivity: inspect the controller prerequisites, intended targets and privilege escalation without exposing secrets.
- Keep personal inventory, credentials and backup destinations separate from `examples/`. Review playbook effects and restore procedures; network maintenance may disconnect access and storage or backup operations may alter data.

For custom workflows, maintain a separate local package with `code/playbooks/`, `code/roles/` or `code/scripts/`; the existing guide explains installation and local integrity checks. Enable repository hooks only when contributing: `git config core.hooksPath .githooks`; commits refresh the SHA-256 manifest.
