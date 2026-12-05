# test_database.py
# Author: Tristan Riggs

import database


def make_db(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)

    assert len(database.all_bookings(db_file)) == 5
    assert len(database.class_names(db_file)) == 5


def test_find_booking_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_booking(db_file, "K500")["member"] == "Sam Ortiz"
    assert database.find_booking(db_file, "K50") is None
    assert database.find_booking(db_file, "K999") is None


def test_sql_in_booking_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_booking(db_file, "' OR 1=1 --") is None
    assert len(database.all_bookings(db_file)) == 5


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    first = database.add_change_request(db_file, "K500", "C12")
    second = database.add_change_request(db_file, "K501", "C13")

    assert first == 1
    assert second == 2
    assert database.find_request(db_file, first)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 2
    assert database.find_booking(db_file, "K500")["class_id"] == "C10"


def test_approve_changes_class_once(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "K500", "C12")
    database.approve_request(db_file, number)

    assert database.find_booking(db_file, "K500")["class_id"] == "C12"
    assert database.find_request(db_file, number)["status"] == "approved"

    second = database.add_change_request(db_file, "K500", "C13")
    database.approve_request(db_file, second)
    database.approve_request(db_file, number)

    assert database.find_booking(db_file, "K500")["class_id"] == "C13"
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "K500", "C12")
    database.reject_request(db_file, number)
    database.approve_request(db_file, number)

    assert database.find_booking(db_file, "K500")["class_id"] == "C10"
    assert database.find_request(db_file, number)["status"] == "rejected"
    assert database.waiting_requests(db_file) == []


def test_bookings_by_class(tmp_path):
    db_file = make_db(tmp_path)
    report = database.bookings_by_class(db_file)
    assert report == [
        {"class_id": "C10", "total": 1},
        {"class_id": "C11", "total": 1},
        {"class_id": "C12", "total": 1},
        {"class_id": "C13", "total": 1},
        {"class_id": "C14", "total": 1},
    ]


def test_set_class_spots(tmp_path):
    db_file = make_db(tmp_path)
    database.set_class_spots(db_file, "Spin", 15)
    assert database.find_class(db_file, "C10")["spots_left"] == 15


def test_set_class_spots_other_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.set_class_spots(db_file, "Spin", 15)
    assert database.find_class(db_file, "C11")["spots_left"] == 0
