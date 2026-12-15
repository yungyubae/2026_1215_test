# AGENT.md — bakerydemo 현대화 챌린지

이 저장소에서 일하는 에이전트(Claude)가 따를 규칙이다. 판단과 승인은 사람이 한다. 에이전트는 먼저 묻고, 근거를 보이고, 맡긴 범위만 한다.

## 1. 목표

2022-04-11에 멈춘 Wagtail 사이트를 **유저가 쓰는 기능은 그대로 둔 채** 현행으로 올린다.

| 구성 | 지금 (`.venv`) | 목표 |
|---|---|---|
| Python | 3.10.22 | **3.12** (`../.tools/python/cpython-3.12.16-*`) |
| Django | 4.0.10 | **6.x** |
| Wagtail | 2.16.3 | **8.1** |
| Pillow | 9.5.0 (Wagtail 2.16이 `<10`으로 묶음, 알려진 취약점 다수) | Wagtail 8.1이 허용하는 최신판 |
| 프런트 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 지원되는 방식으로 교체. 모바일 메뉴(☰) 동작은 그대로 |
| 아이콘 | FontAwesome 글꼴 (`wagtailfontawesome`) | 화면에 보이는 모습은 그대로 |

세 구성(Python·Django·Wagtail)은 서로 묶여 있어 하나씩 따로 올릴 수 없다. **기능을 테스트로 고정한 뒤 한 번에 올린다.**

## 2. 완료 조건 (넷 모두 참이어야 끝)

1. Wagtail 8.1 · Django 6 · Python 3.12로 돈다 → 설치된 판 목록(`pip list`/`uv pip list`)으로 확인
2. 유저가 쓰는 기능이 그대로다 → 기능 중심 테스트 전부 통과, 화면이 원본과 같음
3. 외부 연동 API 응답과 DB 데이터가 그대로다 → 같은 테스트, 페이지 수·이미지 수 비교
4. 기준점과 올린 결과가 커밋되어 있다 → `git log`, `git status`(깨끗함)

## 3. 진행 단계

다섯 단계 순서를 지킨다: **문제 재현 → 원인·범위 → 기능 중심 테스트 → 수정 → 전후 비교**

1. **현황 파악 (읽기만)**: 앱 구조, URL, 모델, 템플릿, JS 의존 지점, 쓰지 않게 될(deprecated) API를 조사해 목록으로 만든다. 코드는 바꾸지 않는다.
2. **기능 고정**: 지금 사이트(3.10 `.venv`)에서 기능 중심 테스트를 쓴다. **기대값은 지금 사이트가 실제로 내는 결과**다. 모두 통과해야 다음으로 간다.
3. **기준점**: 테스트를 커밋하고 DB(`bakerydemodb`)를 복사해 둔다(예: `../backup/bakerydemodb.legacy`). 태그를 하나 남긴다(예: `tests-baseline`).
4. **한 번에 올리기**: 새 가상환경(`.venv312`, Python 3.12)에 목표 판을 설치하고, 테스트가 모두 통과할 때까지 **앱 코드만** 고친다. 마이그레이션도 이 단계에서 정리한다.
5. **전후 비교**: 테스트 결과, 페이지·이미지 수, 주요 화면(홈, 빵 목록·상세, 블로그, 지점 지도, 검색, 관리자 로그인, API)을 원본과 비교해 보고한다.

막히면 3의 기준점으로 돌아가 판을 나눠 올린다(예: Wagtail 2.16 → 4.1 LTS → 5.2 LTS → 6.x → 7.x → 8.1). 공식 문서「Upgrading Wagtail」의 판별 지원 표를 근거로 삼는다.

## 4. 기능 중심 테스트 범위 (최소)

- **유저 화면**: 위 주요 페이지가 200을 반환하고 핵심 문구·링크·이미지가 있음, 404 페이지, `sitemap.xml`
- **검색**: `/search/?query=...` 결과
- **API**: `/api/v2/pages/`, `/api/v2/images/`, `/api/v2/documents/`의 상태 코드와 응답 형태(필드)
- **데이터**: 초기 데이터(`load_initial_data`) 기준 페이지 수·이미지 수·스니펫 수
- **관리자**: `/admin/` 로그인 화면, 페이지 편집 화면 열림
- **모바일 메뉴**: 접기 버튼의 마크업과 동작(브라우저 테스트가 필요하면 그때 사람에게 묻는다)

테스트는 내부 구현이 아니라 **밖에서 보이는 동작**을 확인한다(판이 바뀌어도 그대로 유효해야 한다).

## 5. 절대 규칙

- **테스트와 기대값은 올리는 단계(3-4)에서 고치지 않는다.** 고쳐야 할 것 같으면 멈추고 이유를 들어 사람에게 묻는다.
- 원본 `.venv`와 `bakerydemodb`는 지우거나 덮어쓰지 않는다. 작업은 복사본과 새 가상환경에서 한다.
- 키트 폴더(`modernize`) 밖은 바꾸지 않는다. 전역 설치·PATH·레지스트리를 건드리지 않고, 관리자 권한도 쓰지 않는다.
- 커밋·push·태그는 사람이 요청할 때만 한다. 비밀값(`.env`, `settings/local.py`)은 커밋하지 않는다.
- 범위 밖 리팩터링은 하지 않는다. 바꾼 이유는 모두 판 올리기나 테스트로 설명할 수 있어야 한다.
- 결과를 보고할 때는 실제 명령과 출력을 근거로 든다. 실패나 건너뛴 것은 그대로 말한다.

## 6. 명령 (Windows PowerShell, 가상환경은 활성화하지 않고 경로로 부른다)

```powershell
# 원본 서버 (http://127.0.0.1:8040/)
.\.venv\Scripts\python.exe manage.py runserver 8040
# 원본 테스트
.\.venv\Scripts\python.exe manage.py test
# 목표 환경 (4단계에서 만든다)
..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe -m venv .venv312
.\.venv312\Scripts\python.exe manage.py test
```

- 설정 모듈: 로컬은 `bakerydemo.settings.dev`(`manage.py` 기본값), 운영은 `bakerydemo.settings.production`
- DB: SQLite `bakerydemodb`, 초기 데이터는 `manage.py load_initial_data`
- 2022년 설치 목록: `../setup/lock-2022.txt`, uv 실행 도구: `../setup/kituv.py`

## 7. 저장소 구조

- `bakerydemo/base`(홈·공용 모델, 초기 데이터, `load_initial_data`), `blog`, `breads`, `locations`(Google Maps), `search`
- `bakerydemo/settings/` → `base`, `dev`, `production`
- `bakerydemo/templates/`, `bakerydemo/static/`(jQuery·Bootstrap 3)
- `bakerydemo/urls.py`, `bakerydemo/api.py`(Wagtail API v2: pages·images·documents)
- `requirements/base.txt`, `requirements/production.txt`

## 8. 알려진 보안 사항 (현대화 때 같이 정리할 후보, 사람의 승인 뒤에)

- `settings/base.py`: `SECRET_KEY`와 Google Maps API 키가 코드에 그대로 들어 있다
- `settings/production.py`: `DJANGO_ALLOWED_HOSTS` 환경변수가 없으면 `'*'`
- `urls.py`: `__debug__/`가 DEBUG 여부와 상관없이 항상 등록된다
- 설치된 판에 알려진 취약점이 많다(절반이 Pillow). 판을 올리면 해소되는지 `pip-audit` 등으로 확인한다
