"""PreToolUse 훅: 기대값 · 테스트 · 원본 .venv · 실제 DB를 바꾸는 도구 호출을 막는다.

settings.json의 deny는 명령 글자를 그대로 비교하므로, 경로를 쪼개 쓰거나 대소문자를
바꾸거나 git으로 되돌리는 길을 막지 못한다. 이 훅은 소문자 · 슬래시로 맞춘 뒤 본다.
막을 때는 종료 코드 2와 이유(stderr)를 돌려준다. harness/CONTRACT.md 「하지 말 것」.
"""
import json
import os
import re
import subprocess
import sys

COPY_SETTINGS = "--settings=bakerydemo.settings.upgrade_copy"

DB_COMMANDS = (
    "migrate|flush|loaddata|load_initial_data|dbshell|shell|createsuperuser|changepassword|"
    "sqlflush|createcachetable|update_index|wagtail_update_index|fixtree|"
    "copy_daily_hits_from_wagtailsearch|search_garbage_collect|publish_scheduled|"
    "publish_scheduled_pages|rebuild_references_index|remove_stale_contenttypes"
)


def block(reason):
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.stderr.write("하네스 가드: " + reason + " (harness/CONTRACT.md 「하지 말 것」) — 멈추고 사람에게 묻는다.\n")
    sys.exit(2)


def project_dir():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def baseline_exists():
    try:
        r = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "refs/tags/tests-baseline"],
            cwd=project_dir(), capture_output=True, text=True, timeout=10,
        )
        return r.returncode == 0
    except Exception:
        return True  # 확인할 수 없으면 기준점이 있다고 보고 막는 쪽으로


def norm(text):
    return text.replace("\\", "/").lower()


def check_path(path):
    p = norm(os.path.abspath(path))
    root = norm(os.path.abspath(project_dir())).rstrip("/") + "/"
    rel = p[len(root):] if p.startswith(root) else p
    if rel.startswith("tests/expected/") or rel == "tests/expected":
        block("기대값(tests/expected/)은 Claude가 쓰지 않는다")
    if rel.startswith("tests/") and baseline_exists():
        block("기준 커밋(tests-baseline) 뒤에는 tests/를 고치지 않는다")
    if rel.startswith(".venv/"):
        block("원본 가상환경 .venv는 바꾸지 않는다")
    if rel.startswith("bakerydemodb"):
        block("실제 DB(bakerydemodb)는 바꾸지 않는다")


def check_command(cmd):
    c = norm(cmd)

    # 1. 기대값: 경로를 쪼개거나(따옴표 · + · 공백) 폴더로 들어가서 쓰는 길까지
    if re.search(r"tests\W{0,12}expected", c):
        block("명령이 tests/expected를 가리킨다")
    if "expected" in c and re.search(r"(\bcd|set-location|\bsl|pushd|push-location|chdir)\W+(\./)?tests\b", c):
        block("tests 폴더로 들어가 expected를 다루는 명령")

    # 2. git으로 작업 파일을 되돌리거나 덮어쓰는 길(테스트 · 기대값 포함) — git 쓰기는 사람이 한다
    if re.search(r"\bgit\s+(-c\s+\S+\s+)*(checkout|restore|stash|reset|apply|am|cherry-pick|revert|rebase|merge|switch|read-tree|update-index|rm|mv|commit|tag|push)\b", c):
        block("작업 파일이나 이력을 바꾸는 git 명령은 사람이 한다")

    # 3. 원본 .venv: 설치 · 제거 · 다시 만들기 · 지우기
    if re.search(r"(^|[\s\"'=/])\.venv(?![0-9a-z_])", c):
        writes = re.search(
            r"(pip(\.exe)?\s+(install|uninstall)|uv\s+(pip|sync|add|remove)|-m\s+venv|--clear|"
            r"remove-item|\brm\s|\brmdir\b|\brd\s|\bdel\s|\bmove\b|move-item|\bmv\s|rename|"
            r"set-content|out-file|add-content|robocopy|xcopy)", c)
        readonly = re.search(r"pip(\.exe)?\s+(list|show|check|freeze)\b", c)
        if writes and not readonly:
            block("원본 가상환경 .venv를 바꾸는 명령")
        if "kituv.py" in c and re.search(r"\s(-p|--python)\s+\.venv(?![0-9])", c) and not readonly:
            block("원본 가상환경 .venv에 설치하는 명령")

    # 4. 실제 DB: 쓰는 manage.py 명령은 사본 설정으로만
    if re.search(r"manage\.py\s+(" + DB_COMMANDS + r")\b", c) and COPY_SETTINGS not in c:
        block("DB를 쓰는 manage.py 명령은 " + COPY_SETTINGS + " 로만 돌린다(실제 bakerydemodb 보호)")
    if re.search(r"\.venv312\S*\s+manage\.py\s+runserver", c) and COPY_SETTINGS not in c:
        block("목표 판 서버는 사본 DB 설정으로만 띄운다")

    # 5. 실제 DB 파일 직접 쓰기 · 지우기 · 덮어쓰기
    if re.search(r"bakerydemodb(?![.\-_0-9a-z])", c):
        if re.search(r"(remove-item|\brm\s|\bdel\s|move-item|\bmv\s|\bmove\b|rename|set-content|out-file|sqlite3|clear-content)", c):
            block("실제 DB 파일 bakerydemodb를 바꾸는 명령")
        if re.search(r"(copy-item|\bcp\s|\bcopy\s)[^;&|]*\s[\"']?(\./)?bakerydemodb[\"']?\s*($|[;&|])", c):
            block("실제 DB 파일 bakerydemodb를 덮어쓰는 복사")
        if re.search(r">\s*[\"']?(\./)?bakerydemodb", c):
            block("실제 DB 파일 bakerydemodb로 출력을 돌리는 명령")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    if tool in ("Bash", "PowerShell"):
        check_command(ti.get("command", ""))
    elif tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        if path:
            check_path(path)


if __name__ == "__main__":
    main()
