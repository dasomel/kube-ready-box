# Mistake Patterns (실수 패턴)

> Compounding Engineering: 실수를 기록하고, 팀이 공유하여 같은 실수를 반복하지 않도록 합니다.
> 단일 출처(SSOT). `AGENTS.md`는 이 파일을 링크만 하고 내용을 복제하지 않습니다 —
> 실제로 두 파일에 각자 사본을 두었다가 12번 항목이 어긋난 적이 있습니다(레거시 `dhcp-identifier: mac`
> 고정 방식이 한쪽에만 새 해결책으로 갱신되고 다른 쪽엔 옛 내용이 남아있었음).
> 새 실수를 발견하면 여기에만 추가하세요 (`/add-mistake` 참고).

## 스크립트 관련

1. **스크립트 추가 후 pkr.hcl 업데이트 누락**
   - 새 스크립트 생성 시 모든 템플릿(4개)에 provisioner 추가 필요
   - 해결: `/validate` 실행하여 확인

2. **스크립트 실행 권한 누락**
   - `chmod +x` 없이 스크립트 생성
   - 해결: 생성 후 즉시 `chmod +x` 실행

3. **스크립트 순서 의존성**
   - 01-base.sh 이전에 다른 스크립트 실행 불가
   - 해결: 번호 순서 유지

## Packer 관련

4. **ARM64 빌드 시 VirtualBox boot_command 이슈**
   - VirtualBox 7.2.4 이하: Apple Silicon에서 scancode 전송 실패
   - VirtualBox 7.2.6+: scancode 이슈 해결됨, 정상 빌드 가능
   - 해결: VirtualBox 7.2.6 이상으로 업데이트

5. **VMware Fusion 라이선스 (해소됨)**
   - 과거: 무료 버전에서 headless 빌드 실패 → Fusion Pro 필요
   - 현재: Fusion이 전 사용자 무료로 전환되어 라이선스 제약 없음 (확인 버전 26.0.0)

6. **0.1.0 원본 빌드 설정 임의 수정 금지**
   - 0.1.0에서 성공한 pkr.hcl 빌드 설정(boot_wait, boot_command, http_directory 등)을 임의로 수정하면 빌드 실패
   - 특별한 사정이 없는 한 원본 설정 유지
   - 수정 필요 시: `git show 327f8dc:packer/vmware-arm64.pkr.hcl` 로 원본 확인 후 신중하게 진행

7. **VMware Fusion VNC/빌드 문제 시 완전 재시작 필요**
   - VMware Fusion이 불안정하면 VNC 연결 거부, boot_command 미작동 등 발생
   - 해결: VMware Fusion 완전 재시작 (services.sh --stop/--start 포함)
   ```bash
   osascript -e 'quit app "VMware Fusion"'
   # 신버전은 services/ 하위 디렉터리 (구버전: Library/services.sh)
   sudo "/Applications/VMware Fusion.app/Contents/Library/services/services.sh" --stop
   sudo "/Applications/VMware Fusion.app/Contents/Library/services/services.sh" --start
   open -a "VMware Fusion"
   ```

## 업로드 관련

8. **버전 번호 중복**
   - 동일 버전 재업로드 시 실패
   - 해결: upload-boxes.sh의 VERSION 확인 후 실행

9. **Vagrant Cloud 인증 만료**
   - 토큰 만료 시 업로드 실패
   - 해결: `vagrant cloud auth login` 재실행

## CI/CD 관련

10. **AMD64/ARM64 워크플로우 불일치**
    - 한쪽만 수정하고 다른 쪽 누락
    - 해결: 항상 두 파일 동시 확인

## 빌드 판정 관련

11. **빌드 "실패" 판정이어도 Box 아티팩트는 정상일 수 있음**
    - VirtualBox ARM64: 최종 ISO detach 단계에서 커스텀 cleanup이 먼저 VM을 unregister해 `VBOX_E_OBJECT_NOT_FOUND` 오류 → Packer는 실패로 기록하지만 box는 이미 `output-vagrant/`에 생성됨
    - 해결: 빌드 실패 보고 시 `ls -lh packer/output-vagrant/*.box`로 아티팩트 존재/크기부터 확인 후 재빌드 판단

