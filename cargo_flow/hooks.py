app_name = "cargo_flow"
app_title = "Cargo Flow"
app_publisher = "Your Company"
app_description = "Cargo management workflow: Booking → Vehicle Allocation → Waybill → Invoice"
app_email = "info@yourcompany.com"
app_license = "MIT"
app_version = "1.0.0"

required_apps = ["erpnext"]

doc_events = {
    "Vehicle": {
        "after_insert": "cargo_flow.cargo_flow.custom.vehicle_hooks.on_vehicle_save",
        "on_update":    "cargo_flow.cargo_flow.custom.vehicle_hooks.on_vehicle_save",
    }
}

fixtures = [
    # Roles
    {
        "doctype": "Role",
        "filters": [
            ["role_name", "in", ["Cargo Booking Agent", "Logistics Manager", "Cargo Admin"]]
        ]
    },
    # Custom Fields for Vehicle and Driver
    {
        "doctype": "Custom Field",
        "filters": [
            ["name", "in", [
                "Vehicle-cf_rental_section",
                "Vehicle-cf_is_rented",
                "Vehicle-cf_provider_type",
                "Vehicle-cf_rental_provider",
                "Vehicle-cf_provider_name",
                "Vehicle-cf_rental_col1",
                "Vehicle-cf_rate_type",
                "Vehicle-cf_rental_rate",
                "Vehicle-cf_rental_col2",
                "Vehicle-cf_driver_included",
                "Vehicle-cf_fuel_included",
                "Vehicle-cf_maintenance_included",
                "Vehicle-cf_linked_driver",
                "Driver-cf_driver_section",
                "Driver-cf_iqama_number",
                "Driver-cf_license_number",
                "Driver-cf_driver_col1",
                "Driver-cf_driver_type",
                "Driver-cf_rental_provider",
                "Driver-cf_linked_vehicle"
            ]]
        ]
    },
    # Reports
    {
        "doctype": "Report",
        "filters": [
            ["name", "in", [
                "Booking Summary",
                "Vehicle Utilization",
                "Waybill Status Report",
                "Revenue Invoice Report",
            ]]
        ]
    },
    # Workspace
    {
        "doctype": "Workspace",
        "filters": [["name", "in", ["Cargo Flow"]]]
    },
    # Dashboard Charts
    {
        "doctype": "Dashboard Chart",
        "filters": [["name", "in", ["Bookings by Status", "Monthly Revenue"]]]
    },
]
