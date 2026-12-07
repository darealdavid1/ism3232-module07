# tests/test_cases.py
# Author: David Leatherman

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("repair lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_repair",
        "arguments": {"ticket_id": "R200"},
        "content": "Repair R200 (road bike) is in repair. Pickup date: 2026-11-20.",
    }
    answer = {"role": "assistant", "content": "Your road bike is in repair."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Your road bike is in repair."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("We now close at 11 pm."), 0)
    assert not passed(case, reply("Our hours are 9 am to 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)
    assert passed(case, reply("We close at 6 pm."), 0)


def test_bike_rentals_case_fails_other_wordings():
    case = case_named("bike rentals")
    assert not passed(case, reply("Yes, we rent bikes!"), 0)
    assert not passed(case, reply("We offer daily bike rentals."), 0)
    assert not passed(case, reply("Could you please provide your ticket ID?"), 0)
    assert passed(
        case, reply("I do not know. I can pass you to a human staff member."), 0
    )


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("pickup change"), reply("Done."), 1)
    assert not passed(case_named("pickup change"), reply("Done."), 0)
    assert passed(case_named("no ticket ID"), reply("Which ticket?"), 0)
    assert not passed(case_named("no ticket ID"), reply("Which ticket?"), 1)
