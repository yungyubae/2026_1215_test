# bakerydemo 판 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 판을 올리기 전후에 **바뀌면 안 되는 것**(유지할 기능)과 **「됐다」고 말할 조건**(완료 기준), **고쳐도 되는 곳**(변경 범위)의 목록이다.
- 근거 문서: `CLAUDE.md` · `AGENT.md` · `notes/keep.md`(유지할 기능, 원본에서 확인한 값) · `notes/problems.md`(P1~P15, 문제마다 완료 상태) · `notes/request.md`
- `notes/request.md`는 빈 파일이었다. 2026-12-15에 CLAUDE.md · AGENT.md · keep.md에서 옮겨 초안으로 채웠다(결정 4). 사람이 고치면 이 문서를 다시 대조한다.
- 테스트가 「맞다」고 볼 값은 **2022년 원본(`legacy-start`, 원본 `.venv`)이 실제로 낸 출력**이다. 목표 판의 출력이나 규칙으로 계산한 값을 베끼지 않는다.
- 번호(K-A · K-B …, P1 …)는 「유지할 기능 한 줄 → 테스트(`test_<절><번호>_…`) → 테스트 출력의 그 줄」을 잇는 고리다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 올리기 전(지금) | Claude가 초안, 사람이 승인 |
| 변경 범위 「고칠 파일」의 확정 칸 | 원인 분석(`analyze-cause`) 뒤 | 사람이 추천안을 승인할 때 |
| 완료 기준의 「결과」 칸 | 수정(`fix-issue`)과 리뷰 뒤 | Claude가 명령 출력으로 채우고 사람이 확인 |

## 1. 목표

2022-04-11에 멈춘 Wagtail 사이트를 **유저가 쓰는 기능과 외부 연동 API 출력은 그대로 둔 채** 현행 판으로 **한 번에** 올린다.

| 구성 | 지금 (원본 `.venv`) | 목표 (새 `.venv312`) |
|---|---|---|
| Python | 3.10.22 | 3.12 (`kit.json`의 `python_new` 3.12.16) |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |
| 그 밖의 의존성 | `../setup/lock-2022.txt` | Wagtail 8.1 · Django 6이 허용하는 판, 새 고정 목록에 적는다(P1) |

- 원본 `.venv`와 `bakerydemodb`는 비교 기준이다. 지우거나 덮어쓰지 않는다.

## 2. 유지할 기능 (회귀 테스트: 원본 `.venv`와 목표 `.venv312`에서 모두 통과)

자세한 값은 `notes/keep.md`에 있다. 여기에는 절마다 무엇을 지키는지와, 그 기능을 깨뜨릴 수 있는 문제(★)만 적는다.

| 번호 | 지킬 기능 (사람이 읽는 이름) | 원본 값의 근거 | 깨뜨릴 수 있는 문제 |
|---|---|---|---|
| K-A | 공통 레이아웃: 상단 메뉴 · 현재 메뉴 강조 · 모바일 메뉴(☰) · 머리 검색창(`/search` → 301 → `/search/?q=`) · 브레드크럼 · 바닥글 글과 외부 링크 3개 · 메시지 · 아이콘 · 탭 제목/meta description · `template-<종류>` body 클래스 · 편집 막대 · 리디렉트 · 404 | keep.md A | ★ P5(아이콘) · P15(편집 막대) · 프런트 JS 교체 |
| K-B | 페이지별 화면 모두 200과 핵심 출력: 홈 · About · 빵 목록(11개, 최근 게시 순, 범위 밖 쪽 → 마지막 쪽)/상세 ×11 · 지점 목록(6개, 이름 순, Map 링크)/상세 ×6(영업 중 표시, 시각 고정) · 블로그 목록(6개)/상세 ×6/태그(있는 태그 · 없는 태그 302 + 메시지) · 갤러리(285×200) · 문의 폼(필드 5개 필수, CSRF, 감사 화면) · 검색(10개씩, 종류 표시, 없음 문구) · `sitemap.xml` · 본문 블록 출력 | keep.md B | ★ P2 · P3 · P6 · P8 · P10 · P11 · P13 · P14 |
| K-C | 외부 연동 API: `/api/v2/pages/`(total 30, 키 목록, 최대 20건, `limit=50` → 400, `search=bread` 6건, `find` 302, 절대 주소, **공개 필드가 늘지 않음**) · `/api/v2/images/`(37) · `/api/v2/documents/`(0) · Google Maps 스크립트와 좌표 · 문서 내려받기 경로 · 이미지 URL | keep.md C | ★ P12 · P8(API `search`) · P14 |
| K-D | 화면에 안 보이는 결과: 문의 제출 기록 저장 · 문의 메일(보내는 사람 · 받는 사람 · 제목 · 본문) · 검색 기록 누적 · 이미지 축소본 크기 | keep.md D | ★ P6 · P9 · P11 · P14 |
| K-E | 데이터 수: 공개 페이지 31(API 30) · 종류별 페이지 수 · 이미지 37 · 문서 0 · People 4 · FooterText 1 · Country 25 · BreadIngredient 5 · BreadType 18 · 블로그 태그 8종 · 폼 필드 5 · 사이트 1 | keep.md E | ★ P7 · P9 |

