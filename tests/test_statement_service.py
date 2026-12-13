from datetime import date

from src.statement_service import AccountStatementRequest, Charge, InspectionReminder, MaintenanceRequest, TenantDocument, render_statement


def test_overdue_inspection_marks_statement_for_attention() -> None:
    request = AccountStatementRequest(
        property_name="Maple Court",
        tenant_name="Jordan Lee",
        charges=(Charge("Rent", 1800.0),),
        maintenance_requests=(MaintenanceRequest("Boiler", "open"),),
        tenant_documents=(TenantDocument("Lease", True),),
        inspection_reminders=(InspectionReminder("Safety inspection", date(2026, 1, 10)),),
    )

    status, markdown = render_statement(request, today=date(2026, 1, 11))

    assert status == "attention_required"
    assert "Safety inspection: due 2026-01-10" in markdown
    assert "Total: $1800.00" in markdown

