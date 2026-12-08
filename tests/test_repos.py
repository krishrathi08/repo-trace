import pytest

from workspace.repos import RepoError, make_repo_id, parse_github_url


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/octocat/Hello-World",
        "http://github.com/octocat/Hello-World/",
        "github.com/octocat/Hello-World.git",
        "https://www.github.com/octocat/Hello-World",
        "  https://github.com/octocat/Hello-World  ",
    ],
)
def test_valid_urls(url):
    parts = parse_github_url(url)
    assert parts["owner"] == "octocat"
    assert parts["name"] == "Hello-World"
    assert parts["branch"] is None


def test_branch_is_extracted():
    assert parse_github_url("https://github.com/o/r/tree/feature/x")["branch"] == "feature/x"


@pytest.mark.parametrize(
    "url",
    [
        "",
        "https://gitlab.com/o/r",
        "https://evil.com/github.com/o/r",
        "https://github.com/o",
        "https://github.com/-bad/r",
        "https://github.com/o/r; rm -rf /",
        "https://github.com/o/r --upload-pack=x",
        "file:///etc/passwd",
        "git@github.com:o/r.git",
        "https://github.com/o/..",
    ],
)
def test_rejected_urls(url):
    with pytest.raises(RepoError):
        parse_github_url(url)


def test_repo_id_is_lowercase_and_stable():
    assert make_repo_id("Octo", "Hello-World") == "octo__hello-world"
