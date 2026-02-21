import frappe
from frappe.model.document import Document


def on_vehicle_save(doc, method):
    """
    Frappe doc_events hook: fires on Vehicle after_insert and on_update.
    If cf_driver_included is checked and no linked driver exists yet,
    auto-create a Driver record and link it back.
    """
    if not doc.cf_driver_included:
        return
    if doc.cf_linked_driver:
        return  # already created

    # Build a driver name from the vehicle plate / make / model
    driver_name = _build_driver_name(doc)

    # Check if a driver with this vehicle link already exists
    existing = frappe.db.get_value("Driver", {"cf_linked_vehicle": doc.name}, "name")
    if existing:
        frappe.db.set_value("Vehicle", doc.name, "cf_linked_driver", existing)
        return

    driver = frappe.new_doc("Driver")
    driver.full_name          = driver_name
    driver.cf_driver_type     = "Rented"
    driver.cf_rental_provider = doc.cf_rental_provider
    driver.cf_linked_vehicle  = doc.name

    driver.flags.ignore_mandatory = True
    driver.insert(ignore_permissions=True)

    # Link back to vehicle
    frappe.db.set_value("Vehicle", doc.name, "cf_linked_driver", driver.name)

    frappe.msgprint(
        f"Driver <b>{driver.name}</b> ({driver_name}) auto-created and linked to this vehicle.",
        alert=True,
        indicator="green",
    )


def _build_driver_name(vehicle_doc):
    parts = []
    if vehicle_doc.make:
        parts.append(vehicle_doc.make)
    if vehicle_doc.model:
        parts.append(vehicle_doc.model)
    if vehicle_doc.license_plate:
        parts.append(f"({vehicle_doc.license_plate})")
    return " ".join(parts) if parts else f"Driver for {vehicle_doc.name}"
