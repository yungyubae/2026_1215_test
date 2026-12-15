# 문제 기록 (초안) — 판 올리기(Wagtail 8.1 · Django 6 · Python 3.12)

- 작성: 2026-12-15. **초안이다. 무엇을 올릴지는 사람이 고른다.** 코드는 고치지 않았다.
- 참고: `notes/gap.md`(차이 분석, 42줄) · `notes/keep.md`(유지할 기능) · `notes/request.md`(빈 파일, 0바이트라 요청 쪽은 반영하지 못함)
- 올린 기준: gap.md에서 **올리기를 막는 줄**(🔴)과 **keep.md의 기능을 깨뜨릴 수 있는 줄**(🟠 중 keep 기능에 영향이 있는 것)만 문제로 묶었다. 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 표기: `G#` = gap.md의 줄 번호, `keep A~E` = keep.md의 절. 「추측」은 gap.md에서 직접 확인하지 못한 것.
- 확인 방법의 전제: 새 가상환경은 AGENT.md대로 `.venv312`(Python 3.12), 명령은 `bakerydemo` 폴더의 명령 창(PowerShell)에서 친다. 원본은 `.venv`.

## 한눈에 보기

| ID | 문제 | 종류 | 근거 | 영향받는 keep 기능 | 함께 풀 문제 |
|---|---|---|---|---|---|
| P1 | 런타임과 패키지 판 묶임 | 막음 | G1 · G2 · G3 · G4 · G6 | 전체 | P2 · P3 · P4 · P5 |
| P2 | `wagtail.core` 경로 제거 (코드 + 마이그레이션) | 막음 | G11 · G38 | 전체, keep E | P1 · P3 · P9 |
| P3 | 옛 편집 패널 클래스 제거 | 막음 | G12 | 전체 | P1 · P2 |
| P4 | modeladmin 제거 | 막음 | G13 | 전체 | P1 |
| P5 | wagtailfontawesome과 공개 화면 아이콘 | 막음 | G5 · G29 · G36 | keep A 아이콘, 바닥글 링크 | P1 |
| P6 | 검색 기록 `Query` 이동 | 막음 | G14 · G39(일부) | keep B 검색, D 검색 기록 | P9 · P10 |
| P7 | 초기 데이터 fixture가 옛 모델을 담음 | 막음 | G40 | 테스트 DB 구성, keep E | P6 |
| P8 | 검색 결과가 달라질 위험 | 위험 | G15 | keep B 검색, C API `?search=` | P6 |
| P9 | 마이그레이션 연쇄와 데이터 변환 | 위험 | G39 | keep E 데이터 수, D 기록 | P2 · P6 · P10 · P11 |
| P10 | StreamField 본문의 JSON 전환 | 위험 | G17 · G41(본문) | keep B 본문 블록 | P9 |
| P11 | 문의 폼 제출 · 메일 · 기록 | 위험 | G24 · G41(form_data) | keep B 문의 폼, D 제출 기록 · 메일 | P9 |
| P12 | API v2 응답이 달라질 위험 | 위험 | G26 | keep C API 전부 | P1 |
| P13 | 사이트맵 출력이 달라질 위험 | 위험 | G27 | keep B `sitemap.xml` | — |
| P14 | 이미지 축소본이 달라질 위험 | 위험 | G30 | keep B 이미지, D 축소본 | P1(Pillow) |
| P15 | 편집 막대(userbar)가 달라질 위험 | 위험 | G31 | keep A 편집 막대 | — |

## 얽힌 묶음 (함께 풀어야 하는 것)

- **묶음 ① 시작 가능 상태: P1 + P2 + P3 + P4 + P5**
  - P1을 풀어 새 판을 깔면 P2~P5가 한꺼번에 드러나고, 넷 중 하나라도 남으면 서버가 시작하지 않는다.
  - 반대로 P2~P5를 먼저 고치면 옛 판(2.16)에서는 새 경로가 없어 깨진다. Wagtail 3.0~4.x에서는 옛 경로와 새 경로를 둘 다 받으므로, 나눠 올릴 때만 순서를 쪼갤 수 있다.
  - 이 묶음이 풀려야 나머지 문제를 확인할 수 있다.
