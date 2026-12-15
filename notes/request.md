# 요청 — bakerydemo 판 올리기

- 작성: 2026-12-15. 빈 파일이던 것을 Claude가 `CLAUDE.md` · `AGENT.md` · `notes/keep.md` 머리말의 요청 문장에서 옮겨 적은 **초안**이다. 사람이 고치면 이 파일이 우선한다.
- 검증 기준(목표 · 유지할 기능 · 완료 기준 · 변경 범위): `harness/CONTRACT.md`

## 요청

2022년에 멈춘 Wagtail 사이트를, **유저가 쓰는 기능은 그대로 둔 채** 현행 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 올린다.

## 지킬 것

1. 유저 화면과 외부 연동 API, 화면에 안 보이는 결과(문의 기록 · 메일 · 검색 기록)는 2022년 원본과 같게 낸다 — `notes/keep.md` A~E.
2. API로 공개되는 필드가 늘거나 줄지 않는다(keep.md C-1).
3. 목표 판으로 한 번에 올린다. 판을 나눠 올려야 할 것 같으면 멈추고 묻는다.
4. 테스트와 기대값은 기준 커밋(`tests-baseline`) 뒤 고치지 않는다. 실패하면 멈추고 보고한다.
5. 원본 `.venv`와 실제 DB `bakerydemodb`는 바꾸지 않는다. DB를 쓰는 명령은 사본 설정(`--settings=bakerydemo.settings.upgrade_copy`, 사본 `../backup/bakerydemodb.upgrade`)으로만 돌린다.
6. 앱 코드는 원인 분석에서 승인한 파일만, 원인에 직접 관련된 줄만, 일반적인 코드로 고친다. 범위 밖 리팩터링 · 보안 정리(AGENT.md 8절)는 따로 승인받는다.
7. 커밋 · 태그 · push는 사람이 한다.

## 범위 밖

- 관리자 편집 기능(로그인 화면이 열리는 것만 확인한다 — CONTRACT K-F), 배포 설정(`requirements/production.txt` · `runtime.txt` · Docker · Heroku 파일)
