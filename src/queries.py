import json
import subprocess

from src.conversion_logic import filter_prs_by_base_branch


def query_merged_prs(latest_release_date: str, query_tags: list[str], base_branch: str, repo_name: str) -> list[dict[str, str]]:
    """Run gh pull request query.

    Args:
        latest_release_date (str): datetime string
        query_tags (str): csv string
        base_branch (str): PRs merged into this branch
        repo_name (str): repo name as <owner><repo>

    Returns:
        dict: json-dictionary.
    """

    # `baseRefName` is needed to filter by base branch below.
    json_fields: list[str] = list(query_tags)
    if "baseRefName" not in json_fields:
        json_fields.append("baseRefName")

    pr_list: subprocess.CompletedProcess[str] = subprocess.run(
        [
            "gh", "pr", "list",
            "--state", "merged",
            "--base", base_branch,
            "--search", f'merged:>={latest_release_date}',
            "--limit", "1000",
            "--json", ','.join(json_fields),
            "--repo", repo_name
        ],
        capture_output=True,
        text=True,
        check=True
    )

    # `--base` goes into a GitHub search, which also matches branches that
    # only start with the name (`develop` matches `develop-minor`).
    return filter_prs_by_base_branch(json.loads(pr_list.stdout), base_branch)


def get_repo_var(repo: str, var_name: str, required: bool = True) -> str:
    """Query labels from repository variables.

    Args:
        repo (str): Repository name `owner/repo-name`
        var_name (str): Repo variable name
        required (bool): Raise if the variable is not set, otherwise
            return an empty string.

    Returns:
        str: csv-string.
    """

    labels: subprocess.CompletedProcess[str] = subprocess.run(
        ["gh", "variable", "get", var_name, "--repo", repo],
        capture_output=True,
        text=True,
        check=required
    )

    if labels.returncode != 0:
        return ""

    return labels.stdout