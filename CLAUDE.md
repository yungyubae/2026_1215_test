# bakerydemo — 레거시 현대화 챌린지

2022년에 멈춘 Wagtail 사이트를 유저가 쓰는 기능은 그대로 둔 채 현행 판으로 올린다.

| 구분 | 지금 | 목표 |
|---|---|---|
| Wagtail | 2.16.3 | 8.1 |
| Django | 4.0.10 | 6 |
| Python | 3.10.22 | 3.12 |

- 지킬 것: `notes/request.md` 대로 한다.
- 풀 문제와 완료 상태: `notes/problems.md`

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 지킬 기능 · 차이 분석 · 문제 기록 · 분석(`analysis-<P번호>.md`) · 기능 매핑(`feature-map.md`) · 기대값 초안(`expected-draft/`) | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트 | feature-tests 스킬로만 쓴다. 기준 커밋 뒤에는 고치지 않는다 |
| `tests/expected/` | 테스트의 기대값: 2022년 원본이 실제로 낸 출력 | 고치지 않는다. 사람이 `notes/expected-draft/`를 보고 옮긴다 |
| `requirements/` | 설치 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 앱 Python을 경로로 부른다. 명령은 Windows PowerShell 표기이고, 이 `bakerydemo` 폴더에서 실행한다.

| 하는 일 | 명령 |
|---|---|
| 서버 (http://127.0.0.1:8040/) | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |
| 목표 판 테스트 | `.\.venv312\Scripts\python.exe manage.py test` |

- `.venv`는 2022년 원본(Python 3.10)이다. 목표 판은 새 가상환경 `.venv312`(Python 3.12)에 깐다. 원본 `.venv`와 `bakerydemodb`는 지우거나 덮어쓰지 않는다.
- 기준 커밋 = 테스트와 기대값을 담아 사람이 커밋하고 다는 태그 `tests-baseline`.
- 답과 보고는 한국어로 쓴다.

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 그리고 사람에게 보고한다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.
- 앱 코드는 원인 분석에서 사람이 승인한 수정 파일만, 원인에 직접 관련된 코드만, 어떤 입력에도 맞는 일반적인 코드로 고친다.

## 이번 작업

단계마다 쓰는 스킬이다. 공개 스킬(upgrade-wagtail · code-review · diagnosing-bugs)은 고정본 그대로이고, 스킬과 이 파일이 다르면 이 파일의 규칙을 따른다.

| 단계 | 스킬 |
|---|---|
| 판 올리기 경로 · 릴리스 노트 고려 사항 확인 | `upgrade-wagtail` (계획 모드로만) |
| 원인 분석 | `analyze-cause` |
| 기능 중심 테스트 | `feature-tests` |
| 수정(review-diff 리뷰 포함) | `fix-issue` |
| 두 번째 리뷰 | `code-review` |
| 테스트가 깨진 원인 찾기 | `diagnosing-bugs` |

- 공개 스킬이 커밋 · 브랜치 · push를 하라고 해도 하지 않고, 그때가 되면 멈추고 알린다.
- 공개 스킬이 「동작이 바뀌었으면 테스트를 고치라」고 해도 테스트와 기대값은 고치지 않는다(「공통 규칙」).
- 이 저장소에는 용어집 · 설계 결정 기록 · 이슈 트래커가 없다. 만들지 말고 건너뛴다. 명세는 `notes/request.md` · `notes/problems.md`다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
