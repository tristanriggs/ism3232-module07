# database.py
# Author: [Tristan Riggs]

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_booking(db_file, booking_id):
    return query_one(
        db_file, "SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)
    )


def find_class(db_file, class_id):
    return query_one(db_file, "SELECT * FROM classes WHERE class_id = ?", (class_id,))


def find_class_by_name(db_file, name):
    return query_one(
        db_file, "SELECT * FROM classes WHERE LOWER(name) = LOWER(?)", (name,)
    )


def class_names(db_file):
    rows = query_all(db_file, "SELECT name FROM classes")
    return [row["name"] for row in rows]


def add_change_request(db_file, booking_id, new_class_id):
    return change(
        db_file,
        "INSERT INTO change_requests (booking_id, new_class_id, status) VALUES (?, ?, ?)",
        (booking_id, new_class_id, "waiting"),
    )


def find_request(db_file, number):
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    return query_all(
        db_file, "SELECT * FROM change_requests WHERE status = ?", ("waiting",)
    )


def approve_request(db_file, number):
    request = find_request(db_file, number)

    if request is None or request["status"] != "waiting":
        return

    change(
        db_file,
        "UPDATE bookings SET class_id = ? WHERE booking_id = ?",
        (request["new_class_id"], request["booking_id"]),
    )

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("approved", number),
    )


def reject_request(db_file, number):
    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ? AND status = ?",
        ("rejected", number, "waiting"),
    )


def all_bookings(db_file):
    return query_all(db_file, "SELECT * FROM bookings")


def bookings_by_class(db_file):
    return query_all(
        db_file, "SELECT class_id, COUNT(*) AS total FROM bookings GROUP BY class_id"
    )


def set_class_spots(db_file, name, spots_left):
    return change(
        db_file, "UPDATE classes SET spots_left = ? WHERE name = ?", (spots_left, name)
    )


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS bookings")
    conn.execute("DROP TABLE IF EXISTS classes")
    conn.commit()
    conn.close()
    create_tables(db_file)
