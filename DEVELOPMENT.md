# Development Notes

개발 진행상황과 구조를 정리한 문서입니다. (For authorized pentest / educational use only.)

## 현재 상태

- 작업 브랜치: `refactor/stability-and-features`
- PR: [#1](https://github.com/park-jeounghan/Wifi-Hacking/pull/1) (OPEN)
- 메뉴 기능: 21개
- 테스트: 37개 (stdlib `unittest`, 의존성 없음)

## 프로젝트 구조

```
Wifi-Hacking.py          하위호환 런처(shim) — python3 Wifi-Hacking.py
wifi_hacking/
    __init__.py          패키지 메타/버전
    config.py            색상, 도구 목록, 경로, 문자셋 테이블 (CLI가 LOG_FILE 오버라이드 가능)
    ui.py                입출력 헬퍼, 의존성 체크, 로깅, 입력검증
    actions.py           메뉴 동작 1개당 함수 1개
    menu.py              메뉴 디스패치 테이블(MENU), 배너, 대화형 루프
    report.py            순수 파싱/검증 로직 (CSV·로그·PIN·MAC) — 테스트 대상
    cli.py               argparse 진입점
    __main__.py          python -m wifi_hacking 지원
tests/
    test_wifi_hacking.py 단위 테스트
```

## 실행

```bash
sudo python3 Wifi-Hacking.py        # 기존 방식
sudo python3 -m wifi_hacking        # 패키지 직접 실행
python3 -m wifi_hacking --check     # 도구 설치 여부만 점검
python3 Wifi-Hacking.py -m 20       # 특정 메뉴만 실행
```

CLI 옵션: `--version`, `--check`, `-m/--menu ID`, `--log PATH`, `--no-root-check`

## 테스트

```bash
python3 -m unittest discover -s tests -v
```

테스트 가능 범위(어댑터 유무별), 샘플 `.cap` 크랙 검증 절차, 공격 시연 방법,
외장 어댑터 추천은 [TESTING.md](TESTING.md) 참고.

## 메뉴 목록

| # | 기능 | 주요 도구 |
|---|------|-----------|
| 1 | 모니터 모드 시작 | airmon-ng |
| 2 | 모니터 모드 중지 | airmon-ng |
| 3 | 네트워크 스캔 | airodump-ng |
| 4 | 핸드셰이크 캡처 | airodump-ng, aireplay-ng |
| 5 | 무선 도구 설치 | apt |
| 6 | rockyou.txt로 크랙 | aircrack-ng |
| 7 | 워드리스트로 크랙 | aircrack-ng |
| 8 | 워드리스트 없이 크랙 | crunch, aircrack-ng |
| 9 | 워드리스트 생성 | crunch |
| 10 | WPS 공격 | reaver, bully, wifite |
| 11 | WPS 네트워크 스캔 | airodump-ng |
| 12 | 핸드셰이크 유효성 검증 | aircrack-ng |
| 13 | hashcat(GPU) 크랙 | hcxpcapngtool, hashcat |
| 14 | deauth 공격 | aireplay-ng |
| 15 | PMKID 캡처(clientless) | hcxdumptool |
| 16 | 스캔 결과 CSV 저장 | airodump-ng |
| 17 | 스캔 결과 보기(신호순 정렬) | (내장 파서) |
| 18 | 세션 리포트 생성 | (내장 집계) |
| 19 | WPS PIN 사전공격 | reaver |
| 20 | 가이드 원클릭 공격 | airodump-ng, aireplay-ng, aircrack-ng |
| 21 | MAC 주소 변경 | macchanger |
| 0 | 정보 / 00 종료 | |

## 산출물 / 로그

- `results.log` — 크래킹 시도·결과 타임스탬프 기록 (`--log`로 경로 변경 가능)
- `report.txt` — 메뉴 18 세션 리포트
- 캡처/스캔 산출물(`*.cap`, `*.pcapng`, `*.csv`, `guided_*`)은 `.gitignore` 처리

## 변경 이력 (브랜치 커밋)

- `77ae38c` 안정성 리팩터링 + 핸드셰이크 검증 + hashcat (A, B 일부)
- `69a90f6` wifi_hacking 패키지 + argparse CLI (C)
- `d78eee8` 단위 테스트 스위트
- `89815c4` deauth / PMKID / 스캔 CSV 저장
- `64967d8` 스캔 결과 뷰어 + 세션 리포트
- `dca29d8` WPS PIN 사전공격 + 가이드 공격
- `0378020` MAC 주소 변경

## 다음 후보

- 설정 파일(기본 인터페이스 기억)로 반복 입력 제거
- 캡처 → hashcat 변환/크랙 완전 자동 원스텝
- Evil Twin / rogue AP (주의: 범위·권한 확인 필요)
