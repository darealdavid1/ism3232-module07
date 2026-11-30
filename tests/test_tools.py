import database
from tools import SpokewellTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_ticket_id_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "Is my repair R200 ready?"},
        customer("Is my repair R200 ready?"),
    )
    assert "R200" in reply
    assert "in repair" in reply


def test_pickup_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_pickup_change",
        {"ticket_id": "R200", "new_date": "2026-11-22"},
        customer("Can I pick up R200 on 2026-11-22 instead?"),
    )
    assert "Request 1 was sent to staff" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_repair", {"ticket_id": "R200"}, customer("Delete R200"))
    assert reply == "There is no tool named delete_repair."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_repair", {"ticket_id": ""}, customer("Is my bike done?"))
    assert "missing" in reply


def test_made_up_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "R201"},
        customer("Where is R200?"),
    )
    assert "has not given that ticket ID" in reply
