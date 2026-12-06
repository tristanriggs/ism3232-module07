# tools.py
# Author Tristan Riggs

import database


class NorthlineTools:
    def __init__(self, db_file):
        self.db_file = db_file

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False

    def tool_list(self):
        """Return the tools the model may ask for."""
        return [
            self.look_up_booking,
            self.check_class,
            self.request_class_change,
            self.check_request,
        ]

    def look_up_booking(self, booking_id):
        """Look up the status and assigned class of one booking.

        Args:
            booking_id: The booking ID, like K500.
        """
        for word in booking_id.upper().split():
            booking = database.find_booking(self.db_file, word.strip("?.!,"))
            if booking is not None:
                return (
                    f"Booking {booking['booking_id']} is "
                    f"{booking['status']} in class {booking['class_id']}."
                )
        return "No booking with that ID was found. Booking IDs look like K500."

    def check_class(self, class_id: str):
        """Check the schedule and available spots in a class.

        Args:
            class_id: The class ID or class name, like C10 or Spin.
        """
        for word in class_id.upper().split():
            word = word.strip("?.!,")
            fitness_class = database.find_class(self.db_file, word)

            if fitness_class is None:
                fitness_class = database.find_class_by_name(self.db_file, word)

            if fitness_class is not None:
                return (
                    f"Class {fitness_class['name']} has "
                    f"{fitness_class['spots_left']} spots left. "
                    f"It takes place on {fitness_class['day']} "
                    f"at {fitness_class['time']}."
                )

        return "No class with that ID or name was found."

    def request_class_change(self, booking_id, new_class_id):
        """Ask staff to change a booking to another class.

        Args:
            booking_id: The booking ID, like K500.
            new_class_id: The new class ID, like C12.
        """
        booking_id = booking_id.upper()
        new_class_id = new_class_id.upper()

        if database.find_booking(self.db_file, booking_id) is None:
            return "No booking with that ID was found."

        if database.find_class(self.db_file, new_class_id) is None:
            return "No class with that ID was found."

        number = database.add_change_request(self.db_file, booking_id, new_class_id)
        return f"Request {number} was sent to staff. The booking has not changed yet."

    def check_request(self, number):
        """Check what staff decided about a class change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        return f"Request {number} is {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""

        if name == "look_up_booking":
            booking_id = self.clean(arguments, "booking_id")

            if booking_id == "":
                return "The booking ID is missing. Ask the customer for it."

            if not self.customer_said(history, booking_id):
                return "The customer has not given that booking ID. Ask them for it."

            return self.look_up_booking(booking_id)

        if name == "check_class":
            class_id = self.clean(arguments, "class_id")

            if class_id == "":
                return "The class ID is missing. Ask the customer for it."

            if not self.customer_said(history, class_id):
                return "The customer has not given that class ID. Ask them for it."

            return self.check_class(class_id)

        if name == "request_class_change":
            booking_id = self.clean(arguments, "booking_id")
            new_class_id = self.clean(arguments, "new_class_id")

            if booking_id == "" or new_class_id == "":
                return "The booking ID and new class ID are both needed."

            if not self.customer_said(history, booking_id):
                return "The customer has not given that booking ID. Ask them for it."

            if not self.customer_said(history, new_class_id):
                return "The customer has not given that new class ID. Ask them for it."

            return self.request_class_change(booking_id, new_class_id)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing. Ask the customer for it."

            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )

            return self.check_request(number)

        return f"There is no tool named {name}."
