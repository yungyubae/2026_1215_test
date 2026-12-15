# 유지할 기능 체크리스트 — 판 올리기(Wagtail 8.1 · Django 6 · Python 3.12) 동안 깨지면 안 되는 것

- 범위: **유저가 쓰는 화면**, **외부 연동 API**, **화면에 바로 안 보이는 결과**(보낸 문의 등). 관리자 편집 기능, 배포 설정은 범위 밖.
- 근거: 2026-12-15, 원본(`legacy-start`, Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)의 코드를 읽고(`urls.py` · `api.py` → 앱별 `models.py` → `templates/`), 실제 응답을 Django 테스트 클라이언트로 확인했다(Host `localhost`). 아래 값이 테스트의 기대값이다. 근거는 `bakerydemo/` 아래 파일:줄.
- `notes/request.md`는 빈 파일이라(2026-12-15 기준 0바이트) 거기서 가져와 합칠 「유지할 기능」은 없었다. 요청 문장(「유저 화면과 외부 연동 API, 반드시 유지할 기능」)을 기준으로 삼았다. request.md가 채워지면 다시 대조한다.
- 2차 대조(코드 전수)에서 더한 항목에는 `(+)`를 붙였다.

## A. 공통 레이아웃 (모든 유저 화면)

- [ ] 상단 메뉴: 홈 바로 아래 페이지 중 메뉴 표시가 켜진 것(Breads · Locations · Blog · Gallery · Contact Us · About)이 나온다. 하위 메뉴가 있으면 펼침 목록이 나온다
- [ ] (+) 현재 메뉴 강조: 지금 페이지와 그 상위 메뉴 항목에 `active` 클래스 — `base/templatetags/navigation_tags.py:48`, `templates/tags/top_menu.html:5`
- [ ] 모바일 메뉴(☰): 좁은 화면에서 버튼(`aria-label="Mobile menu"`)을 누르면 `#main-navigation`이 열리고 닫힌다. **지금은 jQuery 1.12.4와 bootstrap.js 3.3.7에 기대므로 JS를 바꿀 때 가장 깨지기 쉽다** — `templates/includes/header.html:8,23`, `templates/base.html:42-43`
- [ ] 머리 검색창: `/search`로 GET, 파라미터 이름은 `q` — `templates/includes/header.html:15-16`
- [ ] (+) 주소 끝 `/` 자동 보정: `/breads` → `/breads/` 301. **머리 검색창은 `/search`(끝에 `/` 없음)로 보내므로 이 301(`/search?q=x` → `/search/?q=x`)에 기대어 검색이 된다** — `templates/includes/header.html:15`, `settings/base.py:81`(CommonMiddleware)
- [ ] 브레드크럼: 홈부터 현재 페이지까지 경로가 나온다(홈 화면 제외) — `navigation_tags.py:80-91`
- [ ] 바닥글: 스니펫 FooterText(1건)의 글이 나온다 — `navigation_tags.py:95-102`
- [ ] (+) 바닥글 외부 링크 3개: GitHub · Twitter · wagtail.org — `templates/includes/footer.html:8,16,24`
- [ ] 메시지 영역: 안내 메시지가 나온다(예: 없는 블로그 태그로 갔을 때) — `templates/includes/messages.html:1-5`
- [ ] 아이콘이 화면에 보인다(FontAwesome 글꼴, glyphicon) — `templates/includes/head.html:31`
- [ ] (+) 브라우저 탭 제목과 검색엔진용 설명: `seo_title`이 있으면 그것, 없으면 `title`. `meta description`에 `search_description` — `templates/includes/head.html:12-23`
- [ ] (+) 페이지 종류별 body 클래스 `template-<페이지 종류>`(CSS가 기댄다) — `templates/base.html:7`
- [ ] (+) 로그인한 편집자에게 공개 화면 위 편집 막대(userbar)가 뜬다 — `templates/base.html:8`
- [ ] (+) 리디렉트: 관리자에서 등록한 옛 주소 → 새 주소로 이동(지금 등록 0건) — `settings/base.py:87`(RedirectMiddleware)
- [ ] 404: 없는 주소는 404 상태와 사이트 디자인을 입힌 `404.html`

