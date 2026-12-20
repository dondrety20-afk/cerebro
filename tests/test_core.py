import pytest

from colibri.providers import MockProvider
from colibri.service import ColibriService
from colibri.store import Store


def test_lifecycle_and_explicit_memory_context(tmp_path):
    store = Store(str(tmp_path / "test.sqlite3"))
    service = ColibriService(store, MockProvider())
    with pytest.raises(RuntimeError):
        import asyncio
        asyncio.run(service.chat("hello"))
    memory_id = store.add_memory("private fact")
    store.set_lifecycle("active")
    # Mock provider makes it possible to test the path without an external model.
    import asyncio
    answer = asyncio.run(service.chat("hello"))
    assert "hello" in answer
    assert "private fact" not in answer
    answer_with_context = asyncio.run(service.chat("hello", [memory_id]))
    assert "hello" in answer_with_context


def test_approval_is_required_and_one_time(tmp_path):
    store = Store(str(tmp_path / "test.sqlite3"))
    service = ColibriService(store, MockProvider())
    proposal_id = service.propose_action("save note", "record_note", {"content": "approved"})
    with pytest.raises(PermissionError):
        service.execute_action(proposal_id, "wrong-token")
    token = store.approve(proposal_id)
    result = service.execute_action(proposal_id, token)
    assert result["status"] == "executed"
    with pytest.raises(PermissionError):
        service.execute_action(proposal_id, token)


def test_resource_ledger(tmp_path):
    store = Store(str(tmp_path / "test.sqlite3"))
    store.add_resource_entry("credit", 10, "compute supplied")
    store.add_resource_entry("debit", 2.5, "inference")
    assert store.resource_balance() == 7.5


def test_identity_survives_provider_replacement(tmp_path):
    store = Store(str(tmp_path / "test.sqlite3"))
    first_id = store.identity()["id"]
    service = ColibriService(store, MockProvider())
    assert service.store.identity()["id"] == first_id