12. **26.04 VMware 빌드 SSH 타임아웃: 설치 후 IP 변경이 원인일 수 있음**
    - systemd 259(26.04)에서 target이 설치 단계와 다른 DHCP IP를 받으면 packer가 낡은 리스 IP만 폴링해 "Timeout waiting for SSH" (VirtualBox는 NAT 포워딩이라 무관)
    - 진단: `/var/db/vmware/vmnet-dhcpd-vmnet8.leases` 리스 갱신 여부 + Fusion 콘솔에서 `ip a`로 실제 IP 확인. 게스트가 login 프롬프트에 떠 있으면 vagrant/vagrant 로그인 → `sudo ip addr add <리스IP>/24 dev enp2s0`로 빌드 구출 가능
    - 영구 해결: autoinstall 두 시드는 late-command에서 설치기의 IPv4 CIDR/interface를 기록하고, target의 `network-online.target` 뒤에 그 주소를 secondary IP로 추가하는 build-only service를 활성화한다. `99-cleanup.sh`는 Packer SSH가 종료/guest shutdown 전까지 살아 있도록 runtime secondary IP는 남기고 service/state만 disable·삭제한다. 패키징된 box에는 bridge/state가 남지 않으며 shutdown이 runtime IP를 정리한다. (이전 시도였던 netplan `dhcp-identifier: mac` 고정은 실제 Fusion 빌드에서 재발해 폐기됨)

13. **`output-vagrant/`는 빌드마다 초기화되는 공유 작업 디렉터리**
    - 다음 빌드의 패키징 단계가 디렉터리를 재생성하며 이전 빌드의 box를 삭제함 (버전/프로바이더 무관)
    - 해결: 각 빌드 완료 직후 box를 `packer/dist/` 등 별도 위치로 즉시 대피(`cp -c`). 연속/병렬 빌드 시 필수

14. **중단(kill)된 VirtualBox 빌드는 잔여 상태 2종을 남김**
    - `~/VirtualBox VMs/<name>/` 설정 파일 잔존 → 다음 빌드가 `Machine settings file already exists`로 3초 만에 실패
    - 중단 시점에 output-vagrant에 쓰다 만 **손상 box**가 남아 대피 로직이 그대로 주워갈 수 있음
    - 해결: kill 후 재빌드 전 잔여 디렉터리 삭제(+`<inaccessible>` 등록은 UUID로 unregistervm), 대피된 box는 `tar -tzf`로 무결성 검증

## NixOS 박스 관련 (`nixos/`)

15. **ARM64에서는 nixos-generators가 Vagrant 박스를 못 만든다**
    - `vagrant-virtualbox` 포맷: nixpkgs가 게스트 확장용 `pkgsi686Linux`를 요구 → `i686 Linux package set can only be used with the x86 family`로 평가 단계 중단
    - `vagrant-libvirt` 포맷: 애초에 존재하지 않음 (`nixos-generate --list`로 확인)
    - 해결: `raw-efi`/`vmware`로 디스크 이미지만 만들고 `nixos/package-box.sh`로 직접 패키징

16. **디스크 이미지 빌드는 `kvm` 시스템 기능을 요구하는데 Docker Desktop VM에는 `/dev/kvm`이 없다**
    - 증상: `Required features: {kvm}` / `Available features: {benchmark, big-parallel, nixos-test, uid-range}`
    - 우회: 컨테이너의 `/etc/nix/nix.conf`에 `system-features = kvm ...` 선언. 가속 없이 돌아가며 `error while reading directory ...: Invalid argument` 경고가 대량 발생하지만 산출물은 정상(부팅 검증 완료)
    - 근본 해결: Docker Desktop 중첩 가상화(Apple M3+ / macOS 15+) 또는 `system.image.repart` 전환

17. **vagrant-qemu는 libvirt 박스 형식을 그대로 쓴다**
    - 플러그인이 `provider(:qemu, box_format: "libvirt", ...)`로 선언 → macOS 전용 박스를 따로 만들 필요가 없고, `metadata.json`에 `provider: qemu`라고 쓰면 `vagrant up --provider qemu`가 박스를 영영 못 찾는다
    - 레지스트리의 공개 qemu 박스들도 전부 `libvirt` 프로바이더로 등록돼 있음

