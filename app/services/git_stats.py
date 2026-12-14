import subprocess
from datetime import date
from pathlib import Path


def repo_paths(setting: str) -> list[Path]:
    return [Path(p.strip()).expanduser() for p in setting.split(",") if p.strip()]


def commits_since(since: date, repos: list[Path]) -> int:
    """Count commits on all branches since a date, across local repos."""
    total = 0
    for repo in repos:
        try:
            result = subprocess.run(
                [
                    "git",
                    "-C",
                    str(repo),
                    "rev-list",
                    "--count",
                    "--all",
                    f"--since={since.isoformat()} 00:00",
                ],
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            )
        except (OSError, subprocess.SubprocessError):
            continue  # not a repo, or git missing: skip it
        total += int(result.stdout.strip() or 0)
    return total
