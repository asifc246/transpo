frappe.ui.form.on("Vehicle Allocation Item", {

    // ── Vehicle selected — auto-fill plate, type, capacity ──────────
    vehicle(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row.vehicle) {
            frappe.model.set_value(cdt, cdn, "vehicle_plate", "");
            frappe.model.set_value(cdt, cdn, "vehicle_type", "");
            frappe.model.set_value(cdt, cdn, "capacity_kg", 0);
            return;
        }
        frappe.db.get_value(
            "Vehicle", row.vehicle,
            ["license_plate", "vehicle_type", "payload"],
            (data) => {
                if (data) {
                    frappe.model.set_value(cdt, cdn, "vehicle_plate", data.license_plate || "");
                    frappe.model.set_value(cdt, cdn, "vehicle_type",  data.vehicle_type  || "");
                    frappe.model.set_value(cdt, cdn, "capacity_kg",   data.payload       || 0);
                }
            }
        );
    },

    // ── Driver selected — auto-fill name, phone ─────────────────────
    driver(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row.driver) {
            frappe.model.set_value(cdt, cdn, "driver_name",  "");
            frappe.model.set_value(cdt, cdn, "driver_phone", "");
            return;
        }
        frappe.db.get_value(
            "Driver", row.driver,
            ["full_name", "cell_number"],
            (data) => {
                if (data) {
                    frappe.model.set_value(cdt, cdn, "driver_name",  data.full_name   || "");
                    frappe.model.set_value(cdt, cdn, "driver_phone", data.cell_number || "");
                }
            }
        );
    },

    // ── Validate packages on change ─────────────────────────────────
    no_of_packages(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (row.no_of_packages !== undefined && row.no_of_packages !== null
            && parseInt(row.no_of_packages) <= 0) {
            frappe.msgprint({
                message: __("Row {0}: No. of Packages must be greater than 0.", [row.idx]),
                indicator: "orange",
            });
        }
    },
});

    // Trigger parent counter when packages updated
    no_of_packages(frm) {
        frm.trigger("show_package_counter");
    },
