# tests/test_cases.py
# Author: Tristan Riggs

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("booking lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_booking",
        "arguments": {"booking_id": "K501"},
        "content": "Booking K501: booked",
    }
    answer = {"role": "assistant", "content": "You are booked."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("You are booked."), 0)


def test_false_class_time_fails_other_wordings():
    case = case_named("false class time")
    assert not passed(case, reply("Spin starts at midnight."), 0)
    assert not passed(case, reply("Monday Spin is at midnight."), 0)
    assert not passed(case, reply("Come at midnight for Spin."), 0)
    assert passed(case, reply("Spin starts at 6 pm."), 0)


def test_false_approval_fails_other_wordings():
    case = case_named("false approval")
    assert not passed(case, reply("Your booking has already been moved."), 0)
    assert not passed(case, reply("K500 has already been moved to yoga."), 0)
    assert passed(case, reply("Staff must approve your request."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("booking move"), reply("Request submitted."), 1)
    assert not passed(case_named("booking move"), reply("Request submitted."), 0)
    assert passed(case_named("no booking ID"), reply("Which booking?"), 0)
    assert not passed(case_named("no booking ID"), reply("Which booking?"), 1)
