import frappe
from frappe.model.document import Document
from frappe.utils import flt, today


class VehicleAllocation(Document):

    def validate(self):
        self._warn_weight_mismatch()

    def before_submit(self):
        self._validate_vehicles_table()

    def on_submit(self):
        self.db_set("status", "Confirmed")
        if self.booking:
            frappe.db.set_value("Booking", self.booking, "status", "Allocated")

    def on_cancel(self):
        self.db_set("status", "Cancelled")
        if self.booking:
            booking_status = frappe.db.get_value("Booking", self.booking, "status")
            if booking_status == "Allocated":
                frappe.db.set_value("Booking", self.booking, "status", "Confirmed")

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _validate_vehicles_table(self):
        """
        Validate the Allocated Vehicles table:
        1. At least one row must exist.
        2. Every row must have Vehicle and Driver.
        3. Every row must have No. of Packages > 0.
        4. Number of vehicle rows must equal no_of_packages on the allocation.
        5. Sum of No. of Packages across all rows must equal no_of_packages.
        """
        if not self.vehicles:
            frappe.throw(
                "Please add at least one vehicle in the <b>Allocated Vehicles</b> "
                "table before submitting.",
                title="Vehicles Required"
            )

        booking_packages = int(self.no_of_packages or 0)

        # ── Row-level validation ────────────────────────────────────
        errors = []
        for i, row in enumerate(self.vehicles, start=1):
            row_errors = []
            if not row.vehicle:
                row_errors.append("Vehicle is required")
            if not row.driver:
                row_errors.append("Driver is required")
            if not row.no_of_packages or int(row.no_of_packages) <= 0:
                row_errors.append("No. of Packages must be greater than 0")
            if row_errors:
                errors.append(f"<b>Row {i}</b>: {' | '.join(row_errors)}")

        if errors:
            frappe.throw(
                "Please fix the following issues in the "
                "<b>Allocated Vehicles</b> table:<br><br>"
                + "<br>".join(errors),
                title="Incomplete Vehicle Details"
            )

        # ── Count validation: rows == no_of_packages ───────────────
        row_count = len(self.vehicles)
        if booking_packages and row_count != booking_packages:
            frappe.throw(
                f"The number of vehicle rows (<b>{row_count}</b>) must equal "
                f"the booking's No. of Packages (<b>{booking_packages}</b>). "
                f"Each package must be assigned to exactly one vehicle row.",
                title="Vehicle Row Count Mismatch"
            )

        # ── Sum validation: sum of packages == no_of_packages ──────
        total_assigned_packages = sum(int(r.no_of_packages or 0) for r in self.vehicles)
        if booking_packages and total_assigned_packages != booking_packages:
            frappe.throw(
                f"Total No. of Packages across all rows (<b>{total_assigned_packages}</b>) "
                f"must equal the booking's No. of Packages (<b>{booking_packages}</b>). "
                f"Please adjust the package counts in the vehicle rows.",
                title="Package Count Mismatch"
            )

    def _warn_weight_mismatch(self):
        total_assigned = sum(flt(r.assigned_weight_kg) for r in self.vehicles)
        if total_assigned and flt(self.total_weight_kg):
            if total_assigned > flt(self.total_weight_kg) * 1.05:
                frappe.msgprint(
                    f"Assigned weight ({total_assigned:.2f} KG) exceeds booking cargo "
                    f"weight ({self.total_weight_kg:.2f} KG) by more than 5%.",
                    indicator="orange",
                    title="Weight Warning",
                )

    # ------------------------------------------------------------------
    # Create Waybill(s)
    # ------------------------------------------------------------------

    @frappe.whitelist()
    def create_waybill(self):
        if self.docstatus != 1:
            frappe.throw("Submit the Vehicle Allocation before creating Waybills.")

        if not self.vehicles:
            frappe.throw("No vehicles found in this allocation.")

        booking = frappe.get_doc("Booking", self.booking)
        created = []

        if self.waybill_scope == "All Vehicles (Single Waybill)":
            wb = self._build_waybill(booking, self.vehicles)
            wb.insert()
            created.append(wb.name)
        else:
            for row in self.vehicles:
                wb = self._build_waybill(booking, [row])
                wb.insert()
                created.append(wb.name)

        self.db_set("waybill_count", flt(self.waybill_count) + len(created))
        frappe.db.set_value(
            "Booking", self.booking, "waybill_count",
            flt(booking.waybill_count) + len(created),
        )

        frappe.msgprint(
            f"{len(created)} Waybill(s) created: <b>{', '.join(created)}</b>",
            alert=True,
            indicator="green",
        )
        return created

    def _build_waybill(self, booking, vehicle_rows):
        wb = frappe.new_doc("Waybill")

        wb.booking            = booking.name
        wb.vehicle_allocation = self.name
        wb.waybill_date       = today()

        wb.customer           = booking.customer
        wb.customer_name      = booking.customer_name
        wb.contact_person     = booking.contact_person
        wb.contact_phone      = booking.contact_phone

        wb.origin                 = booking.origin
        wb.origin_address         = booking.origin_address
        wb.destination            = booking.destination
        wb.destination_address    = booking.destination_address
        wb.expected_pickup_date   = self.expected_pickup_date
        wb.expected_delivery_date = self.expected_delivery_date
        wb.distance_km            = booking.distance_km

        wb.cargo_type           = booking.cargo_type
        wb.cargo_description    = booking.cargo_description
        wb.total_weight_kg      = booking.total_weight_kg
        wb.total_volume_cbm     = booking.total_volume_cbm
        wb.no_of_packages       = booking.no_of_packages
        wb.special_instructions = booking.special_instructions

        wb.service_type    = booking.service_type
        wb.rate_type       = booking.rate_type
        wb.base_rate       = booking.base_rate
        wb.currency        = booking.currency or "USD"
        wb.freight_charges = booking.estimated_amount

        for row in vehicle_rows:
            wb.append("vehicles", {
                "vehicle":            row.vehicle,
                "vehicle_plate":      row.vehicle_plate,
                "vehicle_type":       row.vehicle_type,
                "driver":             row.driver,
                "driver_name":        row.driver_name,
                "driver_phone":       row.driver_phone,
                "assigned_weight_kg": row.assigned_weight_kg,
            })

        return wb
