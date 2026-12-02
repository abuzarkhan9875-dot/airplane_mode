import random

import frappe


def execute():
    tickets = frappe.get_all(
        "Airplane Ticket",
        fields=["name", "flight", "seat", "docstatus"],
    )

    # Seats already taken, per flight (cancelled tickets don't block a seat)
    occupied = {}
    for t in tickets:
        if t.seat and t.docstatus != 2:
            occupied.setdefault(t.flight, set()).add(t.seat)

    all_seats = [
        f"{number}{letter}"
        for number in range(1, 100)
        for letter in "ABCDE"
    ]

    for t in tickets:
        if t.seat:
            continue  # already has a seat, leave it alone

        taken = occupied.setdefault(t.flight, set())
        available = [s for s in all_seats if s not in taken]

        if not available:
            frappe.log_error(
                f"No free seat left on flight {t.flight} for ticket {t.name}",
                "populate_seats patch",
            )
            continue

        seat = random.choice(available)

        # db.set_value writes straight to the DB: no validate/hooks run,
        # and update_modified=False keeps the original modified timestamp
        frappe.db.set_value(
            "Airplane Ticket", t.name, "seat", seat, update_modified=False
        )

        if t.docstatus != 2:
            taken.add(seat)
