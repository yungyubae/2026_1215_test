# 올리기를 막는 것과 깨질 위험 — Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 → Wagtail 8.1 · Django 6 · Python 3.12

- 작성: 2026-12-15. 고치지도 설치하지도 않고 조사만 했다.
- 읽은 것: `notes/request.md`(빈 파일, 0바이트라 요청 쪽은 대조하지 못함) · `notes/keep.md` · `requirements/` · `bakerydemo/`
- 확인 방법: 설치된 판(`py -3.12 ..\setup\kituv.py pip list -p .venv`), 설치된 패키지의 요구 범위(`.venv` 안의 METADATA), PyPI의 최신판 요구 범위, 코드 검색, DB 읽기 전용 조회
- 공식 문서: Wagtail 「Upgrading Wagtail」 지원 표(https://docs.wagtail.org/en/stable/releases/upgrading.html), Wagtail 릴리스 노트 3.0 · 4.0 · 5.0 · 6.0 · 7.0 · 8.0 · 8.1, Django 릴리스 노트 4.1 · 4.2 · 5.0 · 5.1 · 5.2 · 6.0
- 판정: 🔴 막음(이대로는 설치나 시작이 안 됨) · 🟠 위험(돌기는 하지만 기능이나 데이터가 바뀔 수 있음) · 🟢 영향 없음으로 봄. 직접 확인하지 못한 것은 「추측」.
- 근거 열: 「설치」는 설치된 패키지가 선언한 요구 범위, 「PyPI」는 PyPI에 올라온 최신판 정보. 파일 경로는 따로 적지 않으면 `bakerydemo/` 아래.

## 요약

- **패키지:** 8.1로 가려면 Wagtail 2.16.3의 판 묶음을 모두 풀어야 한다(3번).
- **코드:** 사이트가 아예 시작하지 않게 만드는 것이 셋이다. `wagtail.core` 제거(5.0, 11번), 옛 편집 패널 클래스 제거(5.0, 12번), modeladmin 제거(6.0, 13번). 관리자 코드여도 시작 단계에서 터지므로 keep.md의 모든 화면과 API에 영향을 준다.
- **데이터:** 마이그레이션 파일(38번)과 초기 데이터 fixture(40번)도 막는다.
- **경로:** 막는 것이 2.16 → 3.0 → 5.0 → 6.0에 걸쳐 있다. 한 번에 올리다 막히면 LTS를 거치는 경로(4.1 → 5.2 → 6.3 → 7.4 → 8.1)로 나눈다.

## 지원 표 (공식 문서에서 이번 경로에 필요한 줄)

| Wagtail | Django | Python | LTS |
|---|---|---|---|
| 2.16 | 3.2, 4.0 | 3.7–3.10 | |
| 4.1 | 3.2, 4.0, 4.1 | 3.7–3.11 | LTS |
| 5.0 | 3.2, 4.1, 4.2 | 3.7–3.11 | |
| 5.2 | 3.2, 4.1, 4.2, 5.0 | 3.8–3.12 | LTS |
| 6.3 | 4.2, 5.0, 5.1, 5.2 | 3.9–3.13 | LTS |
| 7.2 | 4.2, 5.1, 5.2, 6.0 | 3.10–3.14 | |
| 7.4 | 5.2, 6.0 | 3.10–3.14 | LTS |
| 8.1 | 5.2, 6.0, 6.1 | 3.11–3.15 | |

## 막는 것과 위험

| # | 구분 | 항목 | 판정 | 요구 범위와 내용 | 근거 | 영향받는 keep 기능 |
|---|---|---|---|---|---|---|
| 1 | 패키지 | Python 3.10.22 | 🔴 | Wagtail 8.1은 Python ≥3.11, Django 6.0은 3.12~3.14만 지원 | 지원 표, PyPI wagtail 8.1.1 `>=3.11`, Django 6.0 노트 | 전체 |
| 2 | 패키지 | Django 4.0.10 (`requirements/base.txt:1` `>=4.0,<4.1`) | 🔴 | Wagtail 8.1은 Django 5.2·6.0·6.1을 요구하고, Django 6.0을 지원하는 Wagtail은 7.2부터. Wagtail 5.0은 Django 4.0 지원을 끊음 | 지원 표, PyPI `Django>=5.2` | 전체 |
| 3 | 패키지 | Wagtail 2.16.3 (`requirements/base.txt:3` `>=2.16,<2.17`) | 🔴 | 2.16.3이 다른 패키지를 묶음: `Django<4.1`, `Pillow<10`, `django-taggit<3.0`, `beautifulsoup4<4.10`, `Willow<1.5`, `django-filter<22`, `draftjs-exporter<3.0`. 8.1은 반대로 `django-taggit>=5,<7`, `modelcluster>=6.5`, `treebeard>=4.8`, `djangorestframework>=3.18`, `Willow[heif]>=1.11`, `bs4>=4.13.3`, `draftjs_exporter>=7.3`을 요구하고 `django-ninja`, `pydantic`, `django-tasks`, `modelsearch`, `laces`, `swapper`가 새로 생김 | 설치 METADATA, PyPI wagtail 8.1.1 | 전체 |
| 4 | 패키지 | Pillow 9.5.0 | 🔴 | Wagtail 2.16이 `<10`으로 묶음. 교안 기준 Python 3.12용 설치 파일이 없음 | 설치 METADATA, 교안 「겪는 문제」 | 이미지가 들어간 모든 화면, 축소본(D) |
| 5 | 패키지 | wagtailfontawesome 1.1.4 (`requirements/base.txt:4` `<1.2`) | 🔴 | ① `wagtail_hooks.py:2` `from pkg_resources import ...`: Python 3.12 가상환경에는 setuptools가 기본으로 없어서 import가 실패할 수 있음(추측). ② `:10-14` `wagtail.core.hooks`가 실패하면 `wagtail.wagtailcore`로 넘어가는데, 5.0 이후에는 둘 다 없어 사이트 시작이 실패함. 최신 1.2.1이 Wagtail 8을 지원하는지는 확인 못 함(추측) | 설치 패키지 소스, PyPI 1.2.1(요구 범위 `wagtail>=1.4`만 적힘), Wagtail 5.0 노트(core 제거) | A 아이콘(`{% fontawesome_css %}` `templates/includes/head.html:31`, 바닥글·브레드크럼의 `fa-*`) |
| 6 | 패키지 | django-debug-toolbar 3.8.1 (`requirements/base.txt:5` `<4`) | 🔴 | 최신 9.0은 `django>=5.2`를 요구하므로 `<4` 고정을 풀어야 함. 3.x가 Django 6에서 도는지는 확인 못 함(추측). `urls.py:5,24`와 MIDDLEWARE가 늘 불러옴 | PyPI, `settings/base.py:66,78` | 시작 실패 시 전체 |
| 7 | 패키지 | django-dotenv 1.4.1 | 🟢 | 의존성이 없고 표준 라이브러리만 씀 | 설치 METADATA, `dotenv.py` import 목록 | 없음 |
| 8 | 패키지 | 운영용 `requirements/production.txt` | 🟠 | 아래 다섯 묶음이 모두 2019년 무렵 판이고 Python 3.12·Django 6 지원은 확인 못 함(추측). 로컬 dev 화면에는 영향 없음 | `requirements/production.txt`, PyPI 최신판 | 운영 배포 |
| | | ↳ Elasticsearch | | `elasticsearch==5.5.3`. Wagtail 6.0에서 ES5 백엔드가 없어짐 | Wagtail 6.0 노트 | |
| | | ↳ 정적 파일 | | `whitenoise<5.1` | | |
| | | ↳ 클라우드 저장소 | | `django-storages<1.9`, `boto3==1.9.189`, `botocore<1.13`, `google-cloud-storage==1.20.0` | | |
| | | ↳ 캐시·DB 설정 | | `django-redis==5.2.0`(최신 7.0은 `Django>=5.2,<7`), `dj-database-url==0.4.1` | PyPI | |
| | | ↳ 서버 | | `uwsgi`는 Windows에서 빌드되지 않음 | | |
| 9 | 패키지 | 실행 환경 표기 | 🟠 | `runtime.txt` python-3.10.2, `Dockerfile:1` `python:3.9-slim`. 판을 올려도 배포 이미지는 옛 Python 그대로 남음 | 파일 내용(저장소 루트) | 운영 배포 |
| 10 | 패키지 | 2022 설치 목록 | 🟠 | `../setup/lock-2022.txt`(38개)는 2.16 기준이라 새 환경에 재사용할 수 없음. 새 고정 목록이 필요함 | 교안 「멈춘 버전」 | 기준점 비교 |
| 11 | 코드 | `wagtail.core.*` import | 🔴 | 3.0에서 `wagtail.models`·`wagtail.fields`·`wagtail.blocks`·`wagtail.urls`로 옮겨졌고 5.0에서 `wagtail.core`가 없어짐. 3.0 노트는 `wagtail updatemodulepaths`로 자동 변환을 안내함 | `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `urls.py:9`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60` | 전체(시작 실패) |
| 12 | 코드 | 옛 편집 패널 클래스 | 🔴 | 3.0에서 `FieldPanel`로 통합되고 5.0에서 없어짐. 대상: `wagtail.admin.edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `PageChooserPanel`(그대로 둘 수도 있음). 모델 파일을 불러오다 실패함 | `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-8,14`, `locations/models.py:10,13` | 전체(시작 실패) |
| 13 | 코드 | `wagtail.contrib.modeladmin` | 🔴 | 6.0에서 없어짐. 대체: 외부 패키지 `wagtail-modeladmin`(8.1 지원 여부는 추측) 또는 SnippetViewSet. `wagtail_hooks.py`는 시작할 때 자동으로 불려서 관리자 기능이어도 사이트 전체가 멈춤 | `base/wagtail_hooks.py:1-2,71-72`, `settings/base.py:57`, Wagtail 6.0 노트 | 전체(시작 실패). 관리자 메뉴 자체는 범위 밖 |
| 14 | 코드 | 검색 기록 `Query` | 🔴 | `from wagtail.search.models import Query`: 5.0에서 `wagtail.contrib.search_promotions.models`로 옮겨지고 6.0에서 `wagtail.search`에서 빠짐. `Query.get`과 `add_hit`이 8.1에 남았는지는 문서에서 못 찾음(추측: 남아 있음). `search_promotions` 앱은 이미 설치되어 있음 | `search/views.py:6,38-40`, `settings/base.py:44`, 5.0·6.0 노트 | B 검색, D 검색 기록 |
| 15 | 코드 | 검색 백엔드 | 🟠 | dev는 `wagtail.search.backends.database`. 8.1이 `modelsearch` 패키지를 새로 의존하므로 백엔드 경로나 결과 순서가 바뀔 수 있음(추측). DB 검색은 지금처럼 BlogPage·BreadPage·LocationPage를 따로 조회해서 합침 | `settings/base.py:179-183`, `search/views.py:17-31`, PyPI 의존성 | B 검색 결과·건수, C API `?search=bread` 6건 |
| 16 | 코드 | 운영 ES5 설정 | 🔴(운영만) | `wagtail.search.backends.elasticsearch5`는 6.0에서 없어짐. `from elasticsearch import RequestsHttpConnection`은 새 클라이언트에 없음(추측) | `settings/production.py:51-54`, 6.0 노트 | 운영 검색 |
| 17 | 코드 | StreamField에 `use_json_field` 없음 | 🟠 | 3.0에서 추가하고 마이그레이션해야 하고, 5.0에서 필수, 6.0부터는 무시됨. 텍스트로 저장된 본문이 JSON으로 바뀜(41번 참고) | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | B 본문 블록 전체 |
| 18 | 코드 | `@route` 데코레이터 | 🟢 | 4.0부터 `re_path`로 넘겨 계속 동작하고 제거 일정 없음 | `blog/models.py:181-182`, 4.0 노트 | B 태그 목록과 302 |
| 19 | 코드 | `Site.find_for_request` | 🟢 추측 | 릴리스 노트에 변경 기록이 없음 | `base/templatetags/navigation_tags.py:17` | A 상단 메뉴 |
| 20 | 코드 | `FieldPanel('title')` | 🟢(관리자) | 5.0.2부터 `TitleFieldPanel` 권장. 이것은 slug 자동 채움에만 영향 | `breads/models.py:76`, `locations/models.py:167` | 범위 밖 |
| 21 | 코드 | `BASE_URL` | 🟠 | 3.0에서 `WAGTAILADMIN_BASE_URL`로 바뀌고 5.0부터 인식하지 않음. 관리자 알림 메일의 링크에 쓰임. API 절대 주소는 Site 레코드 기준이라 영향 없음(추측) | `settings/dev.py:8`, `settings/production.py:34` | C 절대 주소(영향 없을 것으로 봄) |
| 22 | 코드 | Django 설정 | 🟠 | `USE_L10N`은 Django 5.0에서 없어져 무시됨. `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE`는 5.1에서 없어짐(→ `STORAGES`). 운영에서 WhiteNoise와 S3/GCS 저장소가 **조용히 꺼짐** | `settings/base.py:152`, `settings/production.py:92,101,110`, Django 5.0·5.1 노트 | 운영 정적 파일과 이미지 |
| 23 | 코드 | `DEFAULT_AUTO_FIELD` | 🟢 | `AutoField`로 명시되어 있어 Django 6.0의 기본값 변경(BigAutoField)과 무관함 | `settings/base.py:91`, Django 6.0 노트 | E 데이터 |
| 24 | 코드 | 문의 폼 | 🟠 | 3.0부터 보내는 사람·받는 사람 주소를 검사하고(지금 `you@example.com`·`us@example.com`이라 통과), `form_data`가 JSONField로 바뀜. 8.0에서 제출 목록 뷰 API가 바뀜(관리자). Django 6.0 메일 API 변경이 발송에 영향이 있는지는 추측 | `base/models.py:330-366`, DB `base_formpage`, 3.0·8.0·8.1 노트 | B 문의 제출, D 제출 기록·메일 |
| 25 | 코드 | 지점 영업 판단 | 🟢 추측 | `datetime.now()`(시간대 무시)는 판 올리기와 무관함. 다만 시간을 고정하지 않으면 테스트 결과가 실행 시각에 따라 달라짐 | `locations/models.py:185-197` | B 영업 문구 |
| 26 | 코드 | API v2 | 🟠 | 8.1에서 v2는 그대로지만 8.2부터 경고, 9.0에서 제거 예정. 최대 20건 기본값, 응답 키, `find` 동작이 그대로인지는 문서에 없음(추측). 8.0에서 v2 리치텍스트 직렬화가 바뀜(지금 `api_fields`가 없어 영향 없을 것으로 봄) | `api.py:1-15`, 7.0·8.0·8.1 노트 | C API 전부(건수, 키, limit 400 문구, find 302) |
| 27 | 코드 | 사이트맵 | 🟠 | 8.1에서 `WAGTAIL_I18N_ENABLED=True`이면 모든 로케일 페이지와 대체 링크를 넣음. 로케일이 `en` 하나라 실제 출력이 바뀌는지는 추측 | `settings/base.py:189-191`, 8.1 노트 | B `sitemap.xml` |
| 28 | 코드 | 리디렉트 | 🟢 | 8.1은 자동 생성 규칙만 바꿈(관리자). 미들웨어 동작은 같음. 지금 등록 0건 | `settings/base.py:87`, 8.1 노트 | A 리디렉트 |
| 29 | 템플릿 | `{% load %}` 라이브러리 | 🟠 | `wagtailcore_tags`·`wagtailimages_tags`·`wagtailuserbar`는 이름이 유지됨(추측). `wagtailfontawesome`(1곳)은 5번 줄 패키지에 달려 있음 | `templates/` 전체(`wagtailcore_tags` 15곳, `wagtailimages_tags` 17곳), `templates/includes/head.html:31` | A 아이콘 |
| 30 | 템플릿 | `{% image %}` 축소본 | 🟠 | 이미지 필터 문법은 유지됨(추측). 8.0부터 AVIF·WebP를 PNG로 바꾸지 않지만 원본이 jpg·jpeg·JPG·png뿐이라 해당 없음. 축소본 파일 이름이나 해시 규칙이 바뀌는지는 추측 | `base/fixtures/media/original_images/` 39개 확장자, 8.0 노트 | B 모든 이미지, D 축소본 |
| 31 | 템플릿 | `wagtailuserbar` | 🟠 | 8.0에서 userbar 훅 인자와 항목 API가 바뀜. 이 저장소는 훅을 쓰지 않음. 모양과 위치가 바뀌는지는 추측 | `templates/base.html:8`, 8.0 노트 | A 편집 막대 |
| 32 | 템플릿 | `self.get_verbose_name` body 클래스 | 🟢 추측 | 변경 기록 없음 | `templates/base.html:7` | A body 클래스 |
| 33 | 템플릿 | 폼 수동 렌더링 | 🟢 | Django 5.0의 div 기본 렌더링은 `as_p`·`as_div` 같은 자동 출력에만 적용됨. 이 폼은 필드를 하나씩 출력해서 영향이 적음. 다만 위젯 HTML 속성(`required`, `aria-*`)이 달라질 수 있음(추측) | `templates/base/form_page.html:27-51`, Django 4.1·5.0·6.0 노트 | B 문의 폼 모양 |
| 34 | 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 | 🟠 | 판 올리기와는 무관한 정적 파일이라 올리기를 막지는 않음. 다만 모바일 메뉴가 여기에 기대고 있고, 지원이 끝난 JS임 | `templates/base.html:42-43`, `templates/includes/header.html:8,23` | A 모바일 메뉴 |
| 35 | 프런트 | IE용 html5shiv · respond, `<!--[if lt IE]-->` | 🟢 | 현행 브라우저에서는 무시됨 | `templates/includes/head.html:4,45-47`, `templates/500.html:2` | 없음 |
| 36 | 프런트 | FontAwesome 글꼴 아이콘 | 🔴(5번 줄에 달림) | Wagtail 6.0이 관리자 아이콘 글꼴을 없앴지만 공개 화면은 wagtailfontawesome의 CSS를 씀. 패키지를 빼면 바닥글·브레드크럼 아이콘이 사라짐 | `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11`, 6.0 노트 | A 아이콘, 바닥글 링크 |
| 37 | 프런트 | Google Maps 스크립트 | 🟢 추측 | 판 올리기와 무관함. API 키 제한이나 만료 여부는 확인 못 함 | `templates/locations/location_page.html:89-109`, `settings/base.py:176` | C 지도 |
| 38 | 데이터 | 마이그레이션 파일 8개가 `wagtail.core.blocks/fields`를 import | 🔴 | 5.0 이후 `migrate` 단계에서 import 오류. 마이그레이션 파일도 경로를 바꿔야 함(updatemodulepaths가 마이그레이션까지 처리하는지는 추측) | `*/migrations/*.py` 8개(`wagtail.core.blocks` 178곳, `.fields` 28곳) | E 데이터 전체 |
| 39 | 데이터 | 2.16 → 8.1 마이그레이션 연쇄 | 🟠 | 3.0 StreamField JSON 변환, 3.0 폼 `form_data` JSON 변환, 4.0 `PageRevision`→`Revision`, 5.0 검색 기록 이동(`copy_daily_hits_from_wagtailsearch`). 공식 문서는 한 판씩 올리기를 권함. 한 번에 건너뛰어도 마이그레이션이 다 도는지는 추측 | 3.0·4.0·5.0 노트, 「Upgrading Wagtail」 | E 페이지·이미지 수, D 제출 기록·검색 기록 |
| 40 | 데이터 | 초기 데이터 fixture | 🔴 | `bakerydemo.json`에 `wagtailsearch.query` 3건과 `wagtailsearch.querydailyhits` 3건이 있음. 5.0에서 이 모델이 `search_promotions`로 옮겨져 `load_initial_data`(`loaddata`)가 실패할 것(추측) | `base/fixtures/bakerydemo.json` 모델 목록, `base/management/commands/load_initial_data.py:41` | 테스트 DB 구성, E 데이터 |
| 41 | 데이터 | 본문·폼 값이 텍스트로 저장됨 | 🟠 | `blog_blogpage.body`와 `wagtailforms_formsubmission.form_data`가 `text` 타입. JSON 변환 마이그레이션 뒤 내용이 같은지 비교해야 함. SQLite 3.53.1은 JSON1을 지원함 | DB `typeof()` 결과, `sqlite3.sqlite_version` | B 본문 블록, D 제출 기록 |
| 42 | 데이터 | 이미지 축소본 캐시 | 🟢 | 판을 올리면 새로 만들어짐. 지금 51행. 원본 파일은 그대로 | DB `wagtailimages_rendition` | D 축소본 |

## keep.md 기능별 위험 요약

- **시작만 되면 영향이 작다고 본 것:** 상단 메뉴, 브레드크럼, 태그 목록과 302, 주소 끝 `/` 보정, 리디렉트, 지도, 영업 문구, 정렬과 쪽 나누기.
- **다시 확인해야 할 것:** 검색(14·15번), API(26번), 사이트맵(27번), 본문 블록(17·41번), 문의 제출과 기록(24·39번), 아이콘(5·36번), 모바일 메뉴(34번).
