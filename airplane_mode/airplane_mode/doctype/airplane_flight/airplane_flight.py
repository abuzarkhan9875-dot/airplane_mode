import frappe
from frappe import _
from frappe.website.website_generator import WebsiteGenerator


class AirplaneFlight(WebsiteGenerator):
    def before_save(self):
        self.route = f"flights/{frappe.scrub(self.name)}"


def get_list_context(context):
    context.title = _("Flights")
    context.row_template = "airplane_mode/airplane_mode/doctype/airplane_flight/templates/airplane_flight_row.html"
