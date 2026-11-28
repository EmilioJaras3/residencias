import pytest

from scripts.run_catalog import EXPECTED_DOMAIN_ERRORS, validate_domain_error
from scripts.run_catalog_api import evidence_provenance, validate_response
from scripts.measure_performance import summarize_samples


def test_direct_catalog_uses_specific_domain_error_codes():
    assert EXPECTED_DOMAIN_ERRORS == {"OP-REL-06": "RR003", "OP-REL-07": "RR002"}
    assert validate_domain_error("OP-REL-07", {"rechazado": True, "sqlstate": "RR002"})
    assert not validate_domain_error("OP-REL-07", {"rechazado": True, "sqlstate": "RR003"})


def test_api_catalog_rejects_degraded_health_and_malformed_content():
    assert validate_response("API-01", 200, {"status": "ok", "postgres": True, "mongo": True, "neo4j": True, "pending_outbox": 0})[0]
    assert not validate_response("API-01", 200, {"status": "degraded", "postgres": False, "mongo": True, "neo4j": True, "pending_outbox": 0})[0]
    assert not validate_response("API-02", 200, {"message": "not an array"})[0]


def test_performance_summary_requires_representative_sample_set():
    summary = summarize_samples([float(i) for i in range(20)], expected_samples=20)
    assert summary["n"] == 20
    assert summary["mean_ms"] == 9.5
    assert summary["p50_ms"] == 9.5
    try:
        summarize_samples([10.0], expected_samples=20)
    except ValueError:
        pass
    else:
        raise AssertionError("incomplete samples must not be reported as representative")


def test_evidence_provenance_excludes_configuration_values():
    provenance = evidence_provenance(method="test", requests=20, concurrency=1)
    assert {"captured_at_utc", "commit", "python", "platform", "method", "requests", "concurrency"}.issubset(provenance)
    assert provenance["secrets_or_environment_values_recorded"] is False
    assert "password" not in str(provenance).lower()


def test_integrated_catalogue_rejects_a_failed_consistency_check(monkeypatch):
    import subprocess
    import sys

    from scripts.run_catalog import i1_coherencia

    def unsuccessful(command, **kwargs):
        assert command[0] == sys.executable
        return subprocess.CompletedProcess(command, 1, "FALLOS: inconsistencia\n", "")

    monkeypatch.setattr(subprocess, "run", unsuccessful)
    with pytest.raises(RuntimeError, match="1"):
        i1_coherencia()
