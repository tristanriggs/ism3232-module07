# test_agent.py
# Author: Tristan Riggs

import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import NorthlineTools


class SilentModel:
    """A model that never has an answer."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Northline", "Be friendly.", NorthlineTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build a decision requesting a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "K500"}),
            {"text": "Your booking K500 is booked."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("What is the status of booking K500?")
    assert bot.history[1]["content"] == "Booking K500 is booked in class C10."


def test_made_up_class_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_class_change",
                {"booking_id": "K500", "new_class_id": "C10"},
            ),
            {"text": "What is the new class ID?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change my booking K500")
    assert database.waiting_requests(bot.tools.db_file) == []