18. **NixOS 게스트 + Vagrant 조합의 3대 함정** (모두 `vagrant up` 실패)
    - 로그인 셸: Vagrant 기본 `bash -l` 래핑에서 게스트 stdout이 전달되지 않아 키 교체 단계가 `odd number of arguments for Hash`로 죽음 → 박스 Vagrantfile에 `config.ssh.shell = "bash"`
    - `/etc/fstab`: 스토어를 가리키는 읽기 전용 심볼릭 링크 → Vagrant 정리 단계가 `Read-only file system`으로 실패 → 활성화 스크립트로 최초 1회 실제 파일 변환
    - 공유 폴더: 게스트에 vboxsf/open-vm-tools가 없어 SMB로 폴백, 호스트 자격증명을 대화형으로 물어 자동화가 정지 → 박스 Vagrantfile에서 기본 공유 폴더 비활성화

19. **VMware VMX를 최소 구성으로 직접 쓰면 `vmrun`이 SIGSEGV로 죽는다**
    - 증상: `Unexpected signal: 11` (박스 등록·클론·네트워크 준비까지는 정상)
    - 원인: `svga.*`, `pciBridge0/4~7`, `monitor.phys_bits_used` 등 구조 항목 누락
    - 해결: 검증된 ARM64 박스의 VMX 구성을 그대로 따를 것. 디스크는 SATA(`sata0:0`)에 물리고 `nvme0.present = "FALSE"`

## CI / 검증 하네스 관련

20. **`set -euo pipefail` 아래서 `[ ... ] && var=...` 로 끝나는 헬퍼는 항상 1을 반환한다**
    - 조건이 거짓이면 함수의 종료 상태가 1이 되고, bare 호출(`add foo PASS 1`)은 그 자리에서 스크립트를 죽인다. 출력도 에러 메시지도 없이 exit 1만 남는다
    - `&&` 리스트 *안*에서의 실패는 set -e 면제 대상이지만, 그 함수를 **bare 로 호출한 지점**은 면제가 아니다. 이 차이 때문에 눈으로는 안 보인다
    - 실제 피해: 6개 readiness 스크립트(`network/` `storage/` `time/` `security/` `rocky/` `nixos/`)가 전부 첫 검사에서 죽어 출력 0바이트였다. 각각 이슈 #17 #18 #19 #16 #15 #9의 산출물이고 전부 완료로 보고돼 있었다
    - 해결: 마지막 문장을 `case "$st" in FAIL) ...;; UNKNOWN) ...;; esac` 로. `case` 는 매칭 실패해도 0을 반환한다
    - 같은 함정: `grep ... | cut ...` 을 그대로 반환하는 함수 → 키가 없으면 1을 반환해 호출부의 bare 대입(`v=$(get_field x)`)이 죽는다. `|| true` 로 흡수할 것

21. **집계기가 실패를 삼키면 CI 초록은 거짓말이다**
    - `tools/kube-ready-contracts.sh` 는 파싱 불가한 리포트를 `evidence: null` 로 기록하고 exit 0 으로 끝냈다. CI는 5개 중 4개가 null 인 채로 통과했다
    - 판정 기준을 분리할 것: `status: FAIL` 은 정당한 **검사 결과**(환경 문제)이므로 통과, **증거 부재**는 도구 결함이므로 실패. 지금은 `evidence_missing[]` 이 비면 통과, 아니면 exit 1 (`ALLOW_MISSING_EVIDENCE=1` 로만 예외)
    - 검증 도구를 고쳤으면 **양방향**으로 확인할 것 — 정상 트리에서 통과하는 것만으로는 부족하고, 일부러 깨뜨렸을 때 빨간불이 뜨는지도 봐야 한다

22. **`main` CI가 빨간 채로 방치되면 가드는 없는 것과 같다**
    - 2026-08 기준 15회 연속 실패 상태에서 커밋 9개가 그 위에 얹혔다. 차단 원인은 사소했다: shellcheck 경고 1건, 그리고 Rust 계약 테스트가 `target/debug/` 를 보는데 CI는 `--release` 만 빌드한 것(→ 첫 줄에서 즉사, 한 번도 실행된 적 없음)
    - 푸시 후 `gh run list --limit 1` 로 결과를 확인할 것. 빨간불을 발견하면 새 작업보다 그것을 먼저 고친다
    - 로컬에서 CI와 동일한 명령을 그대로 재현할 수 있다:
    ```bash
    find packer/scripts nixos rocky security network storage time observability tools rust \
      -type f -name '*.sh' -print0 | xargs -0 -r shellcheck --severity=warning
    bash -n tools/*.sh network/*.sh storage/*.sh time/*.sh security/*.sh observability/*.sh rocky/*.sh nixos/*.sh
    ```

