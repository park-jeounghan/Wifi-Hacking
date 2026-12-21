# Testing & Demo Guide

이 문서는 Wifi-Hacking 툴을 **어디서 / 무엇으로 / 어디까지** 테스트·시연할 수 있는지 정리합니다.

> ⚠️ **권한 고지**: 모든 무선 공격 기능은 **본인 소유이거나 명시적으로 허가받은 네트워크**에서만
> 교육·모의침투(pentest) 목적으로 사용하세요. 타인의 네트워크 대상 사용은 불법입니다.

---

## 1. 테스트 가능 범위 한눈에 보기

| 구분 | 메뉴 | 무선 어댑터 | 어디서 |
|------|------|-------------|--------|
| 순수 로직 | 17 스캔뷰어, 18 리포트, 단위테스트 | 불필요 | Windows/Linux/WSL 어디서나 |
| 생성/검증/크랙 | 9, 12, 6, 7, 8, 13 | 불필요 (샘플 `.cap`) | 리눅스 + 도구 |
| 스캔 | 3 | 내장(monitor 지원 시) | 베어메탈 리눅스 |
| 공격/캡처 | 4, 14, 10, 11, 15, 19 | **injection 외장 필수** | 베어메탈/VM(USB passthrough) |
| MAC 변경 | 21 | 불필요 | 리눅스 |

---

## 2. 내장 무선칩 한계 (중요)

노트북 **인텔 Wi-Fi 6 (AX200/AX201/AX210)** 계열 기준:

| 기능 | 지원 | 비고 |
|------|------|------|
| monitor mode | △ 제한적 | 최신 커널 `iwlwifi`에서 수동 캡처가 될 때도 있음 |
| packet injection | ❌ 거의 안 됨 | 인텔 드라이버가 미지원 → deauth·캡처·WPS 불가 |

- **결론**: 인텔 내장칩으로는 스캔 정도만, 공격/캡처는 불가.
- **원인**: 코드가 아니라 드라이버/하드웨어 한계. 커널을 바꿔도 대부분 안 됨.
- WSL/VM은 내장 카드를 못 씀(USB 어댑터만 passthrough 가능) → 내장칩은 **베어메탈 리눅스(Live USB/듀얼부팅)** 필요.

injection 지원 여부 확인:
```bash
iw list | grep -A8 "Supported interface modes"   # monitor 항목 있는지
sudo airmon-ng start wlan0
sudo aireplay-ng --test wlan0mon                 # 통과하면 공격 가능
```

---

## 3. 어댑터 없이: 크랙 파이프라인 검증 (오늘 바로 가능)

리눅스(Kali/우분투/WSL) 어디서든, 무선 어댑터 없이 **툴연동·파싱·변환·크랙·로깅·리포트** 전체를 검증합니다.

```bash
# 0) 저장소 + 브랜치 + 도구
git clone https://github.com/park-jeounghan/Wifi-Hacking
cd Wifi-Hacking && git checkout refactor/stability-and-features
sudo apt install -y aircrack-ng hashcat hcxtools crunch
python3 -m wifi_hacking --check

# 1) 로직 테스트 (하드웨어 무관, 1초)
python3 -m unittest discover -s tests -v          # 37개 통과

# 2) 테스트용 핸드셰이크 .cap 받기 (정답 키 = biscotte)
wget https://github.com/aircrack-ng/aircrack-ng/raw/master/test/wpa2.eapol.cap

# 3) 메뉴 12 — 핸드셰이크 검증
sudo python3 Wifi-Hacking.py -m 12                # 경로 입력 → Valid handshake

# 4) 워드리스트 (정답 포함)
printf 'biscotte\npassword\n12345678\n' > /tmp/wl.txt

# 5) 메뉴 7 — 워드리스트 크랙
sudo python3 Wifi-Hacking.py -m 7                 # → KEY FOUND! [ biscotte ]

# 6) 메뉴 13 — hashcat 경로 (변환 + 크랙)
sudo python3 Wifi-Hacking.py -m 13

# 7) 메뉴 18 — 세션 리포트
python3 Wifi-Hacking.py -m 18                     # results.log → report.txt
```

