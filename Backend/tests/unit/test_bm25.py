from types import SimpleNamespace

from app.workflows.graphs.realtime_case_workflow import rank_policy_documents


def test_policy_ranking_returns_matching_document_for_small_corpus():
    matching = SimpleNamespace(content="cpap prescriber order")
    unrelated = SimpleNamespace(content="wheelchair mobility")

    ranked = rank_policy_documents([matching, unrelated], "cpap prescriber")

    assert ranked[0][0] is matching
    assert ranked[0][1] > 0
    assert len(ranked) == 1
