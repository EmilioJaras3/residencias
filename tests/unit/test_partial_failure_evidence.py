import pytest

from scripts import simulate_partial_failure as simulation


@pytest.mark.parametrize("name", [None, "", "redresidencias-upch", "another-project"])
def test_outage_demo_rejects_a_non_audit_stack(monkeypatch, name):
    if name is None:
        monkeypatch.delenv("COMPOSE_PROJECT_NAME", raising=False)
    else:
        monkeypatch.setenv("COMPOSE_PROJECT_NAME", name)

    with pytest.raises(ValueError, match="COMPOSE_PROJECT_NAME"):
        simulation.audit_project_name()


def test_outage_demo_accepts_explicit_audit_stack(monkeypatch):
    monkeypatch.setenv("COMPOSE_PROJECT_NAME", "redresidencias-audit-test")
    assert simulation.audit_project_name() == "redresidencias-audit-test"


def test_missing_offer_is_not_inferred_from_unavailable_graph_or_unrelated_id():
    engine = {"source": "neo4j", "entity": "engine", "id": "neo4j"}
    offer = {"source": "neo4j", "entity": "OFRECE_PROYECTO", "id": "project-42"}
    assert not simulation.offer_is_missing(
        {"neo4j_available": False, "missing_in_derived": [engine]}, "project-42"
    )
    assert not simulation.offer_is_missing(
        {"neo4j_available": False, "missing_in_derived": [offer]}, "project-42"
    )
    assert not simulation.offer_is_missing(
        {"neo4j_available": True, "missing_in_derived": [offer]}, "different-project"
    )
    assert simulation.offer_is_missing(
        {"neo4j_available": True, "missing_in_derived": [offer]}, "project-42"
    )