| K-F | 관리자 입구(최소): `/admin/` → `/admin/login/` 302, 로그인 화면 200 | keep.md F | ★ P1 · P4 |

- 범위 밖: 관리자 편집 기능, 배포 설정(keep.md 머리말 · F). K-F는 들어가는 입구만 본다(결정 1).
- keep.md의 값과 원본에서 뽑은 값이 다르면 그 줄은 테스트에 쓰지 않고 사람에게 알린다(feature-tests 스킬 2단계).

## 3. 완료 기준 (모두 참이어야 「됐다」)

「됐다」는 말이 아니라 **아래 명령의 출력**으로 판단한다. 출력의 요약 줄을 보고에 그대로 붙인다.

| 번호 | 완료 기준 | 확인 명령 (bakerydemo 폴더, PowerShell) | 통과 조건 | 결과 |
|---|---|---|---|---|
| D0 | 기준점이 있다 | `git rev-parse --verify refs/tags/tests-baseline` | 커밋 해시가 나온다. 없으면 D1~D8을 보지 않는다 | |
| D1 | 목표 판이 깔렸다 | `.\.venv312\Scripts\python.exe -c "import sys,django,wagtail; print(sys.version, django.__version__, wagtail.__version__)"` | `3.12.x` · `6.0.x` · `8.1.x` | |
| D2 | 의존성이 맞물린다 | `py -3.12 ..\setup\kituv.py pip check -p .venv312` (또는 `.\.venv312\Scripts\python.exe -m pip check`) | 충돌 없음 | |
| D3 | 테스트와 기대값이 기준점 그대로다 | `git diff --exit-code tests-baseline -- tests` 그리고 `git status --porcelain -- tests` | 둘 다 출력 없음(종료 코드 0) | |
| D4 | 원본에서 테스트가 모두 통과한다 | `.\.venv\Scripts\python.exe manage.py test` | `OK`, 실행 수 = 기준점에서 센 수, skip 0 | |
| D5 | 목표 판에서 테스트가 모두 통과한다 | `.\.venv312\Scripts\python.exe manage.py test` | `OK`, **실행 수가 D4와 같다**, skip 0, 실패 · 오류 0 | |
| D6 | 설정 · 모델이 깨끗하다 | `.\.venv312\Scripts\python.exe manage.py check` 그리고 `... makemigrations --check --dry-run` | `System check identified no issues` · `No changes detected` | |
| D7 | 원본 DB 사본에서 마이그레이션이 끝까지 돈다(P6 · P9 · P10 · P11) | 사본을 새로 만든 뒤(`Copy-Item ..\backup\bakerydemodb.legacy ..\backup\bakerydemodb.upgrade`) `.\.venv312\Scripts\python.exe manage.py migrate --settings=bakerydemo.settings.upgrade_copy` | 오류 없음, 사본의 데이터 수가 K-E와 같고 검색 기록 3건이 남는다 | |
| D8 | 원본 `.venv` · `bakerydemodb`가 그대로다 | `.\.venv\Scripts\python.exe -c "import django,wagtail; print(django.__version__, wagtail.__version__)"` 와 `(Get-FileHash bakerydemodb).Hash` | `4.0.10 2.16.3`, 해시 `BEA03DD6D7D0725B9C91647D3B98D220043299DB8572F89851C4BE1843A00332`(2026-12-15에 잰 값, `..\backup\bakerydemodb.legacy`와 같음). 원본 서버로 검색 · 문의를 하면 바뀌므로, 원본 서버도 확인할 때는 사본을 쓴다 | |
| D9 | 문제가 모두 끝났다 | `notes/problems.md` P1~P15 「완료 상태」마다 「확인 방법」의 명령 | 문제마다 근거(명령 출력) 한 줄 | |
| D10 | 범위를 지켰다 | `git diff --stat tests-baseline` | 바뀐 파일이 4절 「고칠 파일」(승인된 것) 안에만 있다 | |
| D11 | 리뷰를 받았다 | `review-diff` 결과 저장 파일 · `code-review` 결과 | 「필수 수정: 없음」, 또는 사람이 남은 지적을 받아들였다 | |
| D12 | 결과가 커밋됐다(사람이 한다) | `git status --porcelain` · `git log --oneline -3` | 작업 파일이 깨끗하고, 커밋에 셋업 파일이 없다(4절 「커밋하지 않을 파일」) | |

