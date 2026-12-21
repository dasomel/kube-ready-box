#!/usr/bin/env python3
"""VMware vmnet-dhcpd 에 남은 이전 빌드 VM 의 임대(lease)가 만료될 때까지 기다린다 (stdlib 전용).

  tools/release/wait-dhcp-lease.py [--leases FILE] [--mac MAC ...] [--packer-log FILE ...]
                                   [--max-wait SEC] [--grace SEC] [--check] [--now EPOCH]

배경: Ubuntu 26.04 live installer 는 부팅마다 DHCP client-id(DUID)가 다르고 packer 빌드 VM 의 MAC 은
항상 같다. 이전 빌드 VM 이 비정상 종료(kill, packer timeout, 강제 전원 off)되면 vmnet-dhcpd 가 30분짜리
임대를 들고 있고, 다음 부팅의 REQUEST 를 client-id 불일치로 NAK 한다. 그 사이 cloud-init 의
ds=nocloud-net 이 실패해 설치가 언어 선택 화면에서 멈추고 packer ssh_timeout(2h)까지 걸린다.

exit: 0 기다릴 것이 없거나(임대 없음/파일 없음/MAC 없음) 만료까지 기다렸다, 1 max-wait 안에 안 끝난다,
      3 --check 인데 활성 임대가 있다, 64 사용법 오류.

D1: MAC 은 --mac 과 packer 로그의 "MAC address: xx:..." 줄에서 모은다. 빌드 VM 의 MAC 은 vmx 경로에서
    파생되어 직접 계산할 수 없으므로 이전 시도 로그가 가장 믿을 만한 출처다. 비용: 로그가 없는 첫 빌드는
    아무것도 기다리지 않는다(그때는 낡은 임대도 없다). escape hatch: --mac 으로 직접 지정.
D2: leases 파일은 append 로그라 같은 IP 의 마지막 블록이 현재 상태다. 정상 종료는 ends 를 과거로 덮어쓰므로
    첫 블록만 보면 이미 해제된 임대를 기다리게 된다.
D3: --now 는 시작 시계일 뿐이고 이후 경과 시간은 실제 시계(time.time)로 더한다(테스트가 짧은 대기로 끝나도록).
    단조 시계는 노트북이 잠자는 동안 멈춰 만료된 임대를 계속 기다리게 하므로 쓰지 않는다. 기본값은 현재 시각이라 운영 동작은 같다.
D4: 만료 뒤 파일을 다시 읽는다. 임대가 갱신됐을 수 있고(멈춘 설치기가 갱신한다), 갱신됐다면 계속 기다린다.
    비용: max-wait(기본 2100초 = 임대 30분 + 여유)가 상한이라 그 이상은 포기하고 exit 1.
D5: leases 파일이 없거나 못 읽거나 MAC 이 없으면 exit 0(VMware 감지는 하지 않는다). VMware 가 아닌 호스트에서 릴리스 빌드를
    막지 않기 위해서다. 한계: 경로가 vmnet8 로 고정이라 다른 vmnet 을 쓰는 빌드는 기다리지 않는다(--leases 로 지정).
    비용: 권한 문제로 못 읽으면 조용히 통과하므로 이유를 항상 출력한다.
D6: ends never 는 만료되지 않는 임대라 기다릴 수 없다: --check 는 3, 아니면 exit 1.
"""
import argparse
import calendar
import re
import sys
import time

DEFAULT_LEASES = "/var/db/vmware/vmnet-dhcpd-vmnet8.leases"
BLOCK_RE = re.compile(r"lease\s+(\S+)\s*\{(.*?)\}", re.S)
TIME_RE = re.compile(r"^\s*(starts|ends)\s+(?:\d+\s+)?(\d{4})/(\d{2})/(\d{2})\s+(\d{2}):(\d{2}):(\d{2})\s*;", re.M)
NEVER_RE = re.compile(r"^\s*ends\s+never\s*;", re.M)
MAC_RE = re.compile(r"^\s*hardware\s+ethernet\s+([0-9A-Fa-f:]{11,17})\s*;", re.M)
LOG_MAC_RE = re.compile(r"MAC address: ((?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2})")
NEVER = float("inf")


def parse_leases(text):
    """IP -> (mac, ends epoch|inf). 같은 IP 는 마지막 블록이 이긴다. ends/MAC 이 없는 블록은 건너뛴다."""
    state = {}
    for ip, body in BLOCK_RE.findall(text):
        mac = MAC_RE.search(body)
        ends = None
        if NEVER_RE.search(body):
            ends = NEVER
        else:
            for kind, *p in TIME_RE.findall(body):
                if kind == "ends":
                    ends = calendar.timegm(tuple(int(x) for x in p) + (0, 0, 0))
        if mac is None or ends is None:
            state.pop(ip, None)  # 읽을 수 없는 최신 블록이 이전 블록을 되살리면 안 된다
            continue
        state[ip] = (mac.group(1).lower(), ends)
    return state


def active_leases(path, macs, clock):
    with open(path, encoding="utf-8", errors="replace") as f:
        state = parse_leases(f.read())
    return sorted((ip, mac, ends) for ip, (mac, ends) in state.items() if mac in macs and ends > clock)


def fmt_ends(ends):
    return "never" if ends == NEVER else time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(ends))


def main():
    ap = argparse.ArgumentParser(description="wait for stale vmnet-dhcpd leases of the packer build VM to expire")
    ap.add_argument("--leases", default=DEFAULT_LEASES)
    ap.add_argument("--mac", action="append", default=[])
    ap.add_argument("--packer-log", action="append", default=[])
    ap.add_argument("--now", type=float, default=None, help="start clock, epoch seconds (test hook)")
    ap.add_argument("--max-wait", type=float, default=2100)
    ap.add_argument("--grace", type=float, default=5)
    ap.add_argument("--check", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(0 if e.code == 0 else 64)
    if a.max_wait < 0 or a.grace < 0:
        print("wait-dhcp-lease: --max-wait/--grace must be >= 0", file=sys.stderr)
        return 64

    macs = {m.lower() for m in a.mac}
    for log in a.packer_log:
        try:
            with open(log, encoding="utf-8", errors="replace") as f:
                macs.update(m.lower() for m in LOG_MAC_RE.findall(f.read()))
        except OSError as e:
            print(f"wait-dhcp-lease: cannot read packer log {log}: {e.strerror}", file=sys.stderr)
    if not macs:
        print("no MAC to check (give --mac or --packer-log with a 'MAC address:' line): nothing to wait for")
        return 0

    t0 = time.time()
    off = 0.0 if a.now is None else a.now - t0
    while True:
        waited = time.time() - t0
        clock = t0 + off + waited
        try:
            leases = active_leases(a.leases, macs, clock)
        except OSError as e:
            print(f"cannot read {a.leases}: {e.strerror}: nothing to wait for")
            return 0
        if not leases:
            print("no active lease")
            return 0
        for ip, mac, ends in leases:
            rem = "inf" if ends == NEVER else f"{max(0, int(ends - clock + 0.999))}"
            print(f"active lease {ip} {mac} ends {fmt_ends(ends)} remaining {rem}s")
        if a.check:
            return 3
        need = max(e for _, _, e in leases) - clock + a.grace
        if waited + need > a.max_wait:
            print(f"wait-dhcp-lease: lease outlasts --max-wait {a.max_wait:g}s (needs {need:g}s more after {waited:.0f}s waited)",
                  file=sys.stderr)
            return 1
        print(f"waiting {need:.0f}s for the lease to expire")
        time.sleep(need)


if __name__ == "__main__":
    sys.exit(main())
