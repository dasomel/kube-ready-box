# Packer Build Configuration

This directory contains Packer templates to build the **dasomel/ubuntu-{24.04,26.04}-{ext4,xfs}** Vagrant boxes (AMD64 and ARM64, VirtualBox and VMware) and the **dasomel/rocky-9-{ext4,xfs}** boxes (ARM64 only). NixOS boxes are built separately by `../nixos/build.sh`.

## Directory Structure

```
packer/
├── build.sh                       # Build automation script (wraps packer init/validate/build)
├── plugins.pkr.hcl                # Required Packer version, pinned plugins, shared variables, ISO URLs/checksums
├── virtualbox-amd64.pkr.hcl       # Ubuntu VirtualBox AMD64 template
├── virtualbox-arm64.pkr.hcl       # Ubuntu VirtualBox ARM64 template (box packaged by shell-local, not the vagrant post-processor)
├── vmware-amd64.pkr.hcl           # Ubuntu VMware AMD64 template
├── vmware-arm64.pkr.hcl           # Ubuntu VMware ARM64 template
├── rocky-virtualbox-arm64.pkr.hcl # Rocky 9 VirtualBox ARM64 template
├── rocky-vmware-arm64.pkr.hcl     # Rocky 9 VMware ARM64 template
├── vmware-vmx.pkr.hcl             # Repackage an existing VMX (vmware-vmx.ubuntu-vmx); not used by build.sh
├── keys/vagrant                   # HashiCorp's public insecure Vagrant key (reference copy)
├── templates/
│   ├── ovf.tpl                    # VirtualBox ARM64 OVF template (Ubuntu)
│   ├── rocky-ovf.tpl              # VirtualBox ARM64 OVF template (Rocky)
│   ├── metadata.tpl               # Vagrant box metadata template
│   ├── vagrantfile.tpl            # Box Vagrantfile template
│   └── vagrantfile-vmware.tpl     # Box Vagrantfile template for vmware-vmx.pkr.hcl
├── http/
│   ├── autoinstall-ext4/          # Ubuntu live-server autoinstall seed (user-data, meta-data), ext4 root
│   ├── autoinstall-xfs/           # Ubuntu live-server autoinstall seed, XFS root
│   ├── rocky-9-ext4/ks.cfg        # Rocky 9 kickstart, ext4 root
│   ├── rocky-9-xfs/ks.cfg         # Rocky 9 kickstart, XFS root
│   └── autoinstall/, cloud-init/, ubuntu/   # Older seeds, not referenced by the current templates
└── scripts/                       # Provisioning scripts (order: see "Provisioning Scripts")
```

## Build Matrix

| OS | Provider | AMD64 | ARM64 | Requirements |
|----|----------|-------|-------|--------------|
| Ubuntu 24.04 / 26.04 | VirtualBox | ✅ | ✅ | VirtualBox 7.2.6+ for ARM64 on Apple Silicon |
| Ubuntu 24.04 / 26.04 | VMware | ✅ | ✅ | VMware Fusion (Apple Silicon) |
| Rocky 9 | VirtualBox | - | ✅ | VirtualBox 7.2.6+ on Apple Silicon |
| Rocky 9 | VMware | - | ✅ | VMware Fusion (Apple Silicon) |

Each OS/provider/arch combination is built for both ext4 and XFS root filesystems (`--fs=ext4|xfs`).

### Platform Compatibility

**On Apple Silicon Macs (M1/M2/M3)**:
- ✅ **Supported**: VirtualBox ARM64, VMware ARM64
- ❌ **Not Supported**: AMD64 builds (x86 virtualization not available)

**On Intel Macs (x86)**:
- ✅ **Supported**: VirtualBox AMD64, VMware AMD64
- ⚠️ **AMD64 builds via GitHub Actions** recommended

## Prerequisites

### Software Requirements

- **Packer** 1.10+ (`required_version = ">= 1.10.0"` in `plugins.pkr.hcl`): `brew install packer`
- **VirtualBox** 7.1+ (7.2.6+ for ARM64 builds on Apple Silicon): https://www.virtualbox.org/wiki/Downloads
- **VMware Fusion**: https://www.vmware.com/products/fusion.html

### System Requirements