- **묶음 ② 데이터 이전: P9 + P2(마이그레이션 파일) + P6 + P10 + P11**
  - 한 번의 `migrate`로 같이 돈다. 마이그레이션 파일의 import(P2)가 풀려야 시작되고, 검색 기록 이동(P6), 본문 JSON 전환(P10), 폼 값 JSON 전환(P11)이 그 안에서 일어난다.
- **묶음 ③ 검색: P6 + P7 + P8**
  - 검색 기록 모델이 옮겨지면(P6) fixture의 검색 기록(P7)과 검색 화면(P8)을 같은 기준으로 다시 맞춰야 한다.

---

## P1. 런타임과 패키지 판 묶임 — 막음

- **근거**
  - G1: Wagtail 8.1은 Python ≥3.11, Django 6.0은 3.12~3.14만 지원. 지금은 3.10.22.
  - G2: `requirements/base.txt:1` `Django>=4.0,<4.1`. Wagtail 8.1은 `Django>=5.2`를 요구함.
  - G3: Wagtail 2.16.3이 다른 패키지를 묶음: `Django<4.1`, `Pillow<10`, `django-taggit<3.0`, `beautifulsoup4<4.10`, `Willow<1.5`, `django-filter<22`, `draftjs-exporter<3.0`. Wagtail 8.1은 `django-taggit>=5,<7`, `modelcluster>=6.5`, `djangorestframework>=3.18`, `Willow[heif]>=1.11` 등을 요구함.
  - G4: Pillow 9.5.0에는 Python 3.12용 설치 파일이 없음(교안).
  - G6: `requirements/base.txt:5` `django-debug-toolbar<4`. 최신판은 `django>=5.2`를 요구하고, `urls.py:5,24`와 `settings/base.py:66,78`이 늘 불러옴.
- **영향:** 전체. 설치 자체가 안 됨.
- **완료 상태**
  - `.venv312`(Python 3.12)에 Wagtail 8.1.x, Django 6.0.x와 그에 맞는 의존성이 설치되어 있다.
  - `requirements/base.txt`의 판 범위가 이 설치와 맞다.
  - 새 설치 목록이 고정되어 있다(옛 `lock-2022.txt`와 별도).
- **확인 방법**
  - `py -3.12 ..\setup\kituv.py pip list -p .venv312`: wagtail · django · pillow 판을 본다.
  - `.\.venv312\Scripts\python.exe -c "import sys,django,wagtail; print(sys.version, django.__version__, wagtail.__version__)"`
  - `.\.venv312\Scripts\python.exe -m pip check`: 의존성 충돌이 없는지 본다(pip가 없으면 kituv로 같은 확인).
- **함께 풀 문제:** P2 · P3 · P4 · P5(묶음 ①). Pillow를 올리면 P14와도 이어진다.

## P2. `wagtail.core` 경로 제거 (코드 + 마이그레이션) — 막음

- **근거**
  - G11: 3.0에서 `wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail.urls`로 옮겨지고 5.0에서 `wagtail.core`가 없어짐. 해당 곳:
    - 모델: `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`
    - 그 밖: `urls.py:9`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`
  - G38: 마이그레이션 8개 파일이 `wagtail.core.blocks`(178곳)와 `wagtail.core.fields`(28곳)를 import함. `migrate`가 import 단계에서 멈춤.
  - 공식 안내: `wagtail updatemodulepaths`(3.0 노트). 마이그레이션까지 바꾸는지는 추측.
- **영향:** 전체(시작 실패), keep E(마이그레이션이 안 돌면 데이터 이전 불가).
- **완료 상태**
  - 저장소 어디에도 `wagtail.core`가 남지 않았다(마이그레이션 포함).
  - 새 판에서 `manage.py check`와 `migrate`가 import 오류 없이 돈다.
- **확인 방법**
  - `git grep -n "wagtail.core"`: 결과가 0줄이어야 한다.
  - `.\.venv312\Scripts\python.exe manage.py check`
  - DB 복사본으로 `.\.venv312\Scripts\python.exe manage.py migrate --plan`: import 오류가 나지 않는지 본다.
- **함께 풀 문제:** P1 · P3(묶음 ①), P9(마이그레이션 파일은 묶음 ②의 입구).

## P3. 옛 편집 패널 클래스 제거 — 막음

- **근거:** G12. `wagtail.admin.edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`은 3.0에서 `FieldPanel`로 통합되고 5.0에서 없어짐. 해당 곳: `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-8,14`, `locations/models.py:10,13`.
- **영향:** 전체. 관리자용 코드지만 모델 파일을 불러오는 순간 실패한다.
- **완료 상태**
  - 모델 파일이 새 판의 패널(`wagtail.admin.panels`의 `FieldPanel` 등)만 쓴다.
  - 서버가 시작된다.
  - 관리자 편집 화면이 열린다. 범위 밖이지만 모델이 맞는지 보는 확인이다.
- **확인 방법**
  - `git grep -nE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel"`: 0줄이어야 한다.
  - `.\.venv312\Scripts\python.exe manage.py check`
  - 서버를 켜고 `/admin/`에서 빵 페이지 하나의 편집 화면을 연다.
