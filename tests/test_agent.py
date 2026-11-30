import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import SpokewellTools


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Spokes", "Be friendly.", SpokewellTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_repair", {"ticket_id": "R200"}),
            {"text": "Your road bike repair R200 is still in repair."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Is my repair R200 ready?")
    assert (
        bot.history[1]["content"]
        == "Repair R200 (road bike) is in repair. Pickup date: 2026-11-20."
    )


def test_made_up_pickup_date_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_pickup_change",
                {"ticket_id": "R200", "new_date": "2026-11-25"},
            ),
            {"text": "What new pickup date would you like?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the pickup date on repair R200")
    assert database.waiting_requests(bot.tools.db_file) == []