- **Disk Space**: 20GB+ per box
- **Memory**: 4GB+ RAM recommended
- **Network**: Internet connection for ISO download

## Quick Start

`build.sh` is the supported entry point. It sets the template variables, threads build provenance
(commit, build id, workflow run, box version) into the box, writes a log to `logs/`, and refuses
AMD64 builds on Apple Silicon.

### 1. Initialize Packer Plugins

```bash
cd packer
./build.sh init          # runs `packer init .` (plugin versions are pinned in plugins.pkr.hcl)
```

### 2. Validate Templates

```bash
./build.sh validate                  # packer validate + tools/template-consistency-check.sh (Ubuntu 24.04)
./build.sh validate --version=26.04
```

`packer validate .` alone checks each template in isolation; it does not catch a provisioning
script wired into only some templates of a family, which the consistency check does.

### 3. Build Boxes

```bash
./build.sh vmware-arm64                       # Ubuntu 24.04, ext4
./build.sh vmware-arm64 --fs=xfs --version=26.04
./build.sh virtualbox-amd64
./build.sh all                                # every target the current platform supports
./build.sh --os=rocky vmware-arm64 --fs=xfs   # Rocky 9 (arm64 only)
./build.sh help                               # all options
```

Calling Packer directly works too; `build.sh` uses these `-only` source names:

| Target | `-only` source |
|--------|----------------|
| Ubuntu VirtualBox AMD64 | `virtualbox-iso.ubuntu-vbox-amd64` |
| Ubuntu VirtualBox ARM64 | `virtualbox-iso.ubuntu-vbox-arm64` |
| Ubuntu VMware AMD64 | `vmware-iso.ubuntu-vmware-amd64` |
| Ubuntu VMware ARM64 | `vmware-iso.ubuntu-vmware-arm64` |
| Rocky 9 VirtualBox ARM64 | `virtualbox-iso.rocky-vbox-arm64` |
| Rocky 9 VMware ARM64 | `vmware-iso.rocky-vmware-arm64` |

```bash
packer build -force -only='vmware-iso.ubuntu-vmware-arm64' \
  -var 'filesystem=ext4' -var 'ubuntu_version=24.04' .
```

## Configuration Variables

Variables are defined in `plugins.pkr.hcl`:

| Variable | Default | Description |
|----------|---------|-------------|
| `ubuntu_version` | `24.04` | Ubuntu release: `24.04` or `26.04` |
| `rocky_version` | `9` | Rocky major version (only `9` is implemented) |
| `filesystem` | `ext4` | Root filesystem: `ext4` or `xfs` |
| `cpus` | 2 | CPU cores |
| `memory` | 2048 | RAM in MB |
| `disk_size` | 1000000 | Disk size in MB (thin provisioned; actual size depends on usage) |
| `headless` | true | Run without GUI |
| `sandbox_profile` | `0` | `1` installs the gVisor sandbox runtime (`10-sandbox-runtime.sh`) |
| `restrict_build_egress` | `0` | `1` limits outbound traffic during provisioning (`00-egress-restrict.sh`) |

`box_version`, `commit_sha`, `build_id` and `workflow_run` record build provenance; `build.sh`
sets them through `PKR_VAR_*` environment variables.

Override at build time:
```bash
packer build \
  -var 'cpus=4' \
  -var 'memory=4096' \
  -var 'headless=false' \
  -only='vmware-iso.ubuntu-vmware-arm64' \
  .
```

## Output Files

Built boxes are saved in the `output-vagrant/` directory as
`<os>-<version>-<filesystem>-<provider>-<arch>.box`, for example:

- `output-vagrant/ubuntu-24.04-ext4-virtualbox-amd64.box`
- `output-vagrant/ubuntu-26.04-xfs-vmware-arm64.box`
- `output-vagrant/rocky-9-ext4-vmware-arm64.box`

Build logs are written to `logs/build-<provider>-<arch>-<filesystem>-<datetime>.log`.

## Provisioning Scripts

Scripts run in the order each template lists them, not alphabetically. All templates of one OS
family share the same sequence (`tools/template-consistency-check.sh` enforces this).

**Ubuntu** (`virtualbox-*.pkr.hcl`, `vmware-*.pkr.hcl`):