- **함께 풀 문제:** P1 · P2(묶음 ①).

## P4. modeladmin 제거 — 막음

- **근거:** G13. `wagtail.contrib.modeladmin`은 6.0에서 없어짐. `base/wagtail_hooks.py:1-2,71-72`, `settings/base.py:57`. `wagtail_hooks.py`는 시작할 때 자동으로 불린다. 대체는 외부 패키지 `wagtail-modeladmin`(8.1 지원 여부는 추측) 또는 SnippetViewSet.
- **영향:** 전체(시작 실패). 관리자 메뉴(빵 · 베이커리 그룹) 자체는 keep 범위 밖.
- **완료 상태**
  - `wagtail.contrib.modeladmin` import와 앱 등록이 없다.
  - 서버가 시작된다.
  - 관리자에서 같은 모델(빵 종류 · 원산지 · 재료 · People · FooterText)을 볼 수 있는지는 사람이 정한 대로 맞춘다.
- **확인 방법**
  - `git grep -n "modeladmin"`
  - `.\.venv312\Scripts\python.exe manage.py check`
  - 서버를 켜고 `/admin/` 메뉴를 확인한다.
- **함께 풀 문제:** P1(묶음 ①). **사람이 정할 것:** 외부 패키지를 쓸지, SnippetViewSet으로 바꿀지.

## P5. wagtailfontawesome과 공개 화면 아이콘 — 막음

- **근거**
  - G5: `wagtailfontawesome` 1.1.4의 `wagtail_hooks.py:2`가 `pkg_resources`를 import함. Python 3.12 가상환경에 setuptools가 없으면 실패한다(추측).
  - G5: 같은 파일 `:10-14`의 `wagtail.core.hooks` → `wagtail.wagtailcore` 대체 경로가 5.0 이후 둘 다 없어 시작이 실패함.
  - G5: 최신 1.2.1이 Wagtail 8을 지원하는지는 추측.
  - G29: `templates/includes/head.html:31` `{% fontawesome_css %}`.
  - G36: 공개 화면 아이콘(`templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11`)이 이 패키지의 CSS에 기댐.
- **영향:** keep A 아이콘(바닥글 GitHub · Twitter · wagtail.org, 브레드크럼 홈), 시작 실패 시 전체.
- **완료 상태**
  - 서버가 시작된다.
  - 바닥글 아이콘 3개와 브레드크럼의 집 아이콘이 원본과 같은 모양으로 보인다.
  - 아이콘 CSS 요청이 404가 아니다.
- **확인 방법**
  - 원본(`.venv`, 8040)과 새 판의 서버를 각각 켠다. 같은 페이지(`/about/`)의 바닥글과 브레드크럼을 나란히 보고, 개발자 도구 Network에서 `fontawesome.css`가 200인지 본다.
  - `.\.venv312\Scripts\python.exe manage.py findstatic wagtailfontawesome/css/fontawesome.css`(패키지를 유지한 경우)
- **함께 풀 문제:** P1(묶음 ①). **사람이 정할 것:** 패키지를 유지 · 교체할지, 아이콘 CSS를 정적 파일로 직접 둘지.

## P6. 검색 기록 `Query` 이동 — 막음