## B. 페이지별 화면 (모두 200)

| 주소 | 페이지 종류 | 지켜야 할 것 | 근거 |
|---|---|---|---|
| `/` | HomePage | 히어로(이미지·문구·버튼), 홍보 영역(promo), 본문, 추천 섹션 1~3(하위 페이지 카드) | `templates/base/home_page.html` |
| `/` | (+) | 히어로 버튼은 `hero_cta_link`로 가는 링크, 링크가 없으면 글자만 | `home_page.html:15-20` |
| `/` | (+) | 추천 섹션 카드 수: 1번 최대 4개 · 2번 최대 3개(소개 15단어) · 3번 최대 6개 | `home_page.html:43,83,92,108` |
| `/about/` | StandardPage | 소개 글, 이미지, 본문 블록(StreamField) | `templates/base/standard_page.html` |
| `/breads/` | BreadsIndexPage | 빵 카드 목록(11개, 페이지당 12개라 1쪽). `?page=2`처럼 범위 밖이면 마지막 쪽(200) | `breads/models.py:195-204` |
| `/breads/` | (+) | 정렬: 최근 게시 순(`-first_published_at`). 카드에 원산지(Origin) · 빵 종류(Type) | `breads/models.py:182-184`, `breads_index_page.html:27-31` |
| `/breads/<slug>/` ×11 | BreadPage | 이름, 이미지, 소개, 원산지(Country), 빵 종류(BreadType), 재료(BreadIngredient) 목록, 본문 블록 | `templates/breads/bread_page.html` |
| `/locations/` | LocationsIndexPage | 지점 카드 목록(6개: New York · Reykjavik · London · Wellington · Hofn · Akranes) | `locations/models.py:114-119` |
| `/locations/` | (+) | 정렬: 이름 순. 카드의 **Map 버튼**이 `https://google.com/maps/?q=<위도,경도>`를 새 탭으로 연다(외부 링크) | `locations/models.py:116-118`, `locations_index_page.html:28` |
| `/locations/<slug>/` ×6 | LocationPage | 주소, 영업 시간 표(Opening hours), 지금 영업 중인지 표시(`is_open`), **Google Maps 지도**(`lat_long` 기준, 아래 C-4) | `templates/locations/location_page.html` |
| `/locations/<slug>/` | (+) | 영업 문구 `This location is currently open` / `Sorry, this location is currently closed`. **서버 현지 시간 기준(시간대 무시)** — 테스트는 시간을 고정한다 | `locations/models.py:185-197`, `location_page.html:22-26` |
| `/locations/<slug>/` | (+) | 휴무일(`closed`) 표시. 시간 글자 형식에 시간대(UTC)가 붙는다 | `location_page.html:44-55`, `locations/models.py:53-67` |
| `/blog/` | BlogIndexPage | 글 카드 목록(6개), 태그 목록 | `templates/blog/blog_index_page.html` |
| `/blog/` | (+) | 정렬: 게시일 최신 순(`-date_published`). 카드에 날짜 + 작성자(쉼표로 이음), 소개 15단어. 태그 목록은 겹침 없이 알파벳 순 | `blog/models.py:170-175,213-219`, `blog_index_page.html:35-43` |
| `/blog/<slug>/` ×6 | BlogPage | 제목, 부제, 작성자(People), 날짜, 이미지, 태그, 본문 블록 | `templates/blog/blog_page.html` |
| `/blog/<slug>/` | (+) | 작성자 사진(50×50). 태그 버튼 → `/blog/tags/<태그>/` | `blog_page.html:20,37-38`, `blog/models.py:116-123` |
| `/blog/tags/<tag>/` | 태그별 목록 | 태그가 있으면 그 태그의 글만(예: yeast 3 · fermentation 2 · grain 2 · baking · dessert · fire · sandwich · soda 각 1). 없는 태그는 `/blog/`로 302하고 안내 메시지(`There are no blog posts tagged with "…"`). `/blog/tags/`도 `/blog/`로 302 | `blog/models.py:181-198` |
| `/blog/tags/<tag>/` | (+) | 상단 문구 `Viewing all blog posts by <태그>` | `blog_index_page.html:8-11` |
| `/gallery/` | GalleryPage | 이미지 모음 | `templates/base/gallery_page.html:16` |
| `/gallery/` | (+) | 지정한 컬렉션의 이미지만. 썸네일 285×200, 캡션은 이미지 제목 | `base/templatetags/gallery_tags.py:11`, `templates/tags/gallery.html:3-8` |
| `/contact-us/` | FormPage | 문의 폼(필드, 필수 표시 `*`, 오류 표시). 제출하면 감사 화면(`form_page_landing`), 제출 기록 저장, 메일 발송(dev는 콘솔, 받는 사람 `us@example.com`) | `templates/base/form_page.html` |
| `/contact-us/` | (+) | 필드 5개 모두 필수: Subject · Your Name · Your Email(이메일 형식 검사) · Purpose(드롭다운) · Body. 도움말(help_text) 표시 | DB `base_formfield`, `form_page.html:37-45` |
| `/contact-us/` | (+) | CSRF 보호(토큰 없으면 거부). 감사 문구는 `thank_you_text` | `form_page.html:28`, `form_page_landing.html:10` |
| `/search/?q=<검색어>` | 검색 결과 | 블로그·빵·지점 페이지에서 찾는다(DB 백엔드). 서버는 10개씩 자른다(`?page=`). `You searched for “…”`. 검색어가 없으면 빈 결과. 검색어는 기록된다(Query hit) | `search/views.py` |
| `/search/` | (+) | 결과마다 종류 표시(`Blog post:` / `Location:` / `Bread`) + `search_description`. 결과 없음 `No results found`, 검색어 없음 `You didn’t search for anything!` | `templates/search/search_results.html:20-36` |
| `/sitemap.xml` | 사이트맵 | 200, 공개 페이지의 URL 목록 | `urls.py:22` |
| 본문 블록 공통 | (+) | 블록 종류별 출력: 제목(h2/h3/h4) · 문단 · 이미지(600×600, `캡션 - 출처`) · 인용(인용 출처). 지금 쓰는 것: 문단 · 이미지 · 인용 · 제목 | `templates/blocks/*.html`, `base/blocks.py:22-62` |

