from unittest.mock import Mock, patch

import pytest

from scripts import bootstrap


@pytest.mark.parametrize("project", [None, "redresidencias-audit-test"])
def test_bootstrap_uses_configured_compose_project(monkeypatch, project):
    if project is None:
        monkeypatch.delenv("COMPOSE_PROJECT_NAME", raising=False)
    else:
        monkeypatch.setenv("COMPOSE_PROJECT_NAME", project)

    with patch.object(bootstrap, "run", return_value="healthy") as run:
        assert bootstrap.compose("ps") == "healthy"

    run.assert_called_once_with(
        [
            "docker", "compose", "--project-name", project or "redresidencias-upch",
            "--file", "docker-compose.yml", "--env-file", ".env", "ps",
        ],
        stdin=None,
    )


def test_bootstrap_failure_does_not_expose_subprocess_credentials(monkeypatch):
    secret = "a-test-secret-not-for-logs"
    monkeypatch.setenv("NEO4J_PASSWORD", secret)
    result = Mock(returncode=1, stderr=f"authentication rejected: {secret}", stdout="")

    with patch.object(bootstrap.subprocess, "run", return_value=result):
        with pytest.raises(RuntimeError) as err:
            bootstrap.run(["docker", "compose", "exec", "neo4j", "tool", secret])

    assert secret not in str(err.value)
    assert "authentication rejected" in str(err.value)