- **근거**
  - G14: `search/views.py:6` `from wagtail.search.models import Query`. 5.0에서 `wagtail.contrib.search_promotions.models`로 옮겨지고 6.0에서 `wagtail.search`에서 빠짐.
  - G14: `Query.get` · `add_hit`(`search/views.py:38-40`)이 8.1에 남았는지는 추측. `search_promotions` 앱은 이미 설치되어 있음(`settings/base.py:44`).
  - G39: 5.0에서 기존 기록을 옮기는 `copy_daily_hits_from_wagtailsearch`가 필요함.
- **영향:** keep B 검색(검색 화면을 열 때 import 오류), D 검색 기록(지금 3건).
- **완료 상태**
  - `/search/?q=bread`가 200이다.
  - 검색할 때마다 검색 기록의 조회 수가 오른다.
  - 기존 검색 기록 3건이 새 위치에 남아 있다.
- **확인 방법**
  - 테스트 DB에서 `/search/?q=bread`를 두 번 연다. 그 뒤 `.\.venv312\Scripts\python.exe manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print(Query.objects.count(), Query.get('bread').hits)"`로 조회 수가 2 올랐는지 본다(경로는 새 판 기준).
  - 원본 DB 복사본으로 이전한 뒤 검색 기록이 3건인지 센다.
- **함께 풀 문제:** P9(마이그레이션 · 데이터 이전), P7 · P8(묶음 ③).

## P7. 초기 데이터 fixture가 옛 모델을 담음 — 막음

- **근거:** G40. `base/fixtures/bakerydemo.json`에 `wagtailsearch.query` 3건과 `wagtailsearch.querydailyhits` 3건이 있음. 5.0에서 이 모델이 옮겨져 `load_initial_data`(`base/management/commands/load_initial_data.py:41`의 `loaddata`)가 실패할 것(추측).
- **영향:** 테스트 DB 구성(빈 DB에서 데이터를 채우는 유일한 길), keep E 데이터 수.
- **완료 상태**
  - 새 판의 빈 DB에서 `migrate` → `load_initial_data`가 오류 없이 끝난다.
  - 데이터 수가 keep E와 같다(공개 페이지 31 · 이미지 37 · 문서 0 · People 4 · Country 25 · BreadIngredient 5 · BreadType 18 · 폼 필드 5 · 블로그 태그 8종).
- **확인 방법**
  - 임시 DB로 `migrate` 뒤 `.\.venv312\Scripts\python.exe manage.py load_initial_data`
  - `manage.py shell`로 위 개수를 세서 keep E 표와 비교한다.
- **함께 풀 문제:** P6(묶음 ③). **사람이 정할 것:** fixture를 고칠지, 다른 방법(원본 DB 복사본 이전)을 기준으로 삼을지.

## P8. 검색 결과가 달라질 위험 — 위험

- **근거:** G15. dev 백엔드는 `wagtail.search.backends.database`(`settings/base.py:179-183`). Wagtail 8.1이 `modelsearch` 패키지를 새로 의존하므로 백엔드 경로나 결과 순서가 바뀔 수 있음(추측). 검색 뷰는 BlogPage · BreadPage · LocationPage를 따로 조회해서 합침(`search/views.py:17-31`).
- **영향:** keep B 검색(결과 목록, 종류 표시, 빈 상태 문구), keep C API `?search=bread`(지금 6건).
- **완료 상태**
  - 같은 검색어(예: `bread`, `yeast`, `london`, 없는 단어)에 대해 결과 페이지 집합과 건수가 원본과 같다.
  - API `?search=bread`가 6건이다.
  - 순서 차이를 허용할지는 사람이 정한다.
- **확인 방법**
  - 원본(8040)과 새 판에서 같은 검색어로 `/search/?q=…`를 열어 결과를 나란히 비교한다.
  - `/api/v2/pages/?search=bread`의 `meta.total_count`를 본다.
  - 테스트로 고정할 때는 테스트 DB에서 `update_index` 뒤에 돌린다.
- **함께 풀 문제:** P6(묶음 ③).

## P9. 마이그레이션 연쇄와 데이터 변환 — 위험