1. `00-egress-restrict.sh`: optional build-time egress restriction (`restrict_build_egress=1`)
2. `00-vagrant-setup.sh`: Vagrant insecure key setup
3. `01-base.sh`: package updates, essentials
4. `02-os-tuning.sh`: kernel parameters (sysctl), resource limits
5. `03-os-packages.sh`: performance/diagnostic tools
6. `04-k8s-prereq.sh`: swap off, kernel modules, network settings
7. `05-disk-tuning.sh`: I/O scheduler, read-ahead, first-boot root growth
8. `06-nic-tuning.sh`: NIC ring buffer, offloading
9. `ubuntu-tuning.sh`: Ubuntu release-specific tuning (24.04 / 26.04)
10. `07-check-tuning.sh`: verify settings
11. `08-security-check.sh`: record versions of security-relevant packages
12. `license-info.sh`: `/etc/vagrant-box/info.txt`, license, login banner
13. `generate-sbom.sh`: `/etc/vagrant-box/manifest.json` and package inventory
14. `09-k8s-node-preflight.sh`: install `/usr/local/bin/k8s-node-preflight` and record a baseline
15. `10-sandbox-runtime.sh`: optional gVisor runtime (`sandbox_profile=1`)
16. `98-first-boot-identity.sh`: Secure Boot / TPM capability evidence
17. `99-cleanup.sh`: undo egress restriction, clean logs and caches, prepare for packaging
18. `100-image-security-evidence.sh`: image identity and SBOM license evidence for the final image (separate provisioner, after the file upload of its tools)

**Rocky 9** (`rocky-*-arm64.pkr.hcl`): `00-egress-restrict.sh`, `00-vagrant-setup.sh`,
`01-base-rocky.sh`, `02-os-tuning.sh`, `03-os-packages-rocky.sh`, `04-k8s-prereq-rocky.sh`,
`05-disk-tuning-rocky.sh`, `06-nic-tuning.sh`, `rocky-tuning.sh`, `08-security-check-rocky.sh`,
`09-kernel-prune-rocky.sh`, `license-info.sh`, `generate-sbom.sh`, `10-sandbox-runtime.sh`,
`98-first-boot-identity.sh`, `99-cleanup.sh`.

## Testing Built Boxes

```bash
# Add box locally
vagrant box add --name test/ubuntu-24.04 output-vagrant/ubuntu-24.04-ext4-vmware-arm64.box

# Create test directory
mkdir test && cd test

# Create Vagrantfile
cat > Vagrantfile <<EOF
Vagrant.configure("2") do |config|
  config.vm.box = "test/ubuntu-24.04"
  config.vm.provider "vmware_desktop" do |v|
    v.vmx["memsize"] = "2048"
    v.vmx["numvcpus"] = "2"
  end
end
EOF

# Test box
vagrant up
vagrant ssh -c "uname -a"
vagrant destroy -f
```

## Cleanup

```bash
# Remove built boxes and cache (*.box, output-*/, packer_cache/)
./build.sh clean
```

## Troubleshooting

### Apple Silicon Platform Errors

**Error**: `Cannot run the machine because its platform architecture x86 is not supported on ARM`

**Solution**: Only build ARM64 boxes on Apple Silicon (`build.sh` refuses AMD64 targets there):
```bash
./build.sh vmware-arm64
```

### VirtualBox ARM64 OVF Import Error

**Error**: `<vbox:Machine> element in OVF contains a medium attachment...`

**Solution**: The `virtualbox-arm64.pkr.hcl` template uses a custom OVF generation process with VirtualBox 7.x compatible format. Ensure you're using the latest templates.

### Build Hangs at Boot

**Solutions**:
- Set `headless = false` to see boot screen
- Verify the autoinstall seed in `http/autoinstall-<fs>/user-data` (Rocky: `http/rocky-9-<fs>/ks.cfg`)
- Check VM console for errors

## GitHub Actions

Box builds run as manually dispatched workflows (no tag or push trigger):

```bash
# Ubuntu VirtualBox AMD64 on a GitHub-hosted runner
gh workflow run build-amd64.yml -f ubuntu_version=24.04 -f filesystem=both

# Ubuntu ARM64 on a self-hosted macOS ARM64 runner
gh workflow run build-arm64.yml -f provider=vmware -f filesystem=both
```

## License

MIT License - See `../LICENSE` for details
