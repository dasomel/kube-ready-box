# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- `tools/release/build-arm64.sh` waits for stale VMware DHCP leases before an Ubuntu 26.04 build attempt
  (`tools/release/wait-dhcp-lease.py`). The 26.04 installer sends a new DHCP client-id every boot; a lease left by the
  previous 26.04 build VM (same MAC, 30 minutes) made `vmnet-dhcpd` NAK it, so cloud-init got no autoinstall data and the
  installer hung on the language screen (#142, mistakes-log #35). No box content changes.

## [0.3.10] - 2026-12-27

### Security

- Rebuild for Box CVE scan #150: Ubuntu 24.04 kernel `6.8.0-155` -> `6.8.0-163` and 26.04 kernel `7.0.0-48` -> `7.0.0-56`
  (linux image, headers, modules, tools, `linux-libc-dev`), and the Rocky 9 grub2, samba/ldb/talloc, sqlite and
  shadow-utils HIGH fixes published on 2026-12-24. The 0.3.9 boxes were unchanged; the advisories were new. Ubuntu 0.3.10
  and Rocky 0.1.8 passed the Trivy gate (0 fixable CRITICAL/HIGH) for all 10 images; amd64 boot evidence is the
  `build-amd64.yml` runs 52030609245 (24.04, second attempt after a firmware-menu boot stall) and 51736360819 (26.04).
- **arm64 boot checks were not run** (owner decision, evidence `boot.status` = `UNKNOWN`): a running narwhal `master-1`
  VM shares vmnet, and `vagrant up` reached it instead of the new VM (mistakes-log #36). Scan evidence is complete.
- arm64 boxes and amd64 CI boxes were built at `7b1a745`.

### Fixed

- `tools/release/verify-candidate.sh` refuses the boot stage while any other VMware VM is running, and checks right after
  `vagrant up` that the guest MAC equals the new VM's vmx MAC (D7).
- `tools/release/evidence.py --boot-not-run SHORT=REASON` records an arm64 box without boot evidence as `UNKNOWN`
  instead of refusing; it is never counted as PASS.

## [0.3.9] - 2026-12-19

### Security

- Rebuild for Box CVE scan #136: yq v4.55.1 (Go 1.27.5, fixes CVE-2026-97054, #138), shadow `login`/`passwd`
  CVE-2026-150246 (Ubuntu 24.04), Rocky kernel 5.14.0-741.32+/glibc/expat/dbus HIGH and CRITICAL fixes.
  Ubuntu 0.3.9 and Rocky 0.1.7 passed the Trivy gate (0 fixable CRITICAL/HIGH) and, for vmware_desktop arm64,
  the boot check; amd64 boot evidence is the `build-amd64.yml` runs 50297028742 / 50297035152.
- `ubuntu-26.04-xfs` `vmware_desktop` arm64 0.3.9 was added to the release on 2026-12-21 (built at `a0616be`,
  docs-only after `1b7c87b`; Trivy gate PASS, boot check PASS). It missed the 2026-12-19 release because the
  installer did not pick up autoinstall in six attempts (#142, mistakes-log #35).
- arm64 boxes were built at `4708fce`, amd64 CI boxes at `1b7c87b` (adds the `SANDBOX_PROFILE`-only gVisor pin
  from #139).

### Changed

- **gVisor 20261026.0 -> 20261123.2** (`packer/scripts/10-sandbox-runtime.sh`, `SANDBOX_PROFILE=1` only): newest
  release past the 14-day cooling window (tagged 2026-11-28; `20261130.0` was tagged 2026-12-02 and is still
  cooling). Per-arch tarball SHA-256 values match the release's `SHA256SUMS`; the tarball keeps the same member
  layout (`runsc`, shim, seven `gvisor-bin/` sidecars). The previous `20261026.0` pins stay as the rollback
  target. Container-level evidence only (script run in an isolated mount namespace on Ubuntu 24.04 amd64,
  `runsc --version` = `release-20261123.2`); no box has been built with it yet.
- Docs: the post-install Kubernetes examples (README, README-ko, `docs/usage.md`, `docs/k8s-post-install.md`)
  now use v1.37 instead of the end-of-life v1.31, matching the Lima PoC (`test-vm/lima`, v1.37). The kubeadm
  config example moves from `kubeadm.k8s.io/v1beta3`, which kubeadm v1.37 no longer ships, to `v1beta4`;
  crictl example `v1.37.0`.

### Fixed

- `tools/node-readiness-manifest.sh` defaulted to `/etc/vagrant-box/info.json`, which no build creates, so a run
  without arguments failed on the missing file. It now defaults to `/etc/vagrant-box/manifest.json`, which every
  box (Ubuntu, Rocky, NixOS) ships with a `version` field.
- Docs now match the code: README/README-ko "Verify Box Tuning" uses `info.txt`, `manifest.json` and
  `k8s-node-preflight` instead of the nonexistent `info.json` and `check-tuning.sh`; `docs/architecture.md` describes
  the live-server ISO + autoinstall (Ubuntu), minimal ISO + kickstart (Rocky) and nixos-generators (NixOS) build
  inputs instead of a cloud image; `packer/README.md` matches today's layout, Rocky targets, variables, output names,
  script order and Packer 1.10+ requirement.

## [0.3.8] - 2026-12-08

Security rebuild of all boxes: Ubuntu (0.3.8), Rocky 9 (0.1.6) and NixOS (0.2.5). The daily Box CVE
scan failed every day from 2026-12-01 to 2026-12-07 (issue [#132](https://github.com/dasomel/kube-ready-box/issues/132), last run
[47793564506](https://github.com/dasomel/kube-ready-box/actions/runs/47793564506)) because of the Rocky 9 0.1.5 boxes; Ubuntu passed the
scan but carried a MEDIUM backlog and was rebuilt in the same release. All 11 archives are assets of
`v0.3.8`, so every catalog's latest version comes from one release again (Ubuntu 24.04 and 26.04
`0.3.8`, Rocky 9 `0.1.6`, NixOS `0.2.5`). No source change was needed for Ubuntu or Rocky: the
build's `apt-get full-upgrade` and `dnf -y update` picked the fixes up. Source revision: `4f20b2d`.
Security response history: `docs/security-response.md`.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.8 | vmware_desktop | arm64 | 6.8.0-155-generic | 1.45 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.8 | vmware_desktop | arm64 | 6.8.0-155-generic | 1.55 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.8 | vmware_desktop | arm64 | 7.0.0-48-generic | 1.74 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.8 | vmware_desktop | arm64 | 7.0.0-48-generic | 1.97 GiB |
| `dasomel/rocky-9-ext4` | 0.1.6 | vmware_desktop | arm64 | 5.14.0-741.29.1.el9_9.aarch64 | 1.82 GiB |
| `dasomel/rocky-9-xfs` | 0.1.6 | vmware_desktop | arm64 | 5.14.0-741.29.1.el9_9.aarch64 | 1.98 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.8 | virtualbox | amd64 | 6.8.0-155-generic | 1.60 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.8 | virtualbox | amd64 | 6.8.0-155-generic | 1.64 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.8 | virtualbox | amd64 | 7.0.0-48-generic | 1.69 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.8 | virtualbox | amd64 | 7.0.0-48-generic | 1.89 GiB |
| `dasomel/nixos-kube-ready` | 0.2.5 | libvirt | arm64 | 6.18.66 | 0.97 GiB |

Kernels moved on all three families (Ubuntu 24.04 `6.8.0-151-generic` -> `6.8.0-155-generic`,
26.04 `7.0.0-44-generic` -> `7.0.0-48-generic`, Rocky `5.14.0-741.27.1.el9_9.aarch64` ->
`5.14.0-741.29.1.el9_9.aarch64`, NixOS `6.18.64` -> `6.18.66`). Every Ubuntu and Rocky candidate
was gated with `tools/release/verify-candidate.sh`: Trivy 0.76.0 scan status PASS, **0 fixable
OS-package CVEs**, plus the same one fixable MEDIUM `yq` finding as 0.3.5 to 0.3.7
(CVE-2026-97054; `yq` v4.54.3 is still the latest upstream release, checked 2026-12-08). The
`vmware_desktop` arm64 boxes were built with `tools/release/build-arm64.sh` and boot-verified on
VMware Fusion (guest checks, `vagrant reload`, `verify_box.sh --rfp-profile` failures=0 on Ubuntu or
Rocky preflight status PASS on Rocky). The Ubuntu guests showed 0 pending `-security` packages, with
`openssl` `3.0.13-0ubuntu3.18` on 24.04 and `3.5.5-1ubuntu3.8` on 26.04. The `virtualbox` amd64 Ubuntu
boxes were built and boot-tested by `.github/workflows/build-amd64.yml`: 24.04 in run
[47937966797](https://github.com/dasomel/kube-ready-box/actions/runs/47937966797) and 26.04 in run
[47937971759](https://github.com/dasomel/kube-ready-box/actions/runs/47937971759), both on the first attempt. The 24.04 ext4 arm64 build
needed three attempts (Packer "Script disconnected unexpectedly", [mistakes log
#26](docs/mistakes-log.md); an immediate retry reached the previous attempt's VM address and failed
on its dpkg lock; the third, from a clean state, passed) and the 24.04 xfs arm64 build needed two
(its first try hit the same stale address). All other boxes built on the first attempt. NixOS 0.2.5
was boot-verified with `vagrant-qemu` (0 failed units, `containerd` active); its
`nixos/preflight.sh` result is unchanged from the 0.2.x baseline (`containerd_systemdcgroup` FAIL,
`runtime_runc` UNKNOWN, `time_sync` UNKNOWN). NixOS is not scannable by Trivy, so its scan status is
UNKNOWN, not PASS. Exact archives, checksums and validation scope:
[release evidence](docs/releases/v0.3.8-evidence.json).

### Security

- **Rocky 9 0.1.5 -> 0.1.6 (kernel CRITICAL/HIGH, and more)**: the shipped 0.1.5 boxes had fixable
  CRITICAL and HIGH CVEs: kernel `5.14.0-741.27.1.el9_9` -> `5.14.0-741.29.1.el9_9` (40 CVE ids
  including CRITICAL, for example CVE-2026-46280, CVE-2026-53360, CVE-2026-63830) and
  `5.14.0-741.28.1` (2 HIGH), `sqlite-libs` `3.34.1-11` -> `3.34.1-12` (9 HIGH), `git` `2.52.0-1` ->
  `2.52.1-1` (4 HIGH) and `json-glib` (1 HIGH), plus MEDIUM `libmodulemd` and `python3`
  `3.9.25-16` -> `3.9.25-17`. Read in the booted 0.1.6 guest: kernel
  `5.14.0-741.29.1.el9_9.aarch64`, `glibc` `2.34-290.el9_9`, `openssl` `3.5.9-1.el9_9`,
  `openssh-server` `9.9p1-17.el9_9.rocky.0.1`.
- **Ubuntu 24.04 0.3.6 -> 0.3.8 (MEDIUM backlog and kernel)**: the shipped 0.3.6 boxes passed the
  daily scan but carried 129 fixable MEDIUM and 2 LOW findings: `rsync` (34 CVEs), `sqlite` (10),
  `python3.12` (7), `jq` (6), `openssl` `3.0.13-0ubuntu3.16` -> `3.0.13-0ubuntu3.18` (4), `git` (3),
  `util-linux`, `rsyslog`, `libtiff`, `expat`, `libevent`, `gpgme` and `cyrus-sasl`. The rebuilt
  boxes also carry kernel `6.8.0-155-generic` (was `6.8.0-151-generic`), read in the booted guest.
- **Ubuntu 26.04 0.3.7 -> 0.3.8 (MEDIUM backlog and kernel)**: the shipped 0.3.7 boxes passed the
  daily scan but carried 147 fixable MEDIUM and 1 LOW findings: `rsync` (33 CVEs), `sqlite` (10),
  `openssl` `3.5.5-1ubuntu3.7` -> `3.5.5-1ubuntu3.8` (9), `jq` (6), `perl`
  `5.40.1-7ubuntu0.4` -> `5.40.1-7ubuntu0.5` (5), `git`, `util-linux`, `rsyslog`, `expat`,
  `libevent`, `gpgme` and `cyrus-sasl`. The rebuilt boxes also carry kernel `7.0.0-48-generic` (was
  `7.0.0-44-generic`), read in the booted guest.
- **NixOS 0.2.4 -> 0.2.5 (kernel 6.18.64 -> 6.18.66, [PR #134](https://github.com/dasomel/kube-ready-box/pull/134))**: the `nixpkgs` pin
  moved from `nixos-26.05` `94c3211` to `3c1b4ae` (2026-12-05). Only the kernel changed; OpenSSH
  10.6p2, OpenSSL 3.6.5, glibc 2.42, containerd 2.3.3, runc 1.4.3, systemd 260.5, sqlite 3.53.3,
  git 2.54.0 and rsync 3.5.2 are unchanged (measured from the `nixpkgs` version attributes; kernel,
  OpenSSH and OpenSSL also read in the booted guest).
- **Still open: `yq` v4.54.3 (Go 1.27.3) carries Go standard-library CVE-2026-97054** (`net/http`
  server `MaxBytesReader` issue; fixed in Go 1.27.4 / 1.26.11; rated MEDIUM by Trivy). Upstream `yq`
  has no release built with a fixed Go yet (v4.54.3 is still the latest, checked 2026-12-08), so
  every Ubuntu 0.3.8 and Rocky 0.1.6 candidate scan reports one fixable MEDIUM finding for
  `usr/local/bin/yq`. No scan exception was added; see `docs/build-inputs.md`.

## [0.3.7] - 2026-11-28

Security rebuild of Rocky 9 (0.1.5) and Ubuntu 26.04 (0.3.7). The daily Box CVE scan failed on
2026-11-27 (issue [#130](https://github.com/dasomel/kube-ready-box/issues/130), run
[45975486380](https://github.com/dasomel/kube-ready-box/actions/runs/45975486380)) for the Rocky 9
boxes; Ubuntu 26.04 passed the scan but had fixable MEDIUM `binutils` CVEs and was rebuilt in the
same release. Ubuntu 24.04 (0.3.6) had only the open `yq` finding and was not rebuilt; it stays an
asset of `v0.3.6`. NixOS (0.2.4) is unchanged and stays an asset of `v0.3.5`. The six rebuilt
archives are assets of `v0.3.7`, so the catalogs now carry different latest versions per box
(Ubuntu 24.04 `0.3.6`, Ubuntu 26.04 `0.3.7`, Rocky 9 `0.1.5`, NixOS `0.2.4`). No source change was
needed: Rocky's `dnf -y update` and Ubuntu's `apt-get full-upgrade` picked the fixes up at build
time. Source revision: `cdc7788`. Security response history: `docs/security-response.md`.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/rocky-9-ext4` | 0.1.5 | vmware_desktop | arm64 | 5.14.0-741.27.1.el9_9.aarch64 | 1.82 GiB |
| `dasomel/rocky-9-xfs` | 0.1.5 | vmware_desktop | arm64 | 5.14.0-741.27.1.el9_9.aarch64 | 1.97 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.7 | vmware_desktop | arm64 | 7.0.0-44-generic | 1.74 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.7 | vmware_desktop | arm64 | 7.0.0-44-generic | 1.97 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.7 | virtualbox | amd64 | 7.0.0-44-generic | 1.69 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.7 | virtualbox | amd64 | 7.0.0-44-generic | 1.90 GiB |

The Rocky kernel moved to `5.14.0-741.27.1.el9_9.aarch64`; the Ubuntu 26.04 kernel is unchanged
(`7.0.0-44-generic`). Every candidate was gated with `tools/release/verify-candidate.sh`: Trivy
0.76.0 scan status PASS, **0 fixable OS-package CVEs**, plus the same one fixable MEDIUM `yq`
finding as 0.3.5 and 0.3.6 (CVE-2026-97054; `yq` v4.54.3 is still the latest upstream release,
checked 2026-11-28). The `binutils` and Rocky kernel/openssh findings are gone. The `vmware_desktop`
arm64 boxes were built with `tools/release/build-arm64.sh` (first real use of that script), each on
its first attempt, and boot-verified on VMware Fusion (guest checks, `vagrant reload`, Rocky
preflight status PASS on Rocky 0.1.5; `verify_box.sh --rfp-profile` failures=0 and 0 pending
`-security` packages on Ubuntu 26.04 0.3.7, with guest `libc6` `2.43-2ubuntu2.7`, `openssh-server`
`1:10.2p1-2ubuntu3.8` and `openssl` `3.5.5-1ubuntu3.7`). The `virtualbox` amd64 Ubuntu 26.04 boxes
were built and boot-tested by `.github/workflows/build-amd64.yml` in run
[46096248123](https://github.com/dasomel/kube-ready-box/actions/runs/46096248123) on the first
attempt. Exact archives, checksums and validation scope:
[release evidence](docs/releases/v0.3.7-evidence.json).

### Security

- **Rocky 9 0.1.4 -> 0.1.5 (kernel HIGH and openssh MEDIUM)**: the shipped 0.1.4 boxes had 10
  fixable HIGH kernel CVEs (for example CVE-2026-64458, CVE-2026-64541, CVE-2026-74302; kernel
  `5.14.0-741.24.1.el9_9` -> `5.14.0-741.27.1.el9_9`) and 5 fixable MEDIUM `openssh` CVEs (for
  example CVE-2026-106552, CVE-2026-106553, CVE-2026-106582; `9.9p1-16` -> `9.9p1-17`). Read in the
  booted 0.1.5 guest: kernel `5.14.0-741.27.1.el9_9.aarch64`, `openssh-server`
  `9.9p1-17.el9_9.rocky.0.1`, `glibc` `2.34-290.el9_9`, `openssl` `3.5.9-1.el9_9`.
- **Ubuntu 26.04 0.3.6 -> 0.3.7 (binutils, MEDIUM)**: the shipped 26.04 0.3.6 boxes passed the
  daily scan (no fixable HIGH/CRITICAL) but carried 10 fixable MEDIUM `binutils` CVEs (for example
  CVE-2026-15003, CVE-2026-19548, CVE-2026-3441; `binutils` `2.46-3ubuntu2` -> `2.46-3ubuntu2.1`,
  81 MEDIUM findings counted across 8 binary packages). Ubuntu 24.04 0.3.6 had no fixable OS-package
  CVEs (only the `yq` finding) and was not rebuilt.
- **Still open: `yq` v4.54.3 (Go 1.27.3) carries Go standard-library CVE-2026-97054** (`net/http`
  server `MaxBytesReader` issue; fixed in Go 1.27.4 / 1.26.11; rated MEDIUM by Trivy). Upstream `yq`
  has no release built with a fixed Go yet (v4.54.3 is still the latest, checked 2026-11-28), so
  every Ubuntu 26.04 0.3.7 and Rocky 0.1.5 candidate scan reports one fixable MEDIUM finding for
  `usr/local/bin/yq`. No scan exception was added; see `docs/build-inputs.md`.

## [0.3.6] - 2026-11-27

Ubuntu-only rebuild (0.3.6) for an AppArmor setting that breaks signals inside containers on
Ubuntu 26.04. Rocky 0.1.4 and NixOS 0.2.4 are unchanged and stay assets of `v0.3.5`. The eight
Ubuntu archives are assets of `v0.3.6`. Source revision: `f10c688`. Kernels are the same as 0.3.5
(24.04 `6.8.0-151-generic`, 26.04 `7.0.0-44-generic`).

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.6 | vmware_desktop | arm64 | 6.8.0-151-generic | 1.59 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.6 | vmware_desktop | arm64 | 6.8.0-151-generic | 1.55 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.6 | vmware_desktop | arm64 | 7.0.0-44-generic | 1.75 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.6 | vmware_desktop | arm64 | 7.0.0-44-generic | 1.97 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.6 | virtualbox | amd64 | 6.8.0-151-generic | 1.62 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.6 | virtualbox | amd64 | 6.8.0-151-generic | 1.65 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.6 | virtualbox | amd64 | 7.0.0-44-generic | 1.69 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.6 | virtualbox | amd64 | 7.0.0-44-generic | 1.88 GiB |

Every candidate was gated with `tools/release/verify-candidate.sh`: Trivy 0.76.0 scan status PASS,
0 fixable OS-package CVEs, plus the same one fixable MEDIUM `yq` finding as 0.3.5 (CVE-2026-97054;
`yq` v4.54.3 is still the latest upstream release, checked 2026-11-27). The `vmware_desktop` arm64
boxes were boot-verified on VMware Fusion (guest checks, `vagrant reload`, `verify_box.sh
--rfp-profile` failures=0, 0 pending `-security` packages). The 26.04 ext4 boot check was run twice:
the first attempt passed but its guest `apt-get update` failed, so pending security updates were
UNKNOWN; the second attempt read 0. The `virtualbox` amd64 boxes were built and boot-tested by
`.github/workflows/build-amd64.yml` (24.04 run
[45854492882](https://github.com/dasomel/kube-ready-box/actions/runs/45854492882), 26.04 run
[45854497755](https://github.com/dasomel/kube-ready-box/actions/runs/45854497755)); both xfs jobs
needed a rerun (24.04: ISO download HTTP/2 stream error; 26.04: installer kernel overlayfs Oops,
mistakes-log #28). The 26.04 ext4 arm64 build needed one retry (SSH disconnect during
`01-base.sh`). Exact archives and checksums: [release evidence](docs/releases/v0.3.6-evidence.json).

The fix was checked end to end on the 26.04 ext4 arm64 candidate with k3s v1.37.2: at the box
default (0) a pod's processes run as `cri-containerd.apparmor.d (enforce)` and can signal each other;
after setting the value back to 1 on the same VM, the label becomes
`cri-containerd.apparmor.d//&unconfined (enforce)` and the same `kill` fails with Permission denied.

### Fixed

- Ubuntu boxes: `04-k8s-prereq.sh` sets `kernel.apparmor_restrict_unprivileged_unconfined = 0`
  in `/etc/sysctl.d/20-apparmor.conf` on kernels that have the knob. Ubuntu 26.04's apparmor
  package turns it on, which makes runc container labels stack as `<profile>//&unconfined` and
  denies signals between processes in the same container (PostgreSQL: `could not signal for
  checkpoint: Permission denied`). Reproduced on 0.3.1 and 0.3.5, so it is not a 0.3.5 regression.
  Existing 0.3.5 nodes need the same file and a reboot. `k8s-node-preflight` reports the value as
  `sysctl_kernel_apparmor_restrict_unprivileged_unconfined` (FAIL when not 0). mistakes-log #34.
- `tools/release/setup-scan-vm.sh` now runs under macOS's default bash 3.2 (the guest script is
  read with `read -d ''` instead of a heredoc inside `"$(...)"`).
- Provisioning scripts under `packer/scripts/` are committed as executable.

### Security

- The fix turns off one Ubuntu hardening layer: unprivileged processes that are unconfined may
  again change to any profile without it being turned into a stack. AppArmor itself stays enabled
  (`apparmor` check PASS), container profiles are still enforced, and the related
  `kernel.apparmor_restrict_unprivileged_userns` setting is unchanged.

## [0.3.5] - 2026-11-23

Security rebuild of all boxes: Ubuntu (0.3.5), Rocky 9 (0.1.4, now Rocky Linux 9.9) and NixOS
(0.2.4). The daily Box CVE scan failed every day from 2026-11-17 to 2026-11-22 (issue
[#125](https://github.com/dasomel/kube-ready-box/issues/125), last run
[45000613720](https://github.com/dasomel/kube-ready-box/actions/runs/45000613720)) because distro patches shipped after 0.3.4. All 11
archives are assets of `v0.3.5`; NixOS 0.2.3 stays an asset of `v0.3.4` and Rocky 0.1.3 of
`v0.3.3`. No source change was needed for Ubuntu or Rocky: the build's `apt-get full-upgrade` and
`dnf -y update` picked the fixes up (the Rocky build still installs from the pinned 9.8 ISO and
updates it to 9.9). Source revision: `c4ee427`. Security response history:
`docs/security-response.md`.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.5 | vmware_desktop | arm64 | 6.8.0-151-generic | 1.40 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.5 | vmware_desktop | arm64 | 6.8.0-151-generic | 1.55 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.5 | vmware_desktop | arm64 | 7.0.0-44-generic | 1.74 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.5 | vmware_desktop | arm64 | 7.0.0-44-generic | 1.96 GiB |
| `dasomel/rocky-9-ext4` | 0.1.4 | vmware_desktop | arm64 | 5.14.0-741.24.1.el9_9.aarch64 | 1.82 GiB |
| `dasomel/rocky-9-xfs` | 0.1.4 | vmware_desktop | arm64 | 5.14.0-741.24.1.el9_9.aarch64 | 1.96 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.5 | virtualbox | amd64 | 6.8.0-151-generic | 1.58 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.5 | virtualbox | amd64 | 6.8.0-151-generic | 1.65 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.5 | virtualbox | amd64 | 7.0.0-44-generic | 1.69 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.5 | virtualbox | amd64 | 7.0.0-44-generic | 1.91 GiB |
| `dasomel/nixos-kube-ready` | 0.2.4 | libvirt | arm64 | 6.18.64 | 0.97 GiB |

Kernels moved on all three families (Ubuntu 24.04 `6.8.0-151-generic`, 26.04
`7.0.0-44-generic`, Rocky `5.14.0-741.24.1.el9_9.aarch64`, NixOS `6.18.64`). Every Ubuntu and Rocky
candidate box was gated with `tools/release/verify-candidate.sh` (#127): a Trivy 0.76.0 scan through
`tools/box-cve-scan.sh` (OS packages and standalone binaries, `yq` present in the binaries scanned)
with status PASS, **0 fixable OS-package CVEs**, plus one fixable MEDIUM finding in
`usr/local/bin/yq`: Go standard-library CVE-2026-97054 (see Security). For the `vmware_desktop`
arm64 boxes the gate also booted the box on VMware Fusion, ran `vagrant reload` and the shared guest
check (`test-vm/guest-check.sh`), then `verify_box.sh --rfp-profile` with failures=0 (Ubuntu) or the
Rocky preflight with status PASS (Rocky); the Ubuntu guests showed 0 pending `-security` packages.
The 24.04 ext4 arm64 build needed one retry (Packer "Script disconnected unexpectedly", [mistakes
log #26](docs/mistakes-log.md)) and the 26.04 xfs arm64 build needed retries
(a guest DNS failure during `apt`, then an installer stall; the third build passed unchanged). The `virtualbox` amd64 boxes were built and boot-tested by
`.github/workflows/build-amd64.yml`: 24.04 in run
[45026321990](https://github.com/dasomel/kube-ready-box/actions/runs/45026321990) and 26.04 in run
[45026324686](https://github.com/dasomel/kube-ready-box/actions/runs/45026324686), both on the first attempt. NixOS 0.2.4 was
boot-verified with `vagrant-qemu` (0 failed units, `containerd` active); its `nixos/preflight.sh`
result is unchanged from the 0.2.x baseline (`containerd_systemdcgroup` FAIL, `runtime_runc`
UNKNOWN, `time_sync` UNKNOWN). NixOS is not scannable by Trivy, so its scan status is UNKNOWN, not
PASS. NixOS sha256 `bf2c3eec5b85b16bdac984b36ba779ede76a0c1bb8030efc3b187f947298dce9`. Exact
archives, checksums and validation scope: [release evidence](docs/releases/v0.3.5-evidence.json).

### Added

- Release rebuild tooling `tools/release/` (including `verify-candidate.sh`) and the shared
  `test-vm/guest-check.sh` guest check (#127).

### Security

- **Ubuntu 0.3.4 -> 0.3.5 (kernels, up to CRITICAL/HIGH)**: 24.04 `linux` `6.8.0-149.149` ->
  `6.8.0-151.151` (Trivy counted 592 fixable kernel CVEs, including CRITICAL and HIGH); 26.04
  `linux` `7.0.0-43.43` -> `7.0.0-44.44` (139 fixable kernel CVEs, HIGH and below). Both also pick
  up MEDIUM fixes in `gstreamer1.0` (`libgstreamer1.0-0`), `python3-jwt` and `sos`/`sosreport`.
- **Rocky 9 0.1.3 -> 0.1.4 (Rocky Linux 9.9)**: Rocky Linux 9.9 went GA on 2026-11-16, after v0.3.4
  had found no rebuild needed. The shipped 0.1.3 (9.8) had fixable CVEs in 73 source packages,
  among them the kernel (`5.14.0-687.66.1.el9_8` -> `5.14.0-741.x.el9_9`, 39 HIGH and 29 MEDIUM
  CVE ids), `krb5-libs` (19 HIGH), `libxml2` (8 HIGH), `expat` (4 HIGH), `jq` (HIGH), `openssl`
  `3.5.8-2` -> `3.5.9-1`, `glibc` `2.34-284` -> `2.34-290` and `openssh` `9.9p1-13` ->
  `9.9p1-16`. The 0.1.4 box read in the booted guest: kernel `5.14.0-741.24.1.el9_9.aarch64`, glibc
  `2.34-290.el9_9`, openssl `3.5.9-1.el9_9`, openssh-server `9.9p1-16.el9_9.rocky.0.1`.
- **NixOS 0.2.3 -> 0.2.4 (kernel 6.18.63 -> 6.18.64, [PR #126](https://github.com/dasomel/kube-ready-box/pull/126))**: the `nixpkgs`
  pin moved from `nixos-26.05` `f1e5c35` (2026-11-13) to `94c3211b0ee8` (2026-11-21). Measured in
  the booted 0.2.3 and 0.2.4 guests: kernel 6.18.63 -> 6.18.64 and OpenSSH 10.6p1 -> 10.6p2;
  OpenSSL 3.6.5, glibc 2.42, containerd 2.3.3 and systemd 260.5 are unchanged.
- **Still open: `yq` v4.54.3 (Go 1.27.3) carries Go standard-library CVE-2026-97054** (`net/http`
  server `MaxBytesReader` issue; fixed in Go 1.27.4 / 1.26.11; Trivy now rates it MEDIUM, it was
  `UNKNOWN` on 2026-11-16). Upstream `yq` has no release built with a fixed Go yet (v4.54.3 is
  still the latest, checked 2026-11-22), so every Ubuntu 0.3.5 and Rocky 0.1.4 candidate scan
  reports one fixable MEDIUM finding for `usr/local/bin/yq`. No scan exception was added; see
  `docs/build-inputs.md`.

## [0.3.4] - 2026-11-16

Security rebuild of the Ubuntu boxes (0.3.4) and a NixOS kernel refresh (0.2.3), from a security
patch check on 2026-11-15. The daily Box CVE scan (runs
[43691689899](https://github.com/dasomel/kube-ready-box/actions/runs/43691689899) and
[43730130227](https://github.com/dasomel/kube-ready-box/actions/runs/43730130227)) was PASS (no
fixable HIGH/CRITICAL) but listed fixable MEDIUM CVEs in all eight shipped Ubuntu 0.3.3 boxes. No
source change was needed for Ubuntu: the build's `apt-get full-upgrade` picked the fixes up. Source
revision: `46418bd` (main). The NixOS box 0.2.3 is shipped as an asset of `v0.3.4`; NixOS 0.2.2 stays
an asset of `v0.3.0`. Rocky 9 (0.1.3) is not part of this release. Security response history:
`docs/security-response.md`.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.4 | vmware_desktop | arm64 | 6.8.0-149-generic | 1.40 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.4 | vmware_desktop | arm64 | 6.8.0-149-generic | 1.56 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.4 | vmware_desktop | arm64 | 7.0.0-43-generic | 1.76 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.4 | vmware_desktop | arm64 | 7.0.0-43-generic | 1.98 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.4 | virtualbox | amd64 | 6.8.0-149-generic | 1.58 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.4 | virtualbox | amd64 | 6.8.0-149-generic | 1.66 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.4 | virtualbox | amd64 | 7.0.0-43-generic | 1.71 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.4 | virtualbox | amd64 | 7.0.0-43-generic | 1.91 GiB |
| `dasomel/nixos-kube-ready` | 0.2.3 | libvirt | arm64 | 6.18.63 | 0.97 GiB |

Kernels are unchanged on Ubuntu (24.04 `6.8.0-149-generic`, 26.04 `7.0.0-43-generic`). Every Ubuntu
candidate box was scanned before release with `tools/box-cve-scan.sh` (Trivy 0.76.0, OS packages and
standalone binaries, `yq` present in the binaries scanned): status PASS, **0 fixable OS-package
CVEs**, plus one fixable finding of unassigned severity (`UNKNOWN`) in `usr/local/bin/yq`: Go
standard-library CVE-2026-97054 (see Security). The `vmware_desktop` arm64 boxes were built locally
and boot-verified on VMware Fusion (guest checks, `vagrant reload`, `verify_box.sh --rfp-profile`
with failures=0; `apt list --upgradable` showed 0 pending `-security` packages in the guest), and
each passed on its first verification attempt. The 24.04 xfs arm64 build needed one retry (Packer
"Script disconnected unexpectedly", [mistakes log #26](docs/mistakes-log.md)). The `virtualbox`
amd64 boxes were built and boot-tested by `.github/workflows/build-amd64.yml`: 24.04 ext4 in run
[43730381609](https://github.com/dasomel/kube-ready-box/actions/runs/43730381609), 24.04 xfs in run
[43740011744](https://github.com/dasomel/kube-ready-box/actions/runs/43740011744) (the xfs job of
43730381609 timed out waiting for SSH in the installer and was re-dispatched unchanged), and 26.04
ext4 and xfs in run [43730384318](https://github.com/dasomel/kube-ready-box/actions/runs/43730384318).
NixOS 0.2.3 was boot-verified with `vagrant-qemu` (0 failed units, `containerd` active); its
`nixos/preflight.sh` result is unchanged from the 0.2.x baseline (`containerd_systemdcgroup` FAIL,
`runtime_runc` UNKNOWN, `time_sync` UNKNOWN). NixOS is not scannable by Trivy, so its scan status is
UNKNOWN, not PASS. Exact archives, checksums and validation scope:
[release evidence](docs/releases/v0.3.4-evidence.json).

### Security

- **Ubuntu 0.3.3 -> 0.3.4 (glibc and perl, MEDIUM)**: all eight shipped 0.3.3 boxes carried fixable
  glibc CVE-2026-18374, CVE-2026-84243, CVE-2026-8674, CVE-2026-86805, CVE-2026-95818 and
  CVE-2026-97399 (24.04 `2.39-0ubuntu8.9` -> `2.39-0ubuntu8.12`, 26.04 `2.43-2ubuntu2.4` ->
  `2.43-2ubuntu2.7`) and perl CVE-2026-82560 (24.04 `5.38.2-3.2ubuntu0.6` -> `5.38.2-3.2ubuntu0.7`,
  26.04 `5.40.1-7ubuntu0.3` -> `5.40.1-7ubuntu0.4`).
- **NixOS 0.2.2 -> 0.2.3 (kernel 6.18.60 -> 6.18.63, [PR #123](https://github.com/dasomel/kube-ready-box/pull/123))**:
  the `nixpkgs` pin moved from `nixos-26.05` `fa13731` (2026-10-31) to `f1e5c356f35d` (2026-11-13).
  Only the kernel changed (stable fixes 6.18.61 to 6.18.63, not mapped to CVE IDs); OpenSSH 10.6p1,
  OpenSSL 3.6.5, glibc 2.42, containerd 2.3.3, runc 1.4.3 and systemd 260.5 are identical.
  CVE-2026-98432 (fix e3f33b0a1d89) was already in 6.18.56, so it is not newly fixed here.
- **Rocky 9 0.1.3 not rebuilt**: a candidate 0.1.4 was compared with the shipped 0.1.3 package set
  (`rpm -qa`, 516 packages each). The only difference is `gcc-toolset-15` (4 packages)
  `15.2.1-7.1` -> `15.2.1-7.2`, a compiler bug fix (RHEL-191953) with no security fix, and Trivy
  shows 0 fixable OS-package CVEs on 0.1.3, so 0.1.4 was not published.
- **Still open: `yq` v4.54.3 (Go 1.27.3) carries Go standard-library CVE-2026-97054** (`net/http`
  server `MaxBytesReader` issue; fixed in Go 1.27.4 / 1.26.11; severity not yet assigned, `UNKNOWN`
  in Trivy). Upstream `yq` has no release built with a fixed Go yet (v4.54.3 is the latest), so every
  Ubuntu 0.3.4 candidate scan reports one fixable `UNKNOWN` finding for `usr/local/bin/yq`. The same
  applies to Rocky 0.1.3. No scan exception was added; see `docs/build-inputs.md`.

### Fixed

- The verifier release job selects its GitHub repository explicitly, so publishing assembled binaries works without a Git checkout.
  The v0.3.2 tag publication failure was recovered from checksum-verified CI artifacts; see [recovery evidence](docs/releases/v0.3.2-verifier-recovery.json).

### Added

- Image identity evidence reports cloud-init residue as `WARN` (#114).
- Node diagnostic profile limits, unreadable collectors and empty measurements have explicit validation and `UNKNOWN` handling; boundary tests were added (#115).
- Rocky preflight fixture tests, chrony threshold boundary tests and a release-to-release SBOM package/license diff tool were added (#116, #117, #119).
- The Lima/qcow2 variant design decision is documented; the variant is not implemented (#118).

### Changed

- Containerd `SystemdCgroup` lookup in the shell attestor and Rust verifier is scoped to `/etc/containerd` (#120).

## [0.3.3] - 2026-11-10

Security rebuild of the Ubuntu (0.3.3) and Rocky 9 (0.1.3) boxes with `yq` v4.54.3, triggered by the
daily Box CVE scan, which opened [issue #112](https://github.com/dasomel/kube-ready-box/issues/112) on 2026-11-10 after
[PR #109](https://github.com/dasomel/kube-ready-box/pull/109) added standalone-binary scanning. All ten shipped v0.3.2 boxes carried `yq`
v4.54.1 (Go 1.27.1, golang.org/x/net v0.59.0). Source revision: `8425109` (main). NixOS (0.2.2) is
unchanged and stays an asset of the `v0.3.0` release. Security response history:
`docs/security-response.md`.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.3 | vmware_desktop | arm64 | 6.8.0-149-generic | 1.45 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.3 | vmware_desktop | arm64 | 6.8.0-149-generic | 1.55 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.3 | vmware_desktop | arm64 | 7.0.0-43-generic | 1.76 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.3 | vmware_desktop | arm64 | 7.0.0-43-generic | 1.97 GiB |
| `dasomel/rocky-9-ext4` | 0.1.3 | vmware_desktop | arm64 | 5.14.0-687.66.1.el9_8.aarch64 | 1.77 GiB |
| `dasomel/rocky-9-xfs` | 0.1.3 | vmware_desktop | arm64 | 5.14.0-687.66.1.el9_8.aarch64 | 1.92 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.3 | virtualbox | amd64 | 6.8.0-149-generic | 1.61 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.3 | virtualbox | amd64 | 6.8.0-149-generic | 1.65 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.3 | virtualbox | amd64 | 7.0.0-43-generic | 1.71 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.3 | virtualbox | amd64 | 7.0.0-43-generic | 1.93 GiB |

Kernels are unchanged from 0.3.2 / 0.1.2; only `yq` changed in the image. Every candidate box was
scanned before release with `tools/box-cve-scan.sh` (Trivy 0.76.0, OS packages and standalone
binaries, `yq` present in the binaries scanned): **0 fixable CVEs** in each image. The `vmware_desktop`
arm64 boxes were built locally and boot-verified on VMware Fusion (guest checks, `vagrant reload`,
`verify_box.sh` with failures=0; Rocky preflight). The `virtualbox` amd64 boxes were built and
boot-tested by `.github/workflows/build-amd64.yml` (runs
[42712177335](https://github.com/dasomel/kube-ready-box/actions/runs/42712177335) for 24.04 and
[42712188486](https://github.com/dasomel/kube-ready-box/actions/runs/42712188486) for 26.04). The two Ubuntu XFS arm64 boxes needed
retries because of a host-side Vagrant net-ssh EPIPE during the SSH version exchange under host load
(guest diagnostics: boot 4.4 s, sshd listening at 4.3 s, 0 failed units), and the 26.04 ext4 arm64
box needed one build retry. Exact archives, source revisions and validation scope:
[release evidence](docs/releases/v0.3.3-evidence.json).

### Security

- **`yq` v4.54.1 -> v4.54.3 (Go 1.27.3, golang.org/x/net v0.62.0, #112)**: all ten shipped v0.3.2
  boxes carried HIGH CVE-2026-78661, CVE-2026-78667 and CVE-2026-78669, plus the previously accepted
  CVE-2026-78660, CVE-2026-97031 and CVE-2026-111943, in the standalone `yq` binary
  ([PR #111](https://github.com/dasomel/kube-ready-box/pull/111) bumped it and dropped the exceptions). Rebuilt with 0 fixable CVEs.

### Changed

- Guest release downloads fall back to the GitHub API when the direct download fails, and the build egress allowlist includes `api.github.com` and `release-assets.githubusercontent.com` (#102).
- Readiness checks report storage growroot evidence (#104), SELinux seclabel (#106), certificate clock sanity (#107) and CNI MTU / kube-proxy state (#110); tests added in #108.

## [0.3.2] - 2026-11-08

Security rebuild of the Ubuntu (0.3.2) and Rocky 9 (0.1.2) boxes using the recorded source revisions with unchanged pinned executable inputs, triggered by the daily Box CVE scan ([PR #98](https://github.com/dasomel/kube-ready-box/pull/98)),
which opened [issue #100](https://github.com/dasomel/kube-ready-box/issues/100) on 2026-11-08. Also
ships the `license-info.sh` catalog-URL fix from [PR #94](https://github.com/dasomel/kube-ready-box/pull/94)
below. NixOS (0.2.2) is unchanged and stays an asset of the `v0.3.0` release. Security response
history: `docs/security-response.md`.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.2 | vmware_desktop | arm64 | 6.8.0-149-generic | 1.58 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.2 | vmware_desktop | arm64 | 6.8.0-149-generic | 1.56 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.2 | vmware_desktop | arm64 | 7.0.0-43-generic | 1.75 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.2 | vmware_desktop | arm64 | 7.0.0-43-generic | 1.96 GiB |
| `dasomel/rocky-9-ext4` | 0.1.2 | vmware_desktop | arm64 | 5.14.0-687.66.1.el9_8.aarch64 | 1.77 GiB |
| `dasomel/rocky-9-xfs` | 0.1.2 | vmware_desktop | arm64 | 5.14.0-687.66.1.el9_8.aarch64 | 1.92 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.2 | virtualbox | amd64 | 6.8.0-149-generic | 1.57 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.2 | virtualbox | amd64 | 6.8.0-149-generic | 1.66 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.2 | virtualbox | amd64 | 7.0.0-43-generic | 1.71 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.2 | virtualbox | amd64 | 7.0.0-43-generic | 1.91 GiB |

Same build and boot-verification sources as 0.3.1: the `vmware_desktop` arm64 boxes were built
locally and boot-verified on VMware Fusion (Apple Silicon), and the `virtualbox` amd64 boxes were
built and boot-tested by `.github/workflows/build-amd64.yml` on GitHub's x86 runners with
VirtualBox. Every candidate box was scanned locally with Trivy before release: **0 fixable CVEs**
in each image. Exact archives, source revisions and validation scope: [release evidence](docs/releases/v0.3.2-evidence.json).

### Security

- **Ubuntu 0.3.1 -> 0.3.2 (`apt` CVE-2026-109518 and distro errata, #100)**: all eight shipped
  Ubuntu 0.3.1 boxes (24.04 and 26.04 × ext4/xfs × `vmware_desktop` arm64 + `virtualbox` amd64)
  carried HIGH CVE-2026-109518 in the `apt` package family (fixed in `2.8.4ubuntu0.1` on 24.04 and `3.2.1ubuntu0.1` on
  26.04) plus 21 MEDIUM (24.04) / 22 MEDIUM (26.04) fixable findings. Rebuilt with 0 fixable CVEs
  (24.04 kernel `6.8.0-149-generic`, 26.04 kernel `7.0.0-43-generic`). The fixable-only scan does not establish the status of upstream-unfixed CVEs, including CVE-2026-98432.
- **Rocky 9 0.1.1 -> 0.1.2 (kernel errata including CVE-2026-98432, #100)**: the shipped Rocky 0.1.1
  boxes (`ext4` and `xfs`, `vmware_desktop` arm64) carried 198 HIGH fixable package/CVE findings from kernel
  errata (fixed in `5.14.0-687.64.1` / `5.14.0-687.66.1`), including CVE-2026-98432, which was
  previously open-upstream for Rocky. Rebuilt with kernel `5.14.0-687.66.1.el9_8.aarch64` and 0 fixable CVEs.

### Added

- Daily Box CVE scan and automatic security issue sync (`.github/workflows/box-cve-scan.yml`,
  `tools/box-cve-report.py`, `tools/tests/box-cve-report-test.sh`, #98): the scan now runs daily
  and keeps one `security` issue in sync, opening or updating it on FAIL, UNKNOWN or a missing
  summary and closing it only when every box scans PASS.

### Removed

- The `Publish to Vagrant Cloud` jobs and their `publish`/`version` dispatch inputs in
  `build-amd64.yml` and `build-arm64.yml`. Vagrant Cloud (HCP Vagrant) is shut down; boxes ship as
  GitHub Release assets plus the Pages catalog.

### Fixed

- Release downloads now reject HTTP errors and retry the pinned dool download. Packer/CI downloads can recover through the official GitHub API while retaining checksum verification (#101).
- The box info shown at login (`/etc/vagrant-box/info.txt`, NixOS motd) pointed at the retired
  Vagrant Cloud page (`app.vagrantup.com/dasomel/boxes/...`). It now points at the GitHub Pages
  catalog (`https://dasomel.github.io/kube-ready-box/boxes/<name>.json`). `license-info.sh` also
  names the box after its catalog: root filesystem suffix (`ubuntu-24.04-ext4`) and Rocky major
  version only (`rocky-9-xfs`) (#94, c630456). Shipped in Ubuntu 0.3.2 and Rocky 0.1.2; NixOS 0.2.2
  keeps the old URL until its next build.

## [0.3.1] - 2026-11-02

Ubuntu-only rebuild that ships the two cleanup fixes below. Rocky (0.1.1) and NixOS (0.2.2) are
unchanged and stay assets of the `v0.3.0` release.

| Box | Version | Provider | Arch | Kernel | Size |
|---|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.1 | vmware_desktop | arm64 | 6.8.0-147-generic | 1.46 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.1 | vmware_desktop | arm64 | 6.8.0-147-generic | 1.56 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.1 | vmware_desktop | arm64 | 7.0.0-42-generic | 1.75 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.1 | vmware_desktop | arm64 | 7.0.0-42-generic | 1.97 GiB |
| `dasomel/ubuntu-24.04-ext4` | 0.3.1 | virtualbox | amd64 | 6.8.0-147-generic | 1.59 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.1 | virtualbox | amd64 | 6.8.0-147-generic | 1.68 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.1 | virtualbox | amd64 | 7.0.0-42-generic | 1.70 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.1 | virtualbox | amd64 | 7.0.0-42-generic | 1.87 GiB |

The arm64 boxes were boot-verified on VMware Fusion (Apple Silicon). The amd64 boxes were added to
the same release on 2026-11-03: built from the same provisioning scripts by
`.github/workflows/build-amd64.yml` on GitHub's x86 runners (packages may be a day newer) and
boot-verified there with VirtualBox. Both sets passed the same checks: `/proc/cmdline` and the GRUB
config carry no installer arguments, `/lib/modules` holds only the running kernel, no `rc` kernel
packages, growroot PASS, no swap, cloud-init disabled, clean after `vagrant reload`,
`test-vm/verify_box.sh` failures=0. There is no VMware amd64 box (the runners cannot run VMware) and
no VirtualBox arm64 box.

### Added
- Weekly box CVE scan (`.github/workflows/box-cve-scan.yml`, `tools/box-cve-scan.sh`,
  `tools/box-pkgdb-extract.sh`): downloads each shipped box through its Pages catalog, verifies the
  SHA-256, extracts the dpkg/rpm database read-only and runs Trivy 0.76.0 (fixable CVEs only).
  CRITICAL/HIGH fail the run (rebuild trigger); no OS packages detected, a checksum mismatch or an
  unreadable disk is UNKNOWN, never PASS. NixOS is reported UNKNOWN (no dpkg/rpm database).
  Tests: `tools/tests/box-cve-scan-test.sh`. `PROVIDER`/`ARCH` pick a provider inside the latest
  version (a missing one is UNKNOWN, never a fallback); the weekly matrix scans the Ubuntu
  `virtualbox` amd64 boxes as well.
- `build-amd64.yml` boots each VirtualBox amd64 box on the runner that built it (Vagrant +
  VirtualBox, the checks above plus `test-vm/verify_box.sh`) and uploads the artifact only if it
  passes.

### Fixed
- Ubuntu cleanup (`99-cleanup.sh`) purges kernel packages left in `rc` state by the upgrade and
  removes `/lib/modules/<ver>` directories with no installed `linux-modules-<ver>`. The 0.3.0
  Ubuntu 26.04 boxes still carry the installer kernel's 7.0.0-14 leftovers (3 `rc` packages and an
  8.6 MB depmod index); no CVE impact. Verified by running the block in a chroot of the shipped
  26.04 image: leftovers gone, 7.0.0-42 image, `/boot` symlinks and GRUB entries intact.
- Ubuntu boxes no longer boot with the installer's kernel arguments. subiquity copied
  `autoinstall ds=nocloud-net;s=http://<packer-host>:<port>/ ---` into `GRUB_CMDLINE_LINUX_DEFAULT`, so
  0.3.0 and earlier boot with them; cloud-init is disabled in the boxes, but enabling it would make
  the VM fetch user-data from the build host address. `99-cleanup.sh` strips those tokens (keeping
  `console=`, `rootflags=prjquota`, `crashkernel=`), runs `update-grub` and fails the build if any
  remain. Rocky boxes were checked and are not affected.

## [0.3.0] - 2026-11-01

> **Version line reset.** The Ubuntu boxes follow Vagrant Cloud 1.1.0 with 0.3.0, continuing the
> 0.2.x line; 1.1.0 was only ever a Vagrant Cloud upload (no GitHub Release assets) and is deleted
> with Vagrant Cloud on 2026-12-31. Vagrant ranks 1.1.0 above 0.3.0, so anyone who has 1.1.0 must
> run `vagrant box remove dasomel/<box> --box-version 1.1.0` once. This release briefly existed as
> GitHub Release v1.2.0 on the same day and was renamed; the box files are byte-identical.
> Rocky (0.1.1) and NixOS (0.2.2) keep their own version lines.

Security rebuild of every box this host can build and verify, plus a new distribution path:
HCP Vagrant (Vagrant Cloud) stopped accepting new boxes and versions on 2026-10-01 and deletes all
hosted boxes on 2026-12-31, so 0.3.0 ships as GitHub Release assets with a Vagrant catalog on GitHub
Pages (`config.vm.box_url = "https://dasomel.github.io/kube-ready-box/boxes/<box>.json"`, see
`docs/box-distribution.md`). Security response history: `docs/security-response.md`.

| Box (arm64) | Version | Provider | Kernel | Box size |
|---|---|---|---|---|
| `dasomel/ubuntu-24.04-ext4` | 0.3.0 | vmware_desktop | 6.8.0-147-generic | 1.45 GiB |
| `dasomel/ubuntu-24.04-xfs` | 0.3.0 | vmware_desktop | 6.8.0-147-generic | 1.58 GiB |
| `dasomel/ubuntu-26.04-ext4` | 0.3.0 | vmware_desktop | 7.0.0-42-generic | 1.84 GiB |
| `dasomel/ubuntu-26.04-xfs` | 0.3.0 | vmware_desktop | 7.0.0-42-generic | 1.97 GiB |
| `dasomel/rocky-9-ext4` | 0.1.1 | vmware_desktop | 5.14.0-687.61.1.el9_8 | 1.77 GiB |
| `dasomel/rocky-9-xfs` | 0.1.1 (first release) | vmware_desktop | 5.14.0-687.61.1.el9_8 | 1.93 GiB |
| `dasomel/nixos-kube-ready` | 0.2.2 | libvirt | 6.18.60 | 0.97 GiB |

Every Ubuntu/Rocky box was built from 1d3abd3 or later (the Ubuntu images built before 549239d
lack only an ordering line that names Rocky-only `sshd-keygen@` units, a no-op on Ubuntu), boot-verified on VMware Fusion (NixOS on
QEMU/hvf) and scanned with trivy against its package database: **0 CVEs with a fixed version
available** in each image. VirtualBox and amd64 boxes are not part of 0.3.0 (VirtualBox SSH cannot
be verified on the build host; amd64 cannot be built on it).

### Breaking / action required
- **Root grows on first boot (D5).** The image ships a 16 GiB root LV; `kube-ready-growroot.service`
  grows partition, PV, LV and filesystem to the whole 1,000,000 MB virtual disk (~975 GiB) on first
  boot, records `/etc/vagrant-box/growroot.json` (`UNKNOWN` on failure, retried next boot) and removes
  itself. Anything that clones or inspects the disk before first boot sees 16 GiB. (1d3abd3)
- **No `/swap.img`.** Ubuntu's unused 3.8 GiB installer swap file is deleted at build time; swap
  stays off, as Kubernetes requires.
- **Distribution moved off Vagrant Cloud.** `upload-boxes.sh`, `nixos/upload-nixos.sh`,
  `packer/scripts/upload-all.sh` and the CI "Publish to Vagrant Cloud" steps can no longer publish
  new versions. Existing Vagrant Cloud versions (Ubuntu 1.1.0, Rocky 0.1.0, NixOS 0.2.0) remain
  downloadable only until 2026-12-31 and receive no fixes.
- **Release promotion is strict** (#83, 243ddb8): security/license evidence must be exactly `PASS`
  (`UNKNOWN` only with `ALLOW_UNKNOWN_EVIDENCE=1`), every `SHA256SUMS` entry must exist and hash
  correctly under `ARTIFACT_DIR` (set it to `packer/dist` for real releases), and paths may not
  escape it.
- **Verifier CLI rejects unknown flags** (#83, 7c69e74): typos such as `--strict-runtme` or
  `--require-sandbox=gvisr` now exit 2 instead of silently weakening the gate.
- **Evidence semantics** (#83): `node-readiness-drift` exits 2 when no fresh report is produced;
  `airgap-bundle verify` rejects bundles with missing debs, a wrong ISO hash or unlisted files;
  `GVISOR_RELEASE` overrides need `GVISOR_SHA256`. Disabled AppArmor or permissive/disabled SELinux
  is `FAIL` (D4, below).

### Security
- **gVisor 20260817.0 -> 20261026.0** (`packer/scripts/10-sandbox-runtime.sh`): fixes CVE-2026-95702
  and rebuilds with Go 1.27.3 (CVE-2026-78660, CVE-2026-97031, CVE-2026-111943). Upstream now ships
  `gvisor-<arch>.tar.bz2`; the script verifies a pinned SHA-256 and installs `runsc`, the shim and the
  `gvisor-bin/` sidecars, without which `runsc` cannot create a sandbox (`sidecar "gvisor_sentry" not
  usable`). `GVISOR_RELEASE` overrides now require `GVISOR_SHA256`.
- **yq v4.44.3 -> v4.54.1** (Go 1.22.5 -> 1.27.1). Remaining Go CVEs and the unfixed `dool` 1.3.8 CVEs
  are recorded as exceptions in `docs/build-inputs.md`.
- **Rocky 9: ship only the patched kernel.** The box kept the installer kernel (5.14.0-687.10.1,
  399 CVEs per trivy) beside the updated one because the build never reboots;
  `09-kernel-prune-rocky.sh` now removes it before the SBOM is generated.
- **CI:** `hashicorp/setup-packer@main` in the build workflows pinned to the v3.4.0 commit.
- **NixOS box 0.2.2: kernel 6.18.57 -> 6.18.60, OpenSSH 10.5p1 -> 10.6p1.** 0.2.2 builds from
  `nixos-26.05` rev `fa137313...` (2026-10-31), pinned in `nixos/flake.lock` and in the `NIX_PATH`
  of the documented Docker build. OpenSSH 10.6p1 fixes CVE-2026-106552 and CVE-2026-106583
  (nixpkgs cherry-pick: https://github.com/NixOS/nixpkgs/commit/fd7929af1c84418e19ef7479f10f069b280241ad).
  Evaluated closure versions: `boot.kernelPackages.kernel.version` = 6.18.60,
  `services.openssh.package.version` = 10.6p1 (x86_64-linux and aarch64-linux).
- **NixOS CVE-2026-98432 (IPv4 TCP use-after-free)**: already fixed upstream in 6.18.56
  (kernel.org `ChangeLog-6.18.56` carries "commit e3f33b0a1d89 upstream"), so NixOS 0.2.1 (6.18.57)
  and 0.2.2 (6.18.60) are fixed. The 0.2.0 image was built from `nixos-26.05` `714a5f8c...`, whose
  `kernels-org.json` pins 6.18.36, which predates the fix: 0.2.0 is affected.
- **NixOS box 0.2.1: OpenSSH 10.3p1 -> 10.5p1.** The 0.2.0 image was built from an older
  `nixos-26.05` revision (`714a5f8c...`) that shipped OpenSSH 10.3p1, which lacks the 10.4-10.5
  fixes. 0.2.1 builds from `nixos-26.05` rev `718f670e...` (2026-10-26) and pins that revision in
  `nixos/flake.lock`; the documented Docker build now passes it via `NIX_PATH` so the image no
  longer depends on whatever channel the `nixos/nix` image happens to carry. OpenSSH 10.6p1 is
  only in `nixos-unstable` at the time of writing and is not included.
- **Ubuntu and Rocky rebuilt with all released distro fixes.** Per trivy on the extracted package
  databases, the shipped Rocky 9 0.1.0 line carried 438 fixable CVEs (5 critical) and the unpublished
  Ubuntu 26.04 pre-release build 1,141 (2 critical); both are 0 in 0.3.0. Kernel CVE-2026-98432 has no
  Ubuntu or Rocky fix yet and remains open (see `docs/security-response.md`).
- **Supply chain** (#83, #85): the unpinned-input guard now scans every shell directory and no longer
  misses a fetch hidden after a backslash-ending comment (35a5606, 45c3ec4); `packer init` uses
  `GITHUB_TOKEN` so plugin lookups are not rate-limited.

### Added
- **Rocky 9 xfs box** (first real build): `build.sh` never passed `--fs` to Rocky builds, so every
  "xfs" Rocky build was ext4 (#86, 34a7e5c).
- **GitHub Pages box catalog**: `tools/box-catalog.py add|verify`, `site/`, `.github/workflows/pages.yml`
  and `docs/box-distribution.md`.
- **First-boot growth evidence**: `/etc/vagrant-box/growroot.json`; `07-check-tuning.sh` reports it as
  `lvm_auto_extend`.
- **Smolvm applicability matrix and contract `execution_context`** (#54 Phase A, 18e2668).
- Tests wired into `make test`/CI: release promotion, readiness drift, air-gap verify, time
  readiness, license gate `ROOT=`, unpinned-input guard, execution context, growroot (incl. a real
  loop/LVM run in CI) and the box catalog.

### Changed
- **Box size (D5)**: the root stays 16 GiB during the build, so the final zero-fill can cover it.
  The old fill wrote toward ~970 GB, which VMware Fusion backs with real host space (measured ~16 GB
  per 10 s), so it was cut off and the failure hidden by `2>/dev/null || true`. It now fills to
  ENOSPC and fails on any other error; ENOSPC is matched by message because Ubuntu 26.04's uutils
  `dd` prints `IO error: No space left on device`. xfs boxes: Ubuntu 26.04 3.12 -> 1.97 GiB, Rocky 9
  2.51 -> 1.93 GiB. Ubuntu ext4 now uses the same explicit storage layout as xfs.
- **SBOM**: `manifest.json` records the kernel the box boots (newest `/boot/vmlinuz-*`) instead of the
  build's running installer kernel, and labels the offline inventory `offline-dpkg-inventory` or
  `offline-rpm-inventory` (c2e6de3, 7a4a68c).
- **Host security evidence reclassification (#44 T-020/T-021/T-021b, D4)**: a disabled AppArmor
  or a permissive/disabled SELinux, on its native/capable host, is now `FAIL` instead of the
  previous `UNKNOWN`/`PASS` false-green. This is a **behavior change for consumers**: any host or
  CI run that was previously `PASS`/`UNKNOWN` for MAC evidence and has AppArmor disabled or
  SELinux permissive/disabled will now report `FAIL`, and this is unconditional -- there is no
  `KUBE_READY_SECURITY_PROFILE` (or other input) fallback to the old behavior. Affects the
  `apparmor`/`mac_backend`/`selinux_policy` check IDs in `security/workload-security-check.sh`,
  `mac_backend` in `storage/node-storage-readiness.sh`, `apparmor` in
  `packer/scripts/07-check-tuning.sh`, `09-k8s-node-preflight.sh`, `nixos/preflight.sh` and
  `tools/node-readiness-attest.sh`, and the Rust verifier's `apparmor` check
  (`rust/kube-ready-verifier/src/checks/security_time.rs`), which now agrees with bash on the same
  host. `kube-ready-security/v1` and `kube-ready-storage/v1` keep every existing check ID and field
  type -- this is structurally compatible and does not bump the schema version (D6). See
  `docs/evidence-contracts.md` for the full detail vocabulary and the known-consumers list, and
  revert the reclassification commit to restore the prior (less truthful) behavior if a consumer
  is not yet ready.

### Fixed
- Rocky first boot: `sshd-keygen@rsa` could fail ("Overwrite (y/n)?") racing the first-boot identity
  service for the same host key; the identity service now runs before the `sshd-keygen@` units
  (549239d).
- Release promotion, license gate, readiness drift, air-gap verify and verifier CLI gaps that let
  checks pass without verifying anything (#83: 243ddb8, a41f9e0, 5780f9d, 258535a, 7c69e74).
- gVisor 20261026.0 needs its `gvisor-bin/` sidecars; without them `runsc` cannot start a sandbox
  (caught in review, 4d579ce).

### Known issues
- VMware ARM64 builds occasionally fail with "Script disconnected unexpectedly" and pass on retry
  (`docs/mistakes-log.md` #26).
- Kernel CVE-2026-98432 is open upstream for Ubuntu 24.04/26.04 and Rocky 9.

## [Rocky-0.1.0] - 2026-08-26

`dasomel/rocky-9-ext4` 0.1.0 (VMware / arm64) 최초 배포 (#15). Rocky Linux 9 Packer
빌드 파이프라인의 첫 슬라이스 — Rocky 9 · ARM64 · VMware · ext4 조합만 포함. 실제
`vagrant up` + 게스트 내 `rocky/preflight.sh` 실행으로 `"status":"PASS"` 확인 후 배포.

### Added
- Rocky 9 Kickstart, `packer/rocky-vmware-arm64.pkr.hcl`, Rocky 전용 프로비저닝 스크립트 6종
- `generate-sbom.sh`/`license-info.sh`/`99-cleanup.sh`의 dpkg/rpm 분기 (Ubuntu 경로 무변경)
- `packer/build.sh --os=rocky` 옵션

### Not included (후속 작업)
- Rocky 10, xfs, AMD64, VirtualBox ARM64

## [1.1.0] - 2026-07-18 (virtualbox/arm64 재검증 - 2026-08-26)

`dasomel/ubuntu-26.04-ext4` virtualbox/arm64 provider를 동일 버전(1.1.0)에 재배포.
`restrict_build_egress=1`로 실제 Packer 빌드를 재검증하며 dpkg-lock 레이스 버그를
발견/수정(#30) — `00-egress-restrict.sh`가 `01-base.sh`와 동일한 cloud-init 대기
가드를 사용하도록 함. 박스 산출물 자체는 1.1.0과 기능적으로 동일.

## [NixOS-0.2.0] - 2026-09-29

`dasomel/nixos-kube-ready` 0.2.0 준비 (libvirt / arm64). **아직 Vagrant Cloud에 배포되지 않았습니다** --
업로드 전까지 배포본은 0.1.1입니다. AppArmor를 켠 이미지이며, 소비자 쪽 동작이 바뀝니다.

> **소비자 동작 변경**: 호스트 보안 증거 재분류(아래 `[Unreleased]`의 D4)로 AppArmor가 꺼진 호스트는
> 이전에 `PASS`/`UNKNOWN`이던 AppArmor 증거가 `FAIL`로 보고됩니다. 0.1.1 이미지는 AppArmor가 꺼져 있어
> 이 기준에서 `FAIL`이 되며, 0.2.0 이미지는 AppArmor를 활성화해 `PASS`합니다.

### Added
- **NixOS AppArmor enablement (#44 T-022, D5)**: the NixOS image now sets
  `security.apparmor.enable = true`, so its host evidence reports `apparmor=PASS` instead of the
  no-LSM `FAIL` introduced by the host security reclassification (`[Unreleased]`). A KVM `nixosTest`
  (`nixos/tests/apparmor.nix`, CI job `NixOS AppArmor VM Test`) proves it on pull requests touching `nixos/**`, `security/workload-security-check.sh`, or the workflow itself (and on manual dispatch): the
  enabled node passes and confines a containerd container with a deny profile; a node with
  AppArmor turned off (the rolled-back image) reports `FAIL`. Reverting the
  enablement commit returns NixOS to no-LSM, which `FAIL`s with no exception route.

### Fixed
- **Docker containers on NixOS are now confined by AppArmor (#63)**: dockerd enables AppArmor
  only when `/sbin/apparmor_parser` exists, and its `docker-default` profile needs
  `tunables/global` in `/etc/apparmor.d`; NixOS had neither, so every container ran
  `unconfined`. The image now links `/sbin/apparmor_parser` and provides `tunables/global`
  (`nixos/configuration.nix`). The NixOS VM test asserts a plain `docker run` is
  `docker-default (enforce)` and that `--security-opt apparmor=<profile>` confines and denies.
- **Docker 29 고정 (#70/#71)**: nixos-25.11의 기본 docker(28.5.2)가 insecure로 표시되어 flake 경로에서
  이미지 평가가 거부되었습니다(릴리스 빌드인 nixos-unstable은 이미 Docker 29). `nixos/configuration.nix`에서
  `pkgs.docker_29`를 고정하고 VM 테스트의 임시 고정을 제거해, 테스트가 이미지 자체의 Docker 패키지를 검증합니다.

## [NixOS-0.1.1] - 2026-08-11

`dasomel/nixos-kube-ready` 0.1.1 (libvirt / arm64) 배포. 0.1.0은 어떤 프로바이더로도 `vagrant up`이
되지 않았고, 0.1.1에서 아래 네 가지를 고쳐 macOS(vagrant-qemu)와 VMware Fusion 경로를 실제 기동
검증했습니다.

### Fixed
- **기본 공유 폴더 비활성화**: 게스트에 vboxsf/open-vm-tools가 없어 SMB로 폴백, 호스트 자격증명을 대화형으로 물어 기동이 정지하던 문제
- **`config.ssh.shell = "bash"`**: Vagrant 기본 로그인 셸 래핑에서 게스트 stdout이 전달되지 않아 SSH 키 교체 단계가 `odd number of arguments for Hash`로 죽던 문제
- **`/etc/fstab` 쓰기 가능화**: 스토어를 가리키는 읽기 전용 심볼릭 링크라 Vagrant 정리 단계가 `Read-only file system`으로 실패하던 문제 (활성화 시 최초 1회 실제 파일로 변환)
- **버전 문자열 단일화**: `boxVersion` 한 곳에서 `info.txt`/`manifest.json`/MOTD가 파생되도록 변경. 이전에는 게스트 표기가 0.1.0으로 고정

### Added
- **`nixos/package-box.sh`**: 디스크 이미지를 Vagrant 박스로 포장 (libvirt / vmware_desktop). ARM64에서 nixos-generators가 박스 포맷을 만들지 못하는 제약을 우회
- **`nixos/box-common.sh`**: 박스 파일명 규칙의 단일 출처. 빌드·포장·업로드 세 스크립트가 공유
- **`upload-nixos.sh`의 `PROVIDERS` 필터**: 검증되지 않은 프로바이더가 실수로 공개되지 않도록 배포 범위 제한

## [NixOS-0.1.0] - 2026-08-10

### Added
- **NixOS 노드 설정 (`nixos/configuration.nix`)**: 기존 Ubuntu 스크립트와 동일한 K8s 커널/sysctl 튜닝을 선언적으로 기술
- **In-Guest License & Metadata**: `/etc/vagrant-box/info.txt`, `/etc/vagrant-box/LICENSE` (MIT License), `/etc/vagrant-box/manifest.json` 내장
- **빌드/업로드 스크립트**: `nixos/build.sh`, `nixos/upload-nixos.sh`
- **SBOM 생성기**: `./nixos/build.sh sbom` — NixOS 시스템 클로저에서 SPDX 2.3 JSON 생성 (박스에 내장되지 않음)
- **CI 워크플로우**: `.github/workflows/build-nixos.yml` (수동 디스패치)

> 이 버전의 박스는 기동되지 않습니다. 0.1.1을 사용하세요. 제약과 빌드 경로는 [nixos/README.md](nixos/README.md) 참고.

## [1.1.0] - 2026-07-18

> Vagrant Cloud only. The next Ubuntu release is 0.3.0 (version line reset, see above).

### Added
- Ubuntu 26.04 LTS (Resolute Raccoon, kernel Linux 7.0) coexist support
  - Version-parameterized Packer templates (`var.ubuntu_version`, default 24.04)
  - `build.sh --version=26.04` and `UBUNTU_VERSION=26.04 ./upload-boxes.sh`
  - GitHub Actions `workflow_dispatch` `ubuntu_version` input
  - Runtime-detected SBOM and license metadata (no hardcoded version)

### Changed
- ubuntu-tuning.sh: 버전 자동 감지(/etc/os-release) + 분기 구조 추가, EEVDF(커널 6.6+)에서 sysctl→debugfs 이동된 무효 CFS 스케줄러 튜너블(kernel.sched_min/wakeup_granularity_ns) 제거
- 02-os-tuning.sh: vm.max_map_count=1048576 추가 (K8s 권장, Ubuntu 26.04 systemd 기본값과 정렬 — 낮은 값으로 기본 다운그레이드 방지)
- `packer/scripts/ubuntu2404-tuning.sh` renamed to `ubuntu-tuning.sh`
- `packer/scripts/generate-sbom.sh`: version derived from `/etc/os-release` at runtime
- `packer/scripts/license-info.sh`: all version strings derived from `/etc/os-release`
- `packer/scripts/upload-all.sh`: marked legacy, minimally parameterized via `UBUNTU_VERSION`
- `packer/scripts/01-base.sh`: unattended-upgrades 제거를 `apt-get remove` → `apt-get purge`로 변경 (logind InhibitDelayMaxSec=30 drop-in까지 완전 제거)
- `packer/scripts/01-base.sh`: needrestart 제거 추가 (Qualys 로컬 권한 상승 CVE 5건: CVE-2024-48990~48992, CVE-2024-10224, CVE-2024-11003)
- `packer/scripts/03-os-packages.sh`: K8s 에코시스템 도구에 `apparmor-utils` 추가 (K8s 공식 보안 체크리스트)
- `packer/scripts/04-k8s-prereq.sh`: CSI 스토리지 전제조건 추가 (Longhorn V1 엔진 요구사항 — `open-iscsi`, `cryptsetup`, `dmsetup`, `iscsi_tcp` 모듈 자동 로드 + `iscsid` 활성화)
- `packer/scripts/04-k8s-prereq.sh`: bpffs(`/sys/fs/bpf`) 영구 마운트 추가 (Cilium eBPF 리소스 유지용)
- `packer/scripts/01-base.sh`: systemd-timesyncd → chrony 전환 (Ubuntu 25.10+/26.04 기본 데몬 정렬, K8s/etcd 권장), 한국 NTP 서버(time.bora.net 등)를 `/etc/chrony/sources.d/kr-ntp.sources`로 이관
- `packer/scripts/03-os-packages.sh`: auditd 설치 추가 (CIS 벤치마크 대응, 기본 비활성화 — EKS/GKE/AKS 노드 이미지 관행, I/O 오버헤드 방지 설정 포함)
- `docs/k8s-post-install.md`: "노드 운영 주의사항" 섹션 추가 (unattended-upgrades/ufw/crictl/Longhorn 안내), multipath-tools/OpenEBS/chrony/auditd 안내 확장

### Fixed
- CI: pin Packer to 1.15.4 (validate.yml was 1.10.0; build workflows `PACKER_VERSION` 1.10.0 → 1.15.4)
- VMware templates: add required `network_adapter_type = "vmxnet3"` (newer packer-plugin-vmware requires it; was failing `packer validate` in CI)
- CI shellcheck: run with `--severity=warning` and add `.shellcheckrc` (disable SC1091 for runtime `/etc/os-release` sourcing)
- `plugins.pkr.hcl`: add `ubuntu_version` validation (24.04/26.04), bump `required_version` to `>= 1.10.0`
- `upload-boxes.sh`: validate `UBUNTU_VERSION` (24.04/26.04)
- Documentation (README, CLAUDE.md) updated for dual-version support

### Planned
- Additional CNI plugin examples
- Performance benchmarking results

## [0.2.3] - 2026-05-01

### Security
- Address CVE-2026-23268, CVE-2026-23269, CVE-2026-23403~23411 (Linux kernel/AppArmor:
  unprivileged AppArmor profile load/replace/remove leading to DoS, kernel memory disclosure,
  local privilege escalation, container escape)
- Address CVE-2026-23144, CVE-2026-23171, CVE-2026-23204, CVE-2025-71238
  (DAMON sysfs DoS/leak, bonding UAF, qla2xxx double-free)
- Address CVE-2025-32462, CVE-2025-32463 (sudo chroot local privilege escalation,
  KEV-listed 2025-09-29)
- Address CVE-2025-26465, CVE-2025-26466 (OpenSSH VerifyHostKeyDNS server impersonation,
  ping-handling resource exhaustion DoS)

### Changed
- `packer/scripts/01-base.sh`: switch from `apt-get upgrade` to `apt-get full-upgrade`
  so kernel security updates that pull new dependencies are actually installed
- `packer/scripts/01-base.sh`: explicit `--only-upgrade` of kernel/apparmor/sudo/openssh
  metapackages immediately after the full-upgrade pass
- `packer/plugins.pkr.hcl`: bump `box_version` default from 0.2.1 to 0.2.3
  (also fixes the long-standing 0.2.1↔0.2.2 inconsistency)

### Added
- `packer/scripts/08-security-check.sh`: build-time security audit that records
  versions of CVE-relevant packages, pending security updates, and AppArmor status
  to `/var/log/kube-ready-box-security.log`
- All four pkr.hcl templates wired to run `08-security-check.sh` after `07-check-tuning.sh`

## [0.2.2] - 2026-02-13

### Added
- `yq` (mikefarah/yq): YAML processor for Kubernetes manifest editing
  - Standalone Go binary, installed from GitHub releases
  - Auto-detects architecture (amd64/arm64)

### Changed
- Version bump from 0.2.1 to 0.2.2
- CI: Switch Vagrant Cloud auth from `VAGRANT_CLOUD_TOKEN` (short-lived JWT) to
  `HCP_CLIENT_ID`/`HCP_CLIENT_SECRET` (service principal, on-demand token generation)

### Fixed
- CI: Disable KVM kernel modules before VirtualBox build on GitHub Actions
  - `VERR_SVM_IN_USE` error resolved by unloading kvm_amd/kvm_intel modules
- CI: Vagrant Cloud publish failure due to expired HCP JWT token
  - HCP Vagrant Registry uses short-lived OAuth2 tokens (1 hour)
  - Switched to HCP service principal credentials for automatic token refresh
- Replace `dstat` with `dool` (installed from GitHub, not in Ubuntu 24.04 repos)
- Enable `universe` repository in `01-base.sh` for monitoring tools (iotop, iftop, nload, nethogs)
- AMD64 Korean mirror: GeoIP-aware fallback to default mirrors
  - `kr.archive.ubuntu.com` GeoIP redirects to `us.kr.archive.ubuntu.com` from outside Korea
  - Auto-detects `Err:` in `apt-get update` output and reverts to default mirrors
  - First `apt-get update` runs with default mirrors to ensure full universe index

### Technical Details
- Modified: `packer/scripts/01-base.sh` - Enable universe, GeoIP-aware mirror fallback
- Modified: `packer/scripts/03-os-packages.sh` - Added yq, dool from GitHub
- Modified: `.github/workflows/build-amd64.yml` - KVM disable step, HCP auth
- Modified: `.github/workflows/build-arm64.yml` - HCP auth
- CI verified: VirtualBox AMD64 ext4 (~20min) and xfs (~35min) build + publish success

## [0.2.1] - 2026-02-13

### Added
- Kubernetes ecosystem tools in `03-os-packages.sh`
  - `jq`: JSON processor for kubectl output parsing
  - `bash-completion`: Required for kubectl bash completion
  - `nfs-common`: NFS client for NFS-based PersistentVolumes
  - `sshpass`: Non-interactive SSH for cluster automation (Ansible)

### Changed
- Version bump from 0.2.0 to 0.2.1 (package enhancement)
- `build.sh` `all` command: platform-aware build (skips incompatible arch targets)
  - ARM64 platform: builds VMware ARM64 + VirtualBox ARM64, skips AMD64
  - AMD64 platform: builds VirtualBox AMD64 + VMware AMD64, skips ARM64

### Fixed
- VirtualBox ARM64 on Apple Silicon: boot_command scancode issue resolved with VirtualBox 7.2.6+
  - Previous: VirtualBox 7.2.4 and below failed to send keyboard scancodes
  - Now: VirtualBox 7.2.6 keyboard fixes enable automated builds on Apple Silicon

### Technical Details
- Modified: `packer/scripts/03-os-packages.sh` - Added "K8s ecosystem tools" section
- Modified: `packer/build.sh` - Platform-aware `all` command, re-enabled VirtualBox ARM64
- Verified: VirtualBox ARM64 build success on Apple Silicon (VirtualBox 7.2.6, 9m 39s, 2.2GB)
- No template changes required (script already referenced by all 4 pkr.hcl templates)

## [0.2.0] - 2026-02-08

### Added
- **Filesystem selection**: Choose between ext4 (default) or xfs during build
  - ext4: Mature, stable, supports online shrink, good all-around performance
  - xfs: Better for large files, parallel I/O, Kubernetes ephemeral storage quota
- New build option: `--fs` or `--filesystem` parameter
  - Example: `./build.sh vmware-arm64 --fs=xfs`
- Separate autoinstall configurations per filesystem
  - `http/autoinstall-ext4/` - ext4 (LVM layout, Ubuntu default)
  - `http/autoinstall-xfs/` - xfs (explicit storage config with EFI + LVM)
- Separate Vagrant Cloud boxes for each filesystem:
  - `dasomel/ubuntu-24.04-ext4`
  - `dasomel/ubuntu-24.04-xfs`
- Auto-detection of filesystem type in LVM auto-extend service
  - Uses `blkid` to detect ext4 vs xfs at boot time
  - Calls `resize2fs` for ext4 or `xfs_growfs` for xfs automatically
- XFS `prjquota` mount option for Kubernetes ephemeral storage quota
  - Enables `--local-storage-capacity-isolation` in kubelet
  - Applied via autoinstall late-command and disk-tuning script
- Filesystem comparison table in README

### Changed
- Box naming convention now includes filesystem type
  - New format: `ubuntu-24.04-{fs}-{provider}-{arch}.box`
  - Example: `ubuntu-24.04-xfs-vmware-arm64.box`
- AMD64 templates switched to UEFI boot mode for XFS compatibility
  - VMware AMD64: `firmware = "efi"` in vmx_data
  - VirtualBox AMD64: `--firmware efi` in vboxmanage
- Packer templates use dynamic `http_directory` based on filesystem variable
- Upload script supports multi-filesystem upload (`./upload-boxes.sh [ext4|xfs|both]`)
- GitHub Actions workflows updated with filesystem matrix (ext4/xfs)
- Validate workflow tests both ext4 and xfs for all 4 templates
- Version bump from 0.1.3 to 0.2.0 (new feature)

### Fixed
- `vmware-vmx.pkr.hcl` source_vmx default changed to `/dev/null` so `packer validate .` passes without `-only`
- XFS autoinstall uses EFI partition (fat32, flag: boot) instead of bios_grub for ARM64 compatibility
- `upload-boxes.sh` uses `tr` instead of `${var^^}` for macOS bash 3.2 compatibility
- Packer format alignment in `plugins.pkr.hcl` and `vmware-arm64.pkr.hcl`
- Shellcheck SC2002 warning in `07-check-tuning.sh` (useless cat)

### Removed
- `upgrade-amd64-box.yml` workflow (0.1.3 one-time migration, no longer needed)

### Technical Details
- Modified files:
  - `packer/plugins.pkr.hcl` - Added `filesystem` variable with validation
  - `packer/build.sh` - Added `--fs` option parsing
  - `packer/*.pkr.hcl` (4 files) - Dynamic `http_directory` and output naming
  - `packer/vmware-vmx.pkr.hcl` - Fixed source_vmx default for validation
  - `packer/scripts/05-disk-tuning.sh` - Filesystem auto-detection for resize, XFS prjquota
  - `packer/scripts/07-check-tuning.sh` - Fixed shellcheck SC2002
  - `upload-boxes.sh` - Multi-filesystem upload support
  - `.github/workflows/` - Filesystem matrix for build and validate
- New files:
  - `packer/http/autoinstall-ext4/` - ext4 autoinstall config
  - `packer/http/autoinstall-xfs/` - xfs autoinstall config (with xfsprogs)
- XFS storage config uses explicit partition layout (EFI + boot + LVM)
- All 4 templates use UEFI boot mode (EFI partition layout)
- Box sizes: ext4 ~2.2GB, xfs ~2.8GB (both thin provisioning 1TB)

## [0.1.3] - 2026-02-01

### Added
- Full disk auto-extension support at boot time
  - Automatic partition extension using growpart
  - Automatic PV (Physical Volume) extension using pvresize
  - Automatic LV and filesystem extension
  - Supports both NVMe and SATA/SCSI disks

### Changed
- Default disk size increased to 1TB (thin provisioning)
  - Actual box size remains ~2GB due to thin provisioning
  - VM disk grows dynamically as data is written
  - Eliminates need to resize disk after deployment

### Technical Details
- Modified: packer/scripts/05-disk-tuning.sh
- Added: cloud-guest-utils package for growpart
- Disk extension chain: partition → PV → LV → filesystem
- Supported disk types: /dev/sda*, /dev/nvme0n1p*

## [0.1.2] - 2026-02-01

### Added
- VirtualBox ARM64 provider support
- VMware ARM64 provider support (rebuilt with stable configuration)

### Changed
- Improved VMware Fusion build stability
  - Documented VMware Fusion restart requirement for VNC issues
  - Original 0.1.0 boot_command configuration restored for reliability

### Fixed
- VMware ARM64 build failures caused by VNC connection issues
- VirtualBox ARM64 box creation process

### Technical Details
- Providers: VMware Desktop (ARM64), VirtualBox (ARM64)
- Korean locale settings maintained from 0.1.1
- Build time: ~14 minutes per box

## [0.1.1] - 2025-01-27

### Changed
- Switch apt mirror to Korean servers for faster package downloads
  - ARM64: ports.ubuntu.com → kr.ports.ubuntu.com
  - AMD64: archive.ubuntu.com → kr.archive.ubuntu.com
  - Significantly reduces build time and package installation time
- Set default timezone to Asia/Seoul (KST, UTC+9)
- Configure Korean NTP servers for time synchronization
  - Primary: time.bora.net, time.kriss.re.kr, ntp.kornet.net
  - Fallback: ntp.ubuntu.com

### Technical Details
- Modified: packer/scripts/01-base.sh
- Auto-detection of architecture for appropriate mirror selection
- Timezone configured via timedatectl
- NTP configured via systemd-timesyncd

## [0.1.0] - 2025-01-25

### Added
- Initial release of dasomel/ubuntu-24.04 Vagrant Box
- Ubuntu 24.04 LTS base with cloud-init
- Multi-architecture support: AMD64 and ARM64
- Multi-provider support: VirtualBox 7.1+ and VMware Fusion
- Comprehensive OS-level optimizations for Kubernetes workloads:
  - Kernel parameter tuning (sysctl)
  - Resource limits configuration (ulimit, systemd)
  - Network performance optimization (TCP buffers, conntrack, NIC tuning)
  - Disk I/O optimization (scheduler, read-ahead, mount options)
  - Ubuntu 24.04 specific tuning (THP, systemd-oomd)
- Kubernetes prerequisites pre-configured:
  - Swap disabled
  - Required kernel modules (br_netfilter, overlay, etc.)
  - IP forwarding enabled
  - Bridge netfilter enabled
- Automated provisioning scripts:
  - 01-base.sh - Base system updates
  - 02-os-tuning.sh - Kernel and resource tuning
  - 03-os-packages.sh - Essential packages
  - 04-k8s-prereq.sh - Kubernetes prerequisites
  - 05-disk-tuning.sh - Disk I/O optimization
  - 06-nic-tuning.sh - Network interface tuning
  - ubuntu2404-tuning.sh - Ubuntu 24.04 specific settings
  - 07-check-tuning.sh - Verification script
  - license-info.sh - License information
  - generate-sbom.sh - SBOM generation
  - 99-cleanup.sh - Pre-packaging cleanup
- Documentation:
  - Comprehensive README with quick start guide
  - Korean README (README.ko.md)
  - Detailed usage guide (usage.md)
  - Kubernetes post-install guide (k8s-post-install.md)
  - Legal and licensing guide (legal.md)
  - Packer build guide (packer/README.md)
- License and compliance:
  - MIT License
  - NOTICE file with third-party attributions
  - In-box license information at /etc/vagrant-box/
  - SBOM (Software Bill of Materials) using trivy
- Build automation:
  - build.sh script with platform detection
  - Parallel build support for multiple boxes
  - Comprehensive error handling and logging
- Testing infrastructure:
  - Test Vagrantfiles for VirtualBox and VMware
  - Box verification scripts

### Technical Details

**Supported Platforms:**
- VirtualBox 7.1+ (AMD64, ARM64)
- VMware Fusion (AMD64, ARM64)

**Base Image:**
- Ubuntu 24.04.3 LTS (Noble Numbat)
- AMD64: ubuntu-24.04.3-live-server-amd64.iso
- ARM64: ubuntu-24.04.3-live-server-arm64.iso

**Box Specifications:**
- Default CPU: 2 cores
- Default Memory: 2048 MB
- Default Disk: 20 GB
- SSH User: vagrant/vagrant
- Network: NAT (default)

**Optimizations Applied:**
- Kernel: vm.swappiness=0, net.ipv4.ip_forward=1, fs.inotify.max_user_watches=524288
- Limits: nofile=1048576, nproc=unlimited, memlock=unlimited
- Network: TCP window sizes, conntrack table size, NIC ring buffers
- Disk: noop/none scheduler, read-ahead 512, noatime mount option
- Ubuntu 24.04: THP madvise, systemd-oomd tweaks

**NOT Included (User Installation Required):**
- Container runtime (containerd, CRI-O)
- Kubernetes components (kubeadm, kubelet, kubectl)
- CNI plugins (Cilium, Flannel, Calico)

### Known Issues

**VirtualBox ARM64 on Apple Silicon:**
- Issue: boot_command scancode failures during automated installation
- Workaround: Manual installation or use VMware provider
- Status: Tracked in VirtualBox upstream

**VMware ARM64 Compatibility:**
- Requires VMware Fusion on Apple Silicon
- VNC port must be available (5900-5999)

### Security

- No hardcoded secrets or credentials (except default vagrant user)
- SSH keys properly cleaned during build
- All logs and history cleared before packaging
- Machine ID reset for uniqueness

### Build Information

- Packer Version: 1.8+
- Built with: Packer + Shell provisioners
- Compression: Level 9 (gzip)
- Average Build Time: 15-25 minutes per box
- Average Box Size: 2.0-2.5 GB compressed

### Credits

- Built with [Packer](https://www.packer.io/) by HashiCorp
- Based on [Ubuntu](https://ubuntu.com/) by Canonical
- Optimizations inspired by Kubernetes documentation
- SBOM generated with [Trivy](https://trivy.dev/)

## [0.9.0] - 2025-01-20 (Beta)

### Added
- Beta release for internal testing
- Basic Ubuntu 24.04 setup
- Initial Kubernetes prerequisites

### Changed
- Migrated from Ubuntu 22.04 to 24.04

### Removed
- Legacy Ubuntu 22.04 support

---

## Release Notes Format

Each release follows this structure:

### Added
- New features and functionality

### Changed
- Changes to existing functionality

### Deprecated
- Features that will be removed in future releases

### Removed
- Features removed in this release

### Fixed
- Bug fixes

### Security
- Security updates and patches

---

## How to Use

To see what's new in a specific version:

```bash
# Check box version
vagrant ssh -c "cat /etc/vagrant-box/info.txt"

# View changelog
curl -s https://raw.githubusercontent.com/dasomel/kube-ready-box/main/CHANGELOG.md
```

## Upgrade Guide

### From Beta (0.9.0) to 0.1.0

1. Remove old box:
```bash
vagrant box remove dasomel/ubuntu-24.04 --box-version 0.9.0
```

2. Update Vagrantfile (no changes required for 0.1.0)

3. Pull new version:
```bash
vagrant box add dasomel/ubuntu-24.04 --version 0.1.0
```

4. Recreate VMs:
```bash
vagrant destroy -f
vagrant up
```

---

[Unreleased]: https://github.com/dasomel/kube-ready-box/compare/v0.3.8...HEAD
[0.3.8]: https://github.com/dasomel/kube-ready-box/compare/v0.3.7...v0.3.8
[0.3.7]: https://github.com/dasomel/kube-ready-box/compare/v0.3.6...v0.3.7
[0.3.6]: https://github.com/dasomel/kube-ready-box/compare/v0.3.5...v0.3.6
[0.3.5]: https://github.com/dasomel/kube-ready-box/compare/v0.3.4...v0.3.5
[0.3.4]: https://github.com/dasomel/kube-ready-box/compare/v0.3.3...v0.3.4
[0.3.3]: https://github.com/dasomel/kube-ready-box/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/dasomel/kube-ready-box/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/dasomel/kube-ready-box/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/dasomel/kube-ready-box/releases/tag/v0.3.0
[0.2.3]: https://github.com/dasomel/kube-ready-box/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/dasomel/kube-ready-box/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/dasomel/kube-ready-box/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/dasomel/kube-ready-box/compare/v0.1.3...v0.2.0
[0.1.3]: https://github.com/dasomel/kube-ready-box/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/dasomel/kube-ready-box/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/dasomel/kube-ready-box/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/dasomel/kube-ready-box/releases/tag/v0.1.0