- **근거:** G39. 2.16 → 8.1 사이에 데이터 변환이 여러 번 있음:
  - 3.0: StreamField JSON 변환, 폼 `form_data` JSON 변환
  - 4.0: `PageRevision` → `Revision`
  - 5.0: 검색 기록 이동

  공식 문서는 한 판씩 올리기를 권하고, 한 번에 건너뛰어도 다 도는지는 추측.
- **영향:** keep E 데이터 수 전부, keep D 제출 기록 · 검색 기록.
- **완료 상태**
  - 원본 DB의 **복사본**에 새 판의 `migrate`가 끝까지 돈다.
  - 이전 뒤 데이터 수가 keep E 표와 같다(폼 제출 1 · 검색 기록 3 포함).
  - 원본 `bakerydemodb`는 바뀌지 않았다.
- **확인 방법**
  - `Copy-Item bakerydemodb ..\backup\bakerydemodb.migrate-test`
  - 복사본을 가리키게 한 뒤 `.\.venv312\Scripts\python.exe manage.py migrate`
  - `manage.py shell`로 keep E의 개수를 센다.
  - 원본의 해시가 그대로인지 `Get-FileHash bakerydemodb`로 본다.
- **함께 풀 문제:** P2(마이그레이션 파일 import), P6 · P10 · P11(묶음 ②). 한 번에 안 되면 LTS 경로(4.1 → 5.2 → 6.3 → 7.4 → 8.1)로 나눈다(AGENT.md 3절).

## P10. StreamField 본문의 JSON 전환 — 위험

