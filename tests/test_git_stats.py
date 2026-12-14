import os
import subprocess
from datetime import date

from app.services.git_stats import commits_since


def test_counts_commits_made_early_today(tmp_path):
    early_today = f"{date.today().isoformat()}T00:01:00"
    env = {**os.environ, "GIT_AUTHOR_DATE": early_today, "GIT_COMMITTER_DATE": early_today}
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(tmp_path),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "early",
        ],
        check=True,
        env=env,
    )
    assert commits_since(date.today(), [tmp_path]) == 1
