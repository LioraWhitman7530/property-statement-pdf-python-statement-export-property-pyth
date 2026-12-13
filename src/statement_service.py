"""Typed property-management statement decision and rendering."""

from dataclasses import dataclass
from datetime import date
from typing import Any


@dataclass(frozen=True)
class MaintenanceRequest:
    title: str
    status: str


@dataclass(frozen=True)
class TenantDocument:
    name: str
    received: bool


@dataclass(frozen=True)
class InspectionReminder:
    label: str
    due_on: date


@dataclass(frozen=True)
class Charge:
    label: str
    amount: float


@dataclass(frozen=True)
class AccountStatementRequest:
    property_name: str
    tenant_name: str
    charges: tuple[Charge, ...]
    maintenance_requests: tuple[MaintenanceRequest, ...]
    tenant_documents: tuple[TenantDocument, ...]
    inspection_reminders: tuple[InspectionReminder, ...]


def render_statement(request: AccountStatementRequest, today: date | None = None) -> tuple[str, str]:
    as_of = today or date.today()
    overdue = [item for item in request.inspection_reminders if item.due_on < as_of]
    status = "attention_required" if overdue else "ready"
    total = sum(item.amount for item in request.charges)
    lines = [f"# Account statement: {request.property_name}", f"Tenant: {request.tenant_name}", f"Status: {status}", "", "## Charges"]
    lines.extend(f"- {item.label}: ${item.amount:.2f}" for item in request.charges)
    lines.append(f"- Total: ${total:.2f}")
    lines.extend(["", "## Maintenance requests"])
    lines.extend(f"- {item.title}: {item.status}" for item in request.maintenance_requests)
    lines.extend(["", "## Tenant documents"])
    lines.extend(f"- {item.name}: {'received' if item.received else 'pending'}" for item in request.tenant_documents)
    lines.extend(["", "## Inspection reminders"])
    lines.extend(f"- {item.label}: due {item.due_on.isoformat()}" for item in request.inspection_reminders)
    return status, "\n".join(lines) + "\n"


def export_statement(client: Any, request: AccountStatementRequest, store: bool = False) -> dict[str, Any]:
    status, markdown = render_statement(request)
    return {"status": status, "pdf": client.generate_pdf(markdown, store=store), "usage": client.usage_timeseries()}

