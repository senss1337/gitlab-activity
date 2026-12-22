"""Переносит в этот репозиторий даты коммитов из закрытого репозитория.

Берёт только дату и время: ни кода, ни сообщений, ни названий.
Слияния и коммиты с одинаковым временем не дублирует, уже перенесённые даты пропускает.

    python3 mirror.py ПУТЬ_К_РЕПОЗИТОРИЮ ПОЧТА_АВТОРА [ВЕТКА]
"""

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE / "commits.log"
MESSAGE = "Коммит в рабочем GitLab"


def git(repo, *args, **env):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
        env={**os.environ, **env},
    )
    return result.stdout


def read_dates(source, email, branch):
    log = git(
        source, "log", branch, "--no-merges", "--fixed-strings",
        f"--author=<{email}>", "--format=%aI",
    )
    dates = {}
    for date in sorted(log.split()):
        dates.setdefault(datetime.fromisoformat(date), date)
    return dates


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    source, email = sys.argv[1:3]
    branch = sys.argv[3] if len(sys.argv) == 4 else "origin/main"

    LOG.touch()
    done = {datetime.fromisoformat(date) for date in LOG.read_text().split()}
    dates = read_dates(source, email, branch)
    new = [dates[moment] for moment in sorted(dates) if moment not in done]

    for date in new:
        with LOG.open("a") as log:
            log.write(date + "\n")
        git(HERE, "add", LOG.name)
        git(HERE, "commit", "-m", MESSAGE, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)

    print(f"Новых дат: {len(new)}")


if __name__ == "__main__":
    main()