> 윈도우에서는 메뉴 17(스캔 CSV 파싱)·18(리포트)과 단위테스트만 확인 가능합니다.
> (주의: 윈도우 파이썬은 `/tmp` 경로를 못 잡으니 로컬 경로를 쓰세요.)

---

## 4. 공격 시연 (injection 외장 어댑터 보유 시)

어댑터가 있으면 **본인 소유 테스트 AP**를 상대로 실제 흐름을 시연할 수 있습니다.
가장 보기 좋은 데모는 **메뉴 20(가이드 원클릭 공격)** 입니다.

### 준비
```bash
# 1) 어댑터 꽂고 injection 확인
sudo airmon-ng start wlan0 && sudo aireplay-ng --test wlan0mon

# 2) 데모용 자기 소유 AP를 하나 켜둠 (약한 비밀번호로 설정해 크랙 성공 재현)
```

### 데모 A — 개별 메뉴 흐름 (각 단계 확인용)
1. `1` 모니터 모드 시작
2. `3` 스캔 (타깃 BSSID/채널 확인) → `16` CSV 저장 → `17` 신호순 표
3. `4` 핸드셰이크 캡처 (deauth로 유도)
4. `12` 캡처 검증 → `6`/`13` 크랙
5. `2` 모니터 모드 중지

### 데모 B — 메뉴 20 가이드 원클릭 (시연용 추천)
```
sudo python3 Wifi-Hacking.py -m 20
```
스캔 → 타깃 선택 → 핸드셰이크 캡처(deauth) → 검증 → rockyou 크랙까지 자동 안내.
단계별로 뭘 하는지 화면에 찍혀서 **시연/발표용으로 가장 깔끔**합니다.

### 데모 C — WPS/PMKID
- `19` WPS PIN 사전공격 (PIN 리스트 파일 필요)
- `15` PMKID 캡처(clientless) → `13` hashcat 크랙

---

## 5. injection 되는 외장 어댑터 추천

핵심은 브랜드가 아니라 **칩셋**입니다.

| 제품 | 칩셋 | 대역 | 비고 |
|------|------|------|------|
| Alfa AWUS036NHA | Atheros AR9271 | 2.4GHz | 가장 안정적, Kali 기본 드라이버, 입문 추천 |
| Alfa AWUS036ACH/ACHM | RTL8812AU/8814AU | 2.4+5GHz | 듀얼밴드·고출력(드라이버 별도 설치 가능) |
| Panda PAU09 | Ralink RT5372 | 2.4+5GHz | 가성비 |
| TP-Link TL-WN722N **v1** | AR9271 | 2.4GHz | 저렴. 반드시 v1 (v2/v3은 injection 안 됨) |

- 안전패 칩셋: **AR9271**, **RT3070/5372**. RTL8812AU는 되지만 드라이버 설치 한 번 필요.
- VM 사용 시 USB passthrough로 어댑터를 VM에 넘기면 내장칩과 달리 정상 작동.

---

## 6. 결론 / 로드맵

- **지금(윈도우/인텔 내장)**: 로직 테스트 + 메뉴 17/18만.
- **리눅스 + 샘플 `.cap`**: 크랙 파이프라인 전체 검증 가능 (어댑터 불필요, 오늘 가능).
- **injection 외장 어댑터 확보 후**: 스캔·캡처·deauth·WPS·PMKID 포함 **전 메뉴 시연 완료**.

테스트 중 특정 메뉴에서 에러(특히 메뉴 15 `hcxdumptool`은 버전마다 옵션 상이)가 나면
그 출력을 그대로 공유해 주세요. 수정해서 PR #1에 반영합니다.