## C. 외부 연동 API

1. **Wagtail API v2: 페이지** `GET /api/v2/pages/` — `api.py:13`
   - [ ] 200, `meta.total_count` = **30**
   - [ ] 항목 키: `id`, `meta`, `title`. `meta` 키: `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`
   - [ ] 필터와 필드 선택이 된다: `?type=blog.BlogPage&fields=*` → 200
   - [ ] 상세: `GET /api/v2/pages/<id>/` → 200, 없는 id → 404 (+)
   - [ ] (+) 페이지 나누기: 기본·최대 20건(기본 응답은 30건 중 20건). `?limit=20&offset=20` → 10건. `?limit=50` → 400 `limit cannot be higher than 20`
   - [ ] (+) 검색·정렬: `?search=bread` → 200, 6건. `?order=title` → 200
   - [ ] (+) 경로로 찾기: `/api/v2/pages/find/?html_path=/breads/` → 302로 그 페이지 상세
   - [ ] (+) 절대 주소: `detail_url` · `html_url`은 Site 레코드(`127.0.0.1:8000`) 기준(예: `http://127.0.0.1:8000/breads/`)
   - [ ] (+) 공개 필드: 모델에 `api_fields`가 하나도 없어 상세에도 본문이 나오지 않는다. 올린 뒤에도 같아야 한다(더 공개되면 안 됨)
2. **Wagtail API v2: 이미지** `GET /api/v2/images/` — `api.py:14`
   - [ ] 200, `meta.total_count` = **37**, 항목 키: `id`, `meta`, `title`
   - [ ] (+) 상세 `/api/v2/images/<id>/`: `width`, `height`, `meta.download_url`(`/media/original_images/…`), `meta.tags`
3. **Wagtail API v2: 문서** `GET /api/v2/documents/` — `api.py:15`
   - [ ] 200(지금 0건)