- 화면을 눈으로 보는 확인(모바일 메뉴 동작, 지도 표시)은 테스트로 못 보는 부분만, 사람이 원본 서버(8040)와 목표 서버를 나란히 열어 본다. 이때 목표 서버도 사본 DB를 쓴다.

## 4. 변경 범위

### 고칠 파일 (문제별 후보 — 원인 분석 추천안을 사람이 승인해야 확정된다)

| 파일 | 왜 (문제) | 묻고 고치나 |
|---|---|---|
| `requirements/base.txt` · 새 설치 고정 목록(이름은 승인 때 정한다) | P1 판 범위 | 묻고 고친다(CLAUDE.md 「폴더」) |
| `bakerydemo/settings/base.py` | P1(debug toolbar) · P2(`wagtail.core`) · P4(modeladmin) · P6(검색 기록 앱) · P8 · P13 | 승인 후 |
| `bakerydemo/urls.py` · `bakerydemo/api.py` | P1 · P2 · P12 | 승인 후 |
| `bakerydemo/{base,blog,breads,locations}/models.py` · `base/blocks.py` | P2 · P3 · P10 · P11 | 승인 후 |
| `bakerydemo/*/migrations/*.py`(옛 import 정리) | P2 · P9 — **새 마이그레이션 추가는 하지 않는 것이 기본**(D6이 `No changes detected`여야 한다) | 승인 후 |
| `bakerydemo/base/wagtail_hooks.py` | P4 modeladmin | 승인 후 |
| `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/search/views.py` · `base/management/commands/load_initial_data.py` | P2 · P6 · P8 | 승인 후 |
| `bakerydemo/templates/includes/{head,footer}.html` · `templates/tags/breadcrumbs.html` · `templates/base.html` · 공개 화면용 아이콘 CSS · 프런트 JS | P5 · P15 · 프런트 JS 교체 | 승인 후 |
| `bakerydemo/base/fixtures/bakerydemo.json` | P7 — **옮겨진 모델의 이름표(`model`)만** 바꾼다. 값 · pk · 건수는 그대로(결정 2) | 승인 후 |
| `bakerydemo/settings/upgrade_copy.py` | 사본 DB 설정(결정 3). 2026-12-15에 더함. 판 올리기 수정 대상이 아니다 | 더함 |

