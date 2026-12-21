#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 dasomel
#
# tools/release/wait-dhcp-lease.py 를 합성 leases 파일로 검사한다(VMware/VM 불필요).
# 기준 시각 NOW=2026-12-21 13:00:00 UTC. 기대값은 요구사항(임대가 미래까지 유효하면 3, 아니면 0 ...)에서 온다.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
H="$ROOT/tools/release/wait-dhcp-lease.py"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }

NOW=$(python3 -c 'import calendar;print(calendar.timegm((2026,12,21,13,0,0)))')
MAC=00:0c:29:36:5e:83
L="$WORK/leases"
run() { rc=0; out=$(python3 "$H" --leases "$L" --now "$NOW" "$@" 2>&1) || rc=$?; }
want() { [ "$rc" = "$1" ] || fail "$2: want exit $1, got $rc ($out)"; }
has() { [[ "$out" == *"$1"* ]]; }
lease() { # ip mac ends
  printf 'lease %s {\n\tstarts 1 2026/12/21 12:00:00;\n\tends 1 %s;\n\thardware ethernet %s;\n\tuid ff:01;\n\tclient-hostname "ubuntu-server";\n}\n' "$1" "$3" "$2"
}

# 1) leases 파일 없음 -> 기다릴 것 없음
run --mac $MAC --check; want 0 "missing leases file"
has 'nothing to wait for' || fail "missing file: reason not printed"

# 2) MAC 이 하나도 없음 -> 0
lease 10.0.0.5 $MAC '2026/12/21 13:10:00' > "$L"
run --check; want 0 "no MAC given"

# 3) 다른 MAC 의 활성 임대는 무시
run --mac 00:0c:29:aa:bb:cc --check; want 0 "other MAC"
has 'no active lease' || fail "other MAC: message"

# 4) 활성 임대 + --check -> 3, ip/남은 시간 출력, MAC 대소문자 무시
run --mac 00:0C:29:36:5E:83 --check; want 3 "active lease"
has '10.0.0.5' || fail "active: ip missing"
has 'remaining 600s' || fail "active: want remaining 600s ($out)"

# 5) 이미 만료 -> 0
lease 10.0.0.5 $MAC '2026/12/21 12:59:59' > "$L"
run --mac $MAC --check; want 0 "expired lease"

# 6) 같은 IP 의 뒤쪽 블록이 앞 블록을 덮는다(해제됨 -> 0, 반대로 갱신됨 -> 3)
{ lease 10.0.0.5 $MAC '2026/12/21 13:10:00'; lease 10.0.0.5 $MAC '2026/12/21 12:00:01'; } > "$L"
run --mac $MAC --check; want 0 "released by later block"
{ lease 10.0.0.5 $MAC '2026/12/21 12:00:01'; lease 10.0.0.5 $MAC '2026/12/21 13:10:00'; } > "$L"
run --mac $MAC --check; want 3 "renewed by later block"

# 7) packer 로그의 "MAC address:" 줄에서 MAC 을 얻는다
printf '2026/12/21 21:38:01 plugin: [INFO] MAC address: %s\nnoise\n' "$MAC" > "$WORK/p.out"
run --packer-log "$WORK/p.out" --check; want 3 "MAC from packer log"
run --packer-log "$WORK/missing.out" --check; want 0 "unreadable packer log, no MAC"

# 8) ends never -> --check 3, 기다리는 모드는 1(끝나지 않는다)
lease 10.0.0.5 $MAC never > "$L"; sed -i.bak 's/ends 1 never;/ends never;/' "$L"
run --mac $MAC --check; want 3 "ends never --check"
has 'never' || fail "ends never: not printed"
run --mac $MAC; want 1 "ends never wait"

# 9) 쓰레기/필드 누락은 견딘다
printf 'garbage {{{\nlease 10.0.0.9 {\n\tstarts 1 2026/12/21 12:00:00;\n}\nlease\n' > "$L"
run --mac $MAC --check; want 0 "garbage"

# 10) max-wait 초과 -> 오래 자지 않고 exit 1
lease 10.0.0.5 $MAC '2026/12/21 13:10:00' > "$L"
start=$SECONDS
run --mac $MAC --max-wait 100; want 1 "max-wait exceeded"
[ $((SECONDS - start)) -lt 5 ] || fail "max-wait exceeded: slept instead of failing fast"
has 'max-wait' || fail "max-wait: message"

# 11) 실제 짧은 대기: 시작 시계 기준 2초 뒤 만료 -> 약 2초 자고 0 (--now 는 시작 시계, 이후는 실제 경과를 더한다)
lease 10.0.0.5 $MAC '2026/12/21 13:00:02' > "$L"
start=$SECONDS
run --mac $MAC --grace 0 --max-wait 30; want 0 "short real wait"
el=$((SECONDS - start))
[ "$el" -ge 1 ] && [ "$el" -le 8 ] || fail "short wait: slept ${el}s, want about 2s"
has 'no active lease' || fail "short wait: should end with no active lease"

# 12) 사용법 오류는 64
run --bogus; want 64 "usage error"
run --mac $MAC --max-wait -1; want 64 "negative max-wait"

echo "release-wait-dhcp-lease-test: OK"
