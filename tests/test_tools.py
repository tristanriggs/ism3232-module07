# test_tools.py
# Author: Tristan Riggs

import database
from tools import NorthlineTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return NorthlineTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    text = "What is the status of K500?"
    reply = tools.run("look_up_booking", {"booking_id": text}, customer(text))
    assert "Booking K500 is booked" in reply


def test_change_request_waits(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_class_change",
        {"booking_id": "K500", "new_class_id": "C12"},
        customer("Change booking K500 to C12"),
    )
    assert "sent to staff" in reply
    assert database.find_booking(tools.db_file, "K500")["class_id"] == "C10"
    assert database.find_request(tools.db_file, 1)["status"] == "waiting"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("unknown_tool", {}, customer("Hello"))
    assert "There is no tool named" in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_booking", {}, customer("Check my booking"))
    assert "missing" in reply


def test_made_up_booking_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_booking",
        {"booking_id": "K501"},
        customer("What is the status of K500?"),
    )
    assert "has not given that booking ID" in reply
