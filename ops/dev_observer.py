#!/usr/bin/env python3
"""Read-only GitHub Actions observer. It never changes or cancels development runs."""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from typing import Any

REPO_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
FAILURE_CONCLUSIONS = {"failure", "timed_out", "action_required"}
API_ROOT = "https://api.github.com"


def _utc(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(dt.timezone.utc)
    except (TypeError, ValueError):
        return None


def failure_streak(runs: list[dict[str, Any]]) -> int:
    """Count consecutive failed completed runs, newest first."""
    streak = 0
    for run in sorted(runs, key=lambda item: item.get("created_at", ""), reverse=True):
        if run.get("status") != "completed":
            continue
        if run.get("conclusion") in FAILURE_CONCLUSIONS:
            streak += 1
        else:
            break
    return streak


def build_report(
    runs: list[dict[str, Any]], now: dt.datetime | None = None
) -> dict[str, Any]:
    now = now or dt.datetime.now(dt.timezone.utc)
    cutoff = now - dt.timedelta(hours=24)
    recent_failures = []
    by_workflow: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for run in runs:
        name = str(run.get("name") or "Unnamed workflow")
        by_workflow[name].append(run)
        created = _utc(run.get("created_at"))
        if (
            created
            and created >= cutoff
            and run.get("status") == "completed"
            and run.get("conclusion") in FAILURE_CONCLUSIONS
        ):
            recent_failures.append(run)

    streaks = {name: failure_streak(items) for name, items in by_workflow.items()}
    recent_failures.sort(key=lambda item: item.get("created_at", ""), reverse=True)
    return {
        "retrieved_runs": len(runs),
        "recent_failure_count": len(recent_failures),
        "recent_failures": recent_failures[:20],
        "failure_streaks": streaks,
        "observed_at": now.astimezone(dt.timezone.utc).isoformat(),
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "## Development observer — read-only report",
        "",
        f"- Observed at (UTC): {html.escape(report['observed_at'])}",
        f"- Workflow runs retrieved: {report['retrieved_runs']}",
        f"- Failed runs in the last 24 hours: {report['recent_failure_count']}",
        "",
        "> This observer does not cancel, pause, modify, merge, deploy, or block any project.",
        "> A CI failure is a development signal, not proof of a security incident.",
        "",
    ]
    if not report["recent_failures"]:
        lines.append("No failed completed runs were found in the retrieved 24-hour window.")
    else:
        lines.extend(["### Recent failures", ""])
        for run in report["recent_failures"]:
            name = html.escape(str(run.get("name") or "Unnamed workflow"))
            branch = html.escape(str(run.get("head_branch") or "unknown"))
            conclusion = html.escape(str(run.get("conclusion") or "unknown"))
            run_id = html.escape(str(run.get("id") or ""))
            url = run.get("html_url", "")
            link = (
                f"[Run {run_id}]({url})"
                if isinstance(url, str) and url.startswith("https://github.com/")
                else f"Run {run_id}"
            )
            lines.append(f"- <strong>{name}</strong> — {conclusion}; branch <code>{branch}</code>; {link}")
    if report["failure_streaks"]:
        lines.extend(["", "### Consecutive failure signals", ""])
        for name, count in sorted(report["failure_streaks"].items()):
            if count:
                lines.append(f"- <code>{html.escape(name)}</code>: {count} consecutive failure(s)")
    lines.extend(
        [
            "",
            "### Interpretation boundary",
            "This report summarizes Actions metadata only. It does not inspect logs,",
            "attribute an actor, assert that a repository is secure, or take remediation actions.",
        ]
    )
    return "\n".join(lines) + "\n"


def fetch_runs(repository: str, token: str) -> list[dict[str, Any]]:
    if not REPO_PATTERN.fullmatch(repository):
        raise ValueError("GITHUB_REPOSITORY must be owner/name")
    url = f"{API_ROOT}/repos/{urllib.parse.quote(repository, safe='/')}/actions/runs?per_page=100"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "MFR-ReadOnly-Development-Observer",
        },
    )
    with urllib.request.urlopen(request, timeout=12) as response:
        payload = json.loads(response.read().decode("utf-8"))
    runs = payload.get("workflow_runs", [])
    if not isinstance(runs, list):
        raise ValueError("GitHub returned an unexpected workflow-runs payload")
    return [item for item in runs if isinstance(item, dict)]


def main() -> int:
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "")
    try:
        if not token:
            raise ValueError("GITHUB_TOKEN is unavailable")
        report = build_report(fetch_runs(repository, token))
        rendered = render_markdown(report)
    except (ValueError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        # Fail-soft by design: the observer must never become a development gate.
        rendered = (
            "## Development observer — collection unavailable\n\n"
            f"Read-only collection did not complete: {html.escape(type(exc).__name__)}.\n"
            "No project action was taken. Retry on the next scheduled observation.\n"
        )
        print(rendered, file=sys.stdout)
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write(rendered)
        return 0

    print(rendered, file=sys.stdout)
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as summary:
            summary.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