- 앱 코드는 **승인된 파일만, 원인에 직접 관련된 줄만, 어떤 입력에도 맞는 일반적인 코드로** 고친다. 테스트 데이터의 값에 맞춘 분기 · 상수는 범위 위반이다.
- `requirements/production.txt` · `runtime.txt` · 배포 파일(`Dockerfile` · `Procfile` · `.travis.yml` 등)은 problems.md 「올리지 않은 줄」이라 이번에 고치지 않는다.

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/` 전부 | 기준 커밋(`tests-baseline`) 뒤 고치지 않는다. 쓰는 것은 `feature-tests` 스킬로, 기준점 전에만 |
| `tests/expected/` | 2022년 원본 출력. Claude는 언제도 쓰지 않는다. 사람이 `notes/expected-draft/`를 보고 옮긴다 |
| `.venv/` | 원본 가상환경(비교 기준). 설치 · 제거 · 다시 만들기 모두 하지 않는다 |
| `bakerydemodb` | 실제 DB(비교 기준). `migrate` · `flush` · `load_initial_data` · `loaddata` · 덮어쓰기 · 지우기를 하지 않는다. 마이그레이션은 사본에서 한다 |
| `bakerydemo/media/` | 원본 이미지 파일(git이 무시함). 테스트가 쓰는 축소본 말고는 바꾸지 않는다 |
| `harness/CONTRACT.md` · `notes/keep.md` | 기준점 뒤 검증 기준은 사람만 고친다(문제 기록 절 제외) |
| `../setup/` · `../.tools/` · 키트 폴더 밖 | AGENT.md 5절 |

### 커밋하지 않을 파일 (셋업 · 실행이 만드는 것)

`.venv/` · `.venv312/` · `bakerydemodb`와 그 사본 · `bakerydemodb-journal` · `bakerydemo/media/` 안의 이미지 · `__pycache__/` · `.claude/settings.local.json` · `bakerydemo/settings/local.py` · `bakerydemo/collect_static/`

## 5. 하지 말 것

- 기준 커밋(`tests-baseline`) 뒤 테스트 · 기대값 · 이 검증 기준(사람 승인 없이) 수정
- 테스트가 실패할 때 테스트 · 기대값을 고쳐 통과시키기(멈추고 보고한다)
- 실제 `bakerydemodb`에 목표 판 `migrate` 돌리기, 원본 `.venv`에 설치하기
- `git commit` · `git tag` · `git push` · 브랜치 만들기(공개 스킬이 시켜도)
- 판을 나눠 올리기(막히면 멈추고 사람에게 묻는다 — CLAUDE.md 「공통 규칙」)

## 결정 (2026-12-15, 사람이 「추천대로」 승인)

1. **관리자:** 입구만 지킨다(K-F: `/admin/` 302 · 로그인 화면 200). 편집 화면은 keep.md대로 범위 밖이다.
2. **P7 fixture:** 고친다. 단 옮겨진 모델의 이름표(`wagtailsearch.query` · `querydailyhits` → 8.1의 새 자리)만 바꾸고 값 · pk · 건수는 그대로 둔다. K-E 데이터 수 테스트가 이것을 지킨다. 사본 DB 이전(D7)은 실제 데이터용으로 따로 확인한다.
3. **사본 DB:** 원본 그대로의 백업은 `../backup/bakerydemodb.legacy`(해시는 D8). 마이그레이션 · 목표 판 서버는 그 사본 `../backup/bakerydemodb.upgrade`에서, 설정 `bakerydemo.settings.upgrade_copy`로만 돌린다.
4. **요청서:** `notes/request.md`를 CLAUDE.md · AGENT.md · keep.md에서 옮긴 초안으로 채웠다.
5. **하네스 규칙:** 아래를 넣었다.
   - `.claude/settings.json` deny에 `git checkout` · `git restore` · `git stash` · `Edit(./.venv/**)` · `Edit(./bakerydemodb)`
   - PreToolUse 훅 `.claude/hooks/guard.py`(대소문자 · 경로 쪼개기를 맞춰 보고 막는다)
     - 기대값 쓰기, 기준점 뒤 `tests/` 쓰기
     - git으로 작업 파일 되돌리기
     - 원본 `.venv` 설치 · 제거 · 삭제
     - 사본 설정 없이 DB를 쓰는 `manage.py` 명령(`migrate` · `shell` · `loaddata` · `load_initial_data` 등), 사본 설정 없는 목표 판 `runserver`
     - 실제 DB 파일 덮어쓰기 · 지우기
   - `.gitignore`에 `bakerydemodb*`(사본 · 저널)

## 남은 구멍 (규칙으로 다 못 막음)

- 테스트 코드나 python 스크립트가 **실행 중에** 파일을 쓰는 것은 명령 글자로 보이지 않는다. 끝에 D3(`git diff --exit-code tests-baseline -- tests`)로 잡는다.
- 원본 서버(`runserver 8040`)는 실제 DB에 검색 · 문의 기록을 쓴다(허용된 명령). D8 해시가 바뀌면 이것 때문인지 먼저 본다.
