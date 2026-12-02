# Copyright (c) 2026, abuzar and contributors
# For license information, please see license.txt

import random

import frappe
from frappe.model.document import Document


class AirplaneTicket(Document):

    def validate(self):
        self.remove_duplicate_add_ons()
        self.calculate_total_amount()

    def before_insert(self):
        self.assign_seat()

    def remove_duplicate_add_ons(self):
        unique_add_ons = []
        seen_items = set()

        for row in self.add_ons:
            if row.item not in seen_items:
                seen_items.add(row.item)
                unique_add_ons.append(row)

        self.set("add_ons", unique_add_ons)

    def calculate_total_amount(self):
        add_ons_total = sum(row.amount or 0 for row in self.add_ons)
        self.total_amount = (self.flight_price or 0) + add_ons_total

    def assign_seat(self):
        # Keep a seat that was already set manually
        if self.seat:
            return

        occupied_seats = set()
        if self.flight:
            occupied_seats = set(
                frappe.get_all(
                    "Airplane Ticket",
                    filters={"flight": self.flight, "docstatus": ["!=", 2]},
                    pluck="seat",
                )
            )

        # All possible seats: 1A ... 99E
        all_seats = [
            f"{number}{letter}"
            for number in range(1, 100)
            for letter in "ABCDE"
        ]
        available_seats = [s for s in all_seats if s not in occupied_seats]

        if not available_seats:
            frappe.throw("No available seats!")

        self.seat = random.choice(available_seats)
