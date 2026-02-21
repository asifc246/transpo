import json
import os
import frappe


def execute():
    """
    Patch: install custom fields for Vehicle and Driver DocTypes.
    Runs on bench migrate.
    """
    fixture_path = os.path.join(
        os.path.dirname(__file__), "..", "custom", "custom_fields.json"
    )

    with open(fixture_path) as f:
        custom_fields = json.load(f)

    for cf in custom_fields:
        fieldname = cf["fieldname"]
        dt        = cf["dt"]

        if frappe.db.exists("Custom Field", {"dt": dt, "fieldname": fieldname}):
            # Update existing
            doc = frappe.get_doc("Custom Field", {"dt": dt, "fieldname": fieldname})
            doc.update(cf)
            doc.save(ignore_permissions=True)
        else:
            # Create new
            doc = frappe.new_doc("Custom Field")
            doc.update(cf)
            doc.insert(ignore_permissions=True)

    frappe.db.commit()
    print("✓ Cargo Flow: Custom fields for Vehicle and Driver installed.")