4. **Google Maps JavaScript API** (지점 상세) — `location_page.html:89-109`, `locations/models.py:201-206`
   - [ ] `maps.googleapis.com/maps/api/js?key=…&callback=initMap`를 불러오고, 페이지에 넣은 `lat`/`long`으로 지도와 마커를 그린다
   - [ ] (+) 확대 15, 스크롤 확대 끔, 마커 제목은 지점 이름
5. **문서 내려받기** `/documents/<id>/<파일명>` — `urls.py:18`
   - [ ] 경로가 살아 있다(지금 문서가 0건이라 확인할 실제 파일은 없음)
6. **이미지 파일 URL** `/media/images/…`(dev에서는 Django가 제공)
   - [ ] 화면의 이미지 주소가 열린다
7. (+) **임베드(oEmbed)**: 본문의 임베드 블록이 외부 서비스에서 HTML을 받아 온다(지금 쓰는 곳 0건) — `base/blocks.py:64-67`, `templates/blocks/embed_block.html:3`

## D. 화면에 바로 안 보이는 결과 (+)

| 항목 | 내용 | 근거 |
|---|---|---|
| 문의 제출 기록 | 제출할 때마다 `wagtailforms_formsubmission`에 저장(지금 1건) | `base/models.py:342`(AbstractEmailForm) |
| 문의 메일 | 보내는 사람 `from_address`, 받는 사람 `us@example.com`, 제목 `Contact message from Wagtail Demo site`, 본문에 폼 값 | `base/models.py:360-366`, DB `base_formpage` |
| 검색 기록 | 검색어가 `wagtailsearch_query`에 쌓이고 조회 수가 오른다(지금 3건) | `search/views.py`(`Query.get` · `add_hit`) |
| 이미지 축소본 | 처음 열 때 축소본(rendition)을 만들어 DB(`wagtailimages_rendition`)와 `media/images/`에 쓴다. 크기 목록(`fill-1920x600`, `width-500`, `fill-180x180-c100`, `fill-285x200-c100` 등)이 달라지면 화면이 달라진다 | 각 템플릿의 `{% image %}` |

## E. 데이터 (판 올리기 앞뒤로 같아야 함)

| 항목 | 수 |
|---|---|
| 공개 페이지(Root 포함) | 31 (API에서는 Root를 빼고 30) |
| 종류별 페이지 | BreadPage 11 · LocationPage 6 · BlogPage 6 · HomePage · BreadsIndexPage · LocationsIndexPage · BlogIndexPage · GalleryPage · FormPage · StandardPage 각 1 |
| 이미지 | 37 |
| 문서 | 0 |
| People · FooterText | 4 · 1 |
| Country · BreadIngredient · BreadType | 25 · 5 · 18 |
| 블로그 태그(글에 붙은 것) | 8종 |
| 문의 폼 필드 | 5 |
| 사이트 | 1개(`127.0.0.1:8000`, 루트 「Welcome to the Wagtail Bakery!」) |
| 리디렉트 · 임베드 · 검색 추천 | 0 · 0 · 0 |
| 폼 제출 기록 · 검색 기록 | 1 · 3 (쓰는 동작이 있어 늘 수 있다. 비교할 때는 테스트 DB를 쓴다) |

## F. 범위 밖이지만 알아 둘 것

- `/admin/` → `/admin/login/` 302, `/django-admin/` → 로그인 302. 관리자 기능은 이번 체크리스트에 넣지 않았다(필요하면 추가)
- 검색 결과 화면에는 쪽 넘김 링크가 없다. 서버만 10개씩 자르고 `?page=`를 직접 쳐야 넘어간다(`search_results.html:14-37`). 지금 동작 그대로 유지한다
- `form_page.html:11`의 `page.intro`는 FormPage에 없는 필드라 늘 비어 있다(화면 영향 없음)
- 쓰이지 않는 템플릿: `templates/search/search_box.html`(파라미터 `query`로 실제 검색과도 안 맞음), `templates/tags/sidebar_menu.html`, `templates/tags/table_of_contents_menu.html` — 유지 대상 아님
- 머리 검색창의 돋보기(`a.search-icon`, `href="#"`)는 JS가 없어 누르면 아무 일도 일어나지 않는다(지금 동작 그대로)