- **근거**
  - G17: StreamField에 `use_json_field`가 없음. 3.0에서 추가해 마이그레이션해야 하고, 5.0에서 필수, 6.0부터는 무시됨. 해당 곳: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`.
  - G41: 본문이 DB에 `text` 타입으로 저장됨(`blog_blogpage.body`). SQLite 3.53.1은 JSON1을 지원함.
- **영향:** keep B 본문 블록 전체(제목 · 문단 · 이미지 `캡션 - 출처` · 인용). 홈 · About · 빵 · 지점 · 블로그 · 문의 페이지의 본문.
- **완료 상태**
  - 모든 페이지의 본문 블록 수와 종류가 이전 전과 같다(지금 블로그 문단 12 · 이미지 9 · 인용 1, 지점 제목 3 · 문단 9 등).
  - 화면에 나오는 본문 HTML이 원본과 같다.
- **확인 방법**
  - 이전 전후 DB에서 페이지마다 본문의 블록 타입 목록을 뽑아 비교한다(`manage.py shell`에서 `[b.block_type for b in page.specific.body]`).
  - 블로그 글 하나(`/blog/wild-yeast/`)와 지점 하나(`/locations/london/`)를 원본과 나란히 연다.
- **함께 풀 문제:** P9(묶음 ②).

## P11. 문의 폼 제출 · 메일 · 기록 — 위험

- **근거**
  - G24: 3.0부터 보내는 사람 · 받는 사람 주소를 검사함(지금 `you@example.com` · `us@example.com`). `form_data`가 JSONField로 바뀜. 8.0에서 제출 목록 뷰 API가 바뀜(관리자). Django 6.0 메일 API 변경이 발송에 영향이 있는지는 추측. 근거 위치: `base/models.py:330-366`.
  - G41: 기존 제출 1건의 `form_data`가 `text` 타입.
- **영향**
  - keep B 문의 폼: 필드 5개, 필수 표시, 이메일 형식 검사, CSRF, 감사 화면
  - keep D: 제출 기록, 메일(보내는 사람 · 받는 사람 · 제목 `Contact message from Wagtail Demo site` · 본문)
- **완료 상태**
  - `/contact-us/`에 올바른 값을 보내면 감사 화면이 나온다.
  - 제출 기록이 1건 늘고, 콘솔에 같은 형식의 메일이 찍힌다.
  - 잘못된 이메일은 오류가 표시되고, 기존 제출 1건을 이전 뒤에도 읽을 수 있다.
- **확인 방법**
  - 새 판 서버(dev는 콘솔 메일)에서 폼을 직접 제출하고, 서버 창에 찍힌 메일의 From · To · Subject · 본문을 원본에서 같은 제출을 했을 때와 비교한다.
  - `/admin/forms/`에서 제출 목록을 본다.
  - 원본에서 제출하면 기록이 쌓이니 **원본 DB가 아니라 복사본**으로 한다.
- **함께 풀 문제:** P9(묶음 ②).

## P12. API v2 응답이 달라질 위험 — 위험

- **근거:** G26. 8.1에서 v2는 그대로지만 8.2부터 경고, 9.0에서 제거 예정. 최대 20건 기본값, 응답 키, `find` 동작이 그대로인지는 문서에 없음(추측). 8.0에서 v2 리치텍스트 직렬화가 바뀜. 근거 위치: `api.py:1-15`.
- **영향:** keep C API 전부
  - `/api/v2/pages/` 30건, 기본 20건, `limit=50` → 400 `limit cannot be higher than 20`
  - `meta` 키 6개, `find` → 302, 이미지 37건과 상세 키, 문서 0건, 없는 id → 404
  - 공개 필드가 없음(본문 비노출)
- **완료 상태:** keep C의 값이 새 판에서도 모두 같다. 키가 **더 생기거나** 본문이 노출되면 실패로 본다.
- **확인 방법**
  - 원본(8040)과 새 판에서 아래 주소를 열어 JSON을 비교한다(브라우저 또는 `Invoke-RestMethod`).
    - `/api/v2/pages/`
    - `/api/v2/pages/?limit=50`
    - `/api/v2/pages/?limit=20&offset=20`
    - `/api/v2/pages/find/?html_path=/breads/`
    - `/api/v2/images/`, `/api/v2/images/<id>/`
    - `/api/v2/documents/`
    - `/api/v2/pages/99999/`
- **함께 풀 문제:** P1(DRF · Wagtail 판).

## P13. 사이트맵 출력이 달라질 위험 — 위험

- **근거:** G27. 8.1에서 `WAGTAIL_I18N_ENABLED=True`(`settings/base.py:189-191`)이면 모든 로케일 페이지와 대체 링크를 넣음. 로케일이 `en` 하나라 실제 출력이 바뀌는지는 추측.
- **영향:** keep B `sitemap.xml`(200, 공개 페이지 URL 목록).
- **완료 상태:** `/sitemap.xml`이 200이고, `<loc>` 목록(개수와 주소)이 원본과 같다. 대체 링크가 생기면 허용할지 사람이 정한다.
- **확인 방법:** 원본과 새 판의 `/sitemap.xml`을 저장해 `<loc>` 줄을 비교한다(`Compare-Object`).
- **함께 풀 문제:** 없음.

## P14. 이미지 축소본이 달라질 위험 — 위험

- **근거:** G30. `{% image %}` 필터 문법은 유지됨(추측). 원본 이미지가 jpg · jpeg · JPG · png뿐이라 8.0의 AVIF · WebP 변환 변경은 해당 없음. Pillow 9.5 → 최신으로 바뀌면서 축소본의 파일 이름, 해시, 품질이 달라질 수 있음(추측).
- **영향:** keep B 모든 이미지(히어로 1920×600, 카드 썸네일, 갤러리 285×200, 작성자 50×50, 본문 이미지 600×600), keep D 축소본.
- **완료 상태:** 모든 공개 화면의 이미지가 200으로 열리고, 축소본 크기(가로 × 세로)가 원본과 같다. 파일 이름이 달라지는 것은 허용한다(캐시).
- **확인 방법**
  - 원본과 새 판에서 `/`, `/breads/`, `/gallery/`, `/blog/wild-yeast/`를 열고, 개발자 도구에서 이미지 요청이 모두 200인지, 이미지 크기가 같은지 본다.
- **함께 풀 문제:** P1(Pillow 판).

## P15. 편집 막대(userbar)가 달라질 위험 — 위험

- **근거:** G31. 8.0에서 userbar 훅 인자와 항목 API가 바뀜. 이 저장소는 훅을 쓰지 않음. 모양과 위치가 바뀌는지는 추측. 위치: `templates/base.html:8`.
- **영향:** keep A 로그인한 편집자에게 보이는 편집 막대.
- **완료 상태:** 관리자로 로그인한 채 공개 페이지를 열면 편집 막대가 뜨고, 「이 페이지 편집」으로 해당 페이지의 편집 화면이 열린다. 로그아웃 상태에서는 보이지 않는다.
- **확인 방법:** 새 판에서 `/admin/`에 로그인한 뒤 `/about/`을 열어 막대를 누른다. 로그아웃 뒤 다시 본다.
- **함께 풀 문제:** 없음.

---

## 올리지 않은 줄

| gap 줄 | 항목 | 올리지 않은 이유 |
|---|---|---|
| G7 | django-dotenv 1.4.1 | 의존성이 없고 표준 라이브러리만 써서 막지도 깨지도 않음(🟢) |
| G8 | 운영용 `requirements/production.txt` | 운영 배포 전용이라 keep 범위(dev의 유저 화면 · API)의 기능을 깨뜨리지 않음. 운영 배포를 범위에 넣으면 별도 문제로 올린다 |
| G9 | `runtime.txt` · `Dockerfile` Python 판 | 배포 이미지 표기라 로컬 판 올리기를 막지 않고 keep 기능과 무관함 |
| G10 | 2022 설치 목록 `lock-2022.txt` | 문제가 아니라 작업 산출물(새 고정 목록)이라서. P1의 완료 상태에 포함함 |
| G16 | 운영 ES5 검색 설정 | 운영에서 `ELASTICSEARCH_ENDPOINT`가 있을 때만 쓰여 dev 경로와 keep 기능에 영향이 없음 |
| G18 | `@route` 데코레이터 | 4.0부터 `re_path`로 넘겨 계속 동작하고 제거 일정이 없음(🟢). 태그 목록은 테스트로 지킨다 |
| G19 | `Site.find_for_request` | 릴리스 노트에 변경 기록이 없음(🟢 추측). 상단 메뉴는 테스트로 지킨다 |
| G20 | `FieldPanel('title')` | 관리자의 slug 자동 채움에만 영향, keep 범위 밖 |
| G21 | `BASE_URL` | 관리자 알림 메일의 링크에만 쓰임. API 절대 주소는 Site 레코드 기준이라 keep C에 영향 없음(추측) |
| G22 | `USE_L10N` · `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` | `USE_L10N`은 무시될 뿐이고, 저장소 설정은 `production.py`에만 있어 dev 화면에 영향 없음 |
| G23 | `DEFAULT_AUTO_FIELD` | `AutoField`로 명시되어 Django 6.0 기본값 변경과 무관함(🟢) |
| G25 | 지점 영업 판단 `datetime.now()` | 판 올리기와 무관함. 대신 테스트를 쓸 때 시간을 고정해야 한다는 주의점(2단계에서 반영) |
| G28 | 리디렉트 | 8.1은 관리자의 자동 생성 규칙만 바꿈. 미들웨어 동작은 같음(🟢) |
| G29 | `{% load %}` 라이브러리 | 코어 라이브러리는 이름이 유지되고(추측), 남는 `wagtailfontawesome`은 P5에 합침 |
| G32 | `self.get_verbose_name` body 클래스 | 변경 기록 없음(🟢 추측) |
| G33 | 폼 수동 렌더링 | Django 5.0 div 기본 렌더링은 자동 출력에만 적용되어 영향이 작음(🟢). 폼 동작은 P11에서 확인한다 |
| G34 | jQuery 1.12.4 · bootstrap.js 3.3.7 | 판 올리기로는 깨지지 않는 정적 파일이라 올리기를 막지 않음. 프런트를 교체하기로 하면 그때 모바일 메뉴(keep A) 문제로 따로 올린다 |
| G35 | IE용 html5shiv · respond | 현행 브라우저에서 무시됨(🟢) |
| G36 | FontAwesome 글꼴 아이콘 | P5에 합침 |
| G37 | Google Maps 스크립트 | 판 올리기와 무관함. API 키 상태는 확인 못 했지만(추측) 올리기 전후가 같다 |
| G41 | 본문 · 폼 값 텍스트 저장 | P10(본문)과 P11(form_data)에 나눠 합침 |
| G42 | 이미지 축소본 캐시 | 판을 올리면 새로 만들어지는 캐시라 막지도 깨지도 않음(🟢). 화면 쪽 위험은 P14 |