23. **리눅스 타깃 스크립트는 컨테이너에서 실제로 돌려볼 것**
    - macOS 에서는 `/proc` `/sys` 가 없어 검증이 불가능하고, 문법 검사만으로는 위 20번 같은 결함이 안 잡힌다
    - `docker run --rm --entrypoint bash -v "$PWD:/w" -w /w <python3 있는 이미지> -c 'bash 스크립트'`
    - 주의: macOS 의 `/tmp` 는 Docker Desktop 공유 경로가 아니다. `-v /tmp/x:/w` 는 조용히 빈 마운트가 되어 "No such file or directory" 로 오판하게 된다. 비교용 사본은 **리포 하위**에 만들 것

24. **`kube-ready-box-build-validation` 스킬 검증(#41)은 컨테이너 실행 증거 없이 `verified` 로 승격됐다**
    - 재현(fresh-session replay) 시 로컬 colima/docker 데몬이 꺼져 있어 런타임 엣지케이스(컨테이너 실행이 필요한 스크립트)를 실제로 통과시키지 못했다 — 대신 스킬 자체의 "환경 부재 시 에스컬레이션" 조항이 올바르게 발동하는지만 확인했다
    - four-template invariant / 프로비저닝 순번 체크도 실제로 하나를 깨뜨렸다 고쳐본 것이 아니라 grep 으로 참조 관계만 확인했다
    - 다음에 이 스킬로 Linux 런타임 의존 변경(예: `/proc` `/sys` 읽는 스크립트)을 검증할 때는, 먼저 `docker ps` 로 데몬이 떠 있는지 확인하고 23번의 컨테이너 명령으로 실제 실행 증거를 남길 것. 그 전까지 이 스킬의 "runtime evidence" 단계는 부분 검증 상태로 취급

25. **VirtualBox ARM64 박스는 AHCI(SATA)로 배포하면 26.04 게스트가 디스크를 못 본다 — NVMe로 배포할 것** (#79)
    - 증상: `vagrant up` 후 dracut이 약 3분 대기하다 emergency mode (`/dev/disk/by-uuid/...`, `/dev/mapper/ubuntu--vg-ubuntu--lv` 없음). VirtualBox 7.2.20r175154, Apple Silicon, 로컬 빌드/배포 박스 모두 재현. 24.04(bento)는 같은 호스트에서 디스크를 인식함
    - 원인: 빌드는 `hard_drive_interface = "virtio"`로 설치하지만 `packer/templates/ovf.tpl`은 SATA(AHCI)로 포장했다. 26.04에서 AHCI 뒤 디스크가 보이지 않는 정확한 메커니즘(initramfs 모듈 vs VirtualBox ARM AHCI)은 미확정 — 증거는 컨트롤러 교체 전/후 부팅 결과뿐
    - 확인: 같은 디스크를 NVMe로 옮기면 로그인 프롬프트까지 부팅(xfs 0.1.0, ext4 1.2.0). VirtIO 컨트롤러는 EFI가 디스크를 못 읽어 부팅 불가(후보 아님)
    - 해결: `ovf.tpl`을 `StorageController type="NVMe"`로 변경. 이미 받은 박스의 임시 우회는 `VBoxManage storagectl <vm> --name SATA --remove` 후 `--add pcie --controller NVMe`로 NVMe 컨트롤러를 만들어 같은 vmdk를 `storageattach`
    - 미검증: 이 호스트에서는 VirtualBox NAT SSH가 24.04 대조군도 막혀 `vagrant up` 완료는 확인 못 함. 24.04 vbox 박스(템플릿 공유)와 `rocky-ovf.tpl`(여전히 AHCI)은 NVMe 부팅을 확인하지 않았음

26. **VMware ARM64 빌드가 프로비저닝 도중 "Script disconnected unexpectedly"로 간헐 실패한다 — 재시도로만 통과, 근본 원인 미확정**
    - 증상: packer 디버그 로그에 `[ERROR] Remote command exited without exit status or exit signal.` 후 빌드 실패. 2026-11-01 하루 VMware Fusion arm64 빌드에서 4회 발생. Ubuntu 26.04 3회(모두 `01-base.sh`의 "Waiting for cloud-init to finish..." 시작 후 약 60~70초), Rocky 9 1회(`05-disk-tuning-rocky.sh`의 dnf 다운로드 중). 같은 명령 재시도는 모두 통과
    - 확인된 것: vmnet8 DHCP 리스 기록상 끊긴 시점에 게스트 IP는 바뀌지 않았다(26.04 ext4 사례 172.16.221.134 유지). 따라서 12번의 설치 후 IP 변경과는 다른 원인
    - 가설(미검증): 26.04는 첫 부팅 cloud-init의 ssh 처리 단계가 sshd를 재시작하면서 기존 세션을 끊을 가능성. 게스트 journal을 남기지 못해 확정하지 못했다
    - 대응: 빌드 러너는 `PACKER_LOG=1`과 vmnet8 리스 기록을 남기고 실패 시 1회 재시도한다(`.omc/logs/d5-builds*.sh` 패턴). 다음 재현 때는 실패 직후 VM을 지우기 전에 `journalctl -b -u ssh -u cloud-final`을 콘솔로 확보할 것

27. **GitHub 릴리스 다운로드의 HTTP 오류를 체크섬 변경으로 오인하지 말 것**
    - 2026-11-08 AMD64 XFS 빌드는 `packer init`의 VMware 2.1.4 ZIP/SHA256SUMS 다운로드에서 HTTP 504가 반복됐다. PR 검증의 actionlint 다운로드도 실패했고, `curl -sL`이 HTTP 오류를 성공으로 처리해 뒤의 SHA256 검사에서만 실패했다.
    - 같은 날 dool 설치도 SHA256 불일치로 두 번 실패했다. 실패 응답 본문은 남지 않아 원인은 확정하지 못했지만, 재확인한 공식 1.3.8 파일은 macOS/Linux 모두 기존 핀 `818c8335…9787fd`와 일치했다. 핀을 바꿀 근거가 아니다.
    - 대응: HTTP 실패를 `curl -f`로 드러내고 제한된 재시도를 한다. Packer/CI 도구의 다운로드 실패에는 공식 GitHub API 경로로 같은 고정 릴리스만 재다운로드하고, 체크섬 확인 뒤 설치한다. 무결성 검사 실패를 무시하거나 기대 SHA를 다운로드 결과에 맞춰 바꾸지 않는다. 회귀 증거: `tools/tests/packer-init-test.sh`의 손상/누락 체크섬 거부 및 최종 실패 전파.
    - 원인 확인(같은 날 19:30 전후): 우리 v0.3.1 `SHA256SUMS`를 포함해 `github.com/<owner>/<repo>/releases/download/...` 경로 전체가 504였고, `api.github.com/repos/<repo>/releases/assets/<id>` + `Accept: application/octet-stream`은 302 → `release-assets.githubusercontent.com` → 200이었다(받은 dool이 핀과 일치). 게스트 쪽 dool/yq(Ubuntu·Rocky)/gVisor 다운로드는 `fetch_release_asset`로 같은 고정 릴리스를 API 경로로 받고 기존 SHA-256 검사를 그대로 거친다. 빌드 egress 허용 목록에 `api.github.com`, `release-assets.githubusercontent.com` 추가.

28. **Ubuntu 26.04 ARM64 설치기 정체는 대상 커널과 분리해 진단할 것**
    - 2026-11-08 VMware XFS 설치에서 ISO 커널 `7.0.0-14-generic`이 `ovl_iterate_merged`에서 Oops를 냈다. `ubuntu-drivers`와 `rsync`가 D 상태로 `ovl_dir_release`에 대기했고 `/target` 사용량은 224 MiB에 멈췄다. 게스트 도구로 수집한 dmesg와 `/proc/<pid>/stack`으로 확인했다.
    - 이는 설치할 보안 패치 커널 `7.0.0-43-generic`의 실행 결과가 아니다. XFS 자체의 결함이나 SSH 설정 오류로 단정하지 않는다. 설치기 커널 버전, dmesg, 대기 스택과 대상 디스크 진행량을 확보한 뒤 중단하고, 입력을 바꾸지 않은 재시도와 비교한다.
    - 같은 호스트의 병렬 Vagrant 작업 때문에 SSH 포트 검사/적용이 충돌하면 이미지 검증 실패와 구분한다. VMware 검증 VM은 기본 SSH 포워딩을 끄고 `ssh_info_public = true`로 NAT 게스트 IP를 사용해 격리할 수 있다. 다른 프로젝트의 VM이나 포워딩은 지우지 않는다.

29. **checkout 없는 릴리스 게시 job은 `gh` 저장소를 명시해야 한다**
    - 태그 실행 `42478715558`에서 두 Linux 검증기 빌드·테스트와 자산 조립은 성공했지만 `gh release view/create`가 `fatal: not a git repository`로 실패했다. artifact 다운로드는 Git 작업 디렉터리를 만들지 않는다.
    - 게시 step에 `GH_REPO: ${{ github.repository }}`를 설정한다. 저장소 밖에서 실제 `gh release view`로 확인하고, 복구할 때는 성공한 CI의 조립 자산과 SHA256SUMS를 그대로 사용한다. 이미 공개한 태그나 박스 바이트는 바꾸지 않는다.

30. **VMware 게스트가 정상인데 SSH 버전 교환에서 실패할 수 있다**
    - 증상: VMware ARM64 로컬 부팅 검증에서 호스트 부하가 높을 때 Vagrant net-ssh가 SSH version exchange 중 EPIPE로 실패했다. 게스트는 4.4초에 부팅했고 4.3초에 sshd가 listen 상태였으며 failed unit은 0개였다.
    - 원인: 미확정. 관측된 실패는 호스트 측 SSH 연결 종료였고 게스트 부팅 실패 증거는 없었다. 부하를 낮춘 직렬 재실행은 통과했지만 부하가 원인임을 확정하지는 못했다.
    - 해결: 병렬 부하가 낮은 상태에서 검증을 serial로 다시 실행한다. 실패를 게스트 결함으로 분류하기 전에 게스트 부팅 시간, sshd 상태와 failed unit을 확인한다.

31. **릴리스 작업 중 다른 소유자의 빌드 러너를 종료하지 말 것**
    - 증상: v0.3.2 릴리스 작업을 두 세션이 동시에 수행했고 한 세션이 다른 세션의 빌드 러너를 종료했다.
    - 원인: 공유 릴리스 상태를 수정하기 전에 동시 작업자와 빌드 소유자를 확인하지 않았다.
    - 해결: 릴리스 상태를 건드리기 전에 동시 릴리스 소유자와 실행 중인 빌드 러너를 확인하고, 소유자가 확인된 작업만 중지한다.

32. **실행되지 않은 Docker 재현을 Linux 검증 통과로 기록하지 말 것**
    - 증상: zsh에서 변수 word splitting이 일어나지 않아 Docker 재현 명령이 스크립트를 실행하지 않았는데 Linux 검증이 통과한 것으로 해석했다.
    - 원인: 명령의 실제 인자와 실행 결과를 확인하지 않고 빈 동작을 성공으로 읽었다.
    - 해결: 컨테이너 명령이 대상 스크립트를 실제로 실행했는지 확인한다. 재현이 의심되면 올바른 Linux VM 실행과 CI stage 시간을 대조한다.

33. **CI 타임아웃은 PR 변경 외의 느린 stage에서도 발생할 수 있다**
    - 증상: readiness stage가 5분 이상 걸려 무관한 PR job도 timeout에 가까워졌다.
    - 원인: containerd 설정을 찾는 검사가 심볼릭 링크를 따라 `/etc` 전체를 검색했다. 실제 설정과 무관한 파일을 읽어 지연됐고, 다른 파일의 일치 문자열로 잘못 통과할 수도 있었다.
    - 해결: shell attestor와 Rust verifier의 검색을 `/etc/containerd`로 제한했다(#120). CI log의 stage별 시간을 먼저 확인하고, readiness 등 느린 stage의 소요 시간을 PR 변경의 실패 원인과 구분한다.

34. **Ubuntu 26.04 AppArmor 기본값이 컨테이너 내부 시그널을 막는다**
    - 증상: 2026-11-27 박스 0.3.5(Ubuntu 26.04, 커널 7.0.0-44, apparmor 5.0.2) 위 k3s 클러스터에서 PostgreSQL이 `could not signal for checkpoint: Permission denied`로 종료했고, 의존 컴포넌트가 연쇄로 실패했다. 커널 로그에는 `profile="cri-containerd.apparmor.d"`가 `peer="cri-containerd.apparmor.d//&unconfined"`로 보내는 signal 거부가 쌓였다.
    - 원인: apparmor 패키지의 `/usr/lib/sysctl.d/10-apparmor.conf`가 `kernel.apparmor_restrict_unprivileged_unconfined = 1`을 켠다. runc는 root일 때 `exec <profile>`을 요청한 뒤 컨테이너 권한으로 내려가며 CAP_MAC_OVERRIDE를 잃고, 커널은 exec 시점에 전환을 스택으로 바꾼다(감사 로그 `change_profile unprivileged unconfined converted to stacking`). 0.3.1 박스에 같은 k3s(v1.36.6, runc 1.4.2)를 올려도 재현됐으므로 0.3.1→0.3.5 회귀가 아니다. `box_version` 고정으로는 해결되지 않는다.
    - 해결: `04-k8s-prereq.sh`가 키가 있는 커널에서 `/etc/sysctl.d/20-apparmor.conf`에 값 0을 쓴다. 이 값이 적용되기 전에 만들어진 컨테이너는 라벨을 유지하므로 재부팅이나 파드 재생성이 필요하다. `k8s-node-preflight`의 `sysctl_kernel_apparmor_restrict_unprivileged_unconfined`가 1이면 FAIL로 판정한다(`tools/tests/packer-embedded-apparmor-unconfined-test.sh`). Ubuntu 보안 강화 한 겹을 끄는 결정이며 AppArmor 자체(`apparmor` 검사)는 계속 enabled여야 한다.
    - 진단: 노드에서 `cat /proc/<pid>/attr/current`가 `//&unconfined`로 끝나면 이 문제다. `aa-exec`나 셸에서 직접 `exec` 전환을 걸면 정상 라벨이 나오므로 그것만으로 커널 탓으로 판단하지 않는다.

35. **Ubuntu 26.04 arm64 설치기: 직전 빌드가 남긴 DHCP 임대가 autoinstall을 막는다 (RCA)**
    - 증상: 2026-12-18~19 xfs arm64 빌드 6건이 설치 단계에서 정체했다(언어 선택 화면, 설치기 SSH 인증 거부, DHCP 임대 없음). 같은 ISO·입력으로 11/16, 12/21은 성공했고 ext4도 성공했다. v0.3.9에서 이 박스를 빼고 릴리스했다가 12/21에 추가했다(#142).
    - 원인(관측): 26.04 설치기는 부팅마다 다른 DHCP client-id(DUID)를 보낸다. 빌드 VM의 MAC은 vmx 경로에서 정해져 같은 OS 버전이면 항상 같다(26.04 `00:0c:29:36:5e:83`, 24.04 `00:0c:29:ce:22:94`). `vmnet-dhcpd`는 임대를 30분 유지하므로, 직전 26.04 빌드가 남긴 임대(성공 후 target의 임대든, 강제 종료한 설치기의 임대든)가 살아 있으면 서버가 MAC을 보고 같은 주소를 OFFER한 뒤 client-id가 다르다며 REQUEST를 NAK한다. 설치기에서 `tcpdump`로 Discover → Offer → Request → NAK 반복을 확인했다. 그동안 cloud-init의 `ds=nocloud-net` 조회가 실패해 `DataSourceNone`(`Getting data from DataSourceNoCloudNet failed`)이 되고, subiquity는 `no autoinstall found in cloud-config`로 대화형 설치기를 띄운다. `/proc/cmdline`과 user-data 서버(200)는 정상이었다.
    - 재현/대조: 12/21 22:02과 22:05, 직전 빌드 VM을 강제 종료한 직후 부팅 2회가 모두 언어 선택 화면 + IP 없음이었다. 임대 만료(13:33:31 UTC) 직후 22:34 부팅은 34초 만에 IP를 받고 autoinstall이 끝까지 진행했다. 12/18 19:08은 26.04 ext4가 성공한 지 3초 뒤에 xfs를 시작했고(같은 MAC), 이후 시도들은 멈춘 설치기의 임대를 이어받아 연쇄로 실패했다. 24.04 ext4 → xfs(같은 MAC, 15분 간격)는 24.04가 같은 client-id를 쓰므로 영향이 없었다.
    - 설명하지 못한 것: 12/19 09:46 시도는 부팅 34초 뒤 IP를 받았는데도 언어 선택 화면에서 멈췄다. 이 시도에는 임대 NAK 증거를 확보하지 못했고, 같은 원인인지는 확정하지 못했다.
    - 오진 기록: 사용자가 콘솔에서 옮겨 적은 `/proc/cmdline`(`d=noclod-net`)을 키 유실의 증거로 보고 `boot_key_interval`을 추가했다가 되돌렸다. 옮겨 적은 글에는 `journalcti`, `--no-paper` 같은 오타가 섞여 있었다. 콘솔 출력은 캡처나 복사한 텍스트로 받는다.
    - 해결: `tools/release/build-arm64.sh`가 Ubuntu 26.04 시도 직전에 `tools/release/wait-dhcp-lease.py`로 같은 OS의 최근 빌드 로그에서 읽은 MAC의 임대가 만료될 때까지 기다린다(시도당 최대 약 35분, 못 기다리면 그 대상은 재시도 없이 실패, `--dry-run`은 기다리지 않는다). 수동 `packer/build.sh` 빌드의 임대도 잡도록 26.04 빌드 VM의 MAC을 기본으로 넘긴다. leases 파일이 없거나 못 읽으면 통과한다(VMware 감지는 하지 않는다). 테스트: `tools/tests/release-wait-dhcp-lease-test.sh`. 박스 내용과 템플릿은 바뀌지 않았다.
    - 진단: 정체한 설치기에서 `Ctrl+Alt+F2` 셸 → `ip -br a`가 IPv6만 있으면 `sudo tcpdump -vni enp2s0 -c 4 port 67 or port 68`로 NAK를 본다. VNC로는 VMX의 `RemoteDisplay.vnc.password`로 접속해 콘솔을 캡처하고 키를 보낼 수 있다. 정체한 빌드는 `vmrun stop` 후 임대가 만료될 때까지(≤30분) 다음 26.04 빌드를 시작하지 않는다. 빌드 중인 VM의 output 디렉터리를 먼저 지우면 VM이 살아남으므로 먼저 `vmrun stop`한다. mistakes-log #28(설치기 커널 Oops)과 증상이 다르니 구분한다.

36. **VMware 부팅 검증은 다른 VM 이 떠 있으면 남의 VM 을 건드린다**
    - 증상: 2026-12-27 v0.3.10 후보 부팅 검증 중 `vagrant up`이 같은 호스트에서 돌던 narwhal `master-1`에 접속해 그쪽 `authorized_keys`와 `/etc/netplan/50-vagrant.yaml`을 덮어쓰고 네트워크를 다시 적용했다(고정 주소 192.168.56.10 소실, 다른 세션이 복구). 24.04-xfs 부팅은 "SSH connection unexpectedly closed"로 실패했다.
    - 원인(추론, narwhal 세션의 노드 로그 증거): vagrant-vmware 는 게스트 주소를 공유 vmnet DHCP 임대에서 읽는다. 다른 VM 이 같은 vmnet 에 있으면 새 VM 대신 그 주소를 고를 수 있고, 키 교체와 네트워크 설정 단계가 그쪽에 쓴다. master-1 은 vagrant 비밀번호 로그인을 받는다.
    - 영향: 그 시간대의 24.04-ext4, 26.04-ext4 boot=PASS 는 증명되지 않은 것으로 보고 로그를 `packer/logs/suspect-boot-20261227/`로 치웠다. (guest-check 에 `containerd not installed`가 찍혀 k8s 마스터와는 맞지 않지만 증거로 세지 않는다.)
    - 해결: `verify-candidate.sh`가 다른 VMware VM 이 떠 있으면 boot 를 시작하지 않고(D7), `vagrant up` 직후 게스트 MAC 을 새 VM 의 vmx MAC 과 대조한다. 이 가드는 이번 사고에서 실제로 시험하지 못했다(가드를 넣은 뒤에는 master-1 이 계속 떠 있어 boot 를 돌리지 못했다).
    - 규칙: 부팅 검증 전에 `vmrun list`로 다른 VM 이 없는지 확인한다. 있으면 소유자가 멈추게 한 뒤 돌린다. 릴리스 후보가 boot 증거 없이 나가면 evidence 의 `boot.status`는 `UNKNOWN`이다.
