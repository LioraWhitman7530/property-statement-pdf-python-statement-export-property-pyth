from datetime import date

from infrai_client import InfraiClient
from statement_service import AccountStatementRequest, Charge, InspectionReminder, MaintenanceRequest, TenantDocument, export_statement


def sample_request() -> AccountStatementRequest:
    return AccountStatementRequest(
        property_name="Maple Court",
        tenant_name="Jordan Lee",
        charges=(Charge("January rent", 1800.0), Charge("Water", 42.50)),
        maintenance_requests=(MaintenanceRequest("Kitchen tap", "scheduled"),),
        tenant_documents=(TenantDocument("Lease renewal", True),),
        inspection_reminders=(InspectionReminder("Annual safety inspection", date(2026, 11, 12)),),
    )


if __name__ == "__main__":
    result = export_statement(InfraiClient(), sample_request(), store=False)
    print(result)

