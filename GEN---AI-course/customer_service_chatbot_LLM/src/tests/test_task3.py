from datetime import datetime

from src.task3_ticket_management.ticket_extractor import extract_ticket
from src.task3_ticket_management.ticket_validator import validate_ticket
from src.task3_ticket_management.priority_engine import calculate_priority
from src.task3_ticket_management.duplicate_detector import (
    detect_duplicate,
    group_related_tickets
)
from src.task3_ticket_management.agent_router import route_ticket
from src.task3_ticket_management.sla_calculator import calculate_sla
from src.task3_ticket_management.sla_monitor import monitor_sla
from src.task3_ticket_management.escalation_manager import (
    escalate_ticket,
    mask_sensitive_data
)


# 1. TICKET EXTRACTION

def test_ticket_extraction():
    ticket = extract_ticket(
        "My order ORD12345 has a problem. "
        "Contact me at test@gmail.com or 9876543210"
    )

    assert ticket["ticket_id"].startswith("TKT-")
    assert ticket["email"] == "test@gmail.com"
    assert ticket["phone"] == "9876543210"
    assert ticket["order_id"] == "ORD12345"
    assert ticket["status"] == "open"


def test_ticket_extraction_without_contact():
    ticket = extract_ticket("My product is damaged")

    assert ticket["email"] is None
    assert ticket["phone"] is None
    assert ticket["issue"] == "My product is damaged"


def test_ticket_extraction_with_evidence():
    evidence = ["invoice.pdf"]

    ticket = extract_ticket("My order is delayed", evidence)

    assert ticket["evidence"] == evidence


# 2. TICKET VALIDATION

def test_valid_ticket():
    ticket = {
        "issue": "My order is delayed",
        "email": "test@gmail.com",
        "phone": "9876543210"
    }

    result = validate_ticket(ticket)

    assert result["valid"] is True
    assert result["errors"] == []


def test_ticket_missing_required_fields():
    ticket = {}

    result = validate_ticket(ticket)

    assert result["valid"] is False
    assert len(result["errors"]) == 3


def test_ticket_invalid_email():
    ticket = {
        "issue": "Order problem",
        "email": "invalid-email",
        "phone": "9876543210"
    }

    result = validate_ticket(ticket)

    assert result["valid"] is False
    assert "Invalid email address" in result["errors"]


def test_ticket_invalid_phone():
    ticket = {
        "issue": "Order problem",
        "email": "test@gmail.com",
        "phone": "12345"
    }

    result = validate_ticket(ticket)

    assert result["valid"] is False
    assert "Invalid phone number" in result["errors"]


# 3. PRIORITY CALCULATION

def test_critical_priority():
    result = calculate_priority(severity="critical")

    assert result["priority"] == "critical"


def test_sla_breach_gives_critical_priority():
    result = calculate_priority(sla_breached=True)

    assert result["priority"] == "critical"


def test_high_priority_for_negative_sentiment():
    result = calculate_priority(
        severity="high",
        sentiment="angry",
        customer_impact="high"
    )

    assert result["priority"] == "high"


def test_low_priority():
    result = calculate_priority(
        severity="low",
        sentiment="neutral",
        customer_impact="low"
    )

    assert result["priority"] == "low"


# 4. DUPLICATE DETECTION

def test_duplicate_ticket_detection():
    new_ticket = {
        "order_id": "ORD123",
        "email": "test@gmail.com",
        "issue": "My order is delayed"
    }

    existing = [{
        "ticket_id": "TKT001",
        "order_id": "ORD123",
        "email": "test@gmail.com",
        "issue": "Order delayed"
    }]

    result = detect_duplicate(new_ticket, existing)

    assert result["duplicate"] is True
    assert result["existing_ticket_id"] == "TKT001"


def test_non_duplicate_ticket():
    new_ticket = {
        "order_id": "ORD999",
        "email": "new@gmail.com",
        "issue": "Product damaged"
    }

    result = detect_duplicate(new_ticket, [])

    assert result["duplicate"] is False


def test_group_related_tickets():
    tickets = [
        {"ticket_id": "T1", "order_id": "ORD123"},
        {"ticket_id": "T2", "order_id": "ORD123"},
        {"ticket_id": "T3", "order_id": "ORD456"}
    ]

    groups = group_related_tickets(tickets)

    assert len(groups["ORD123"]) == 2
    assert len(groups["ORD456"]) == 1


# 5. AGENT ROUTING

def test_agent_routing_success():
    ticket = {"required_skill": "billing"}

    agents = [
        {
            "agent_id": "A1",
            "available": True,
            "skills": ["billing"],
            "workload": 5
        },
        {
            "agent_id": "A2",
            "available": True,
            "skills": ["billing"],
            "workload": 2
        }
    ]

    result = route_ticket(ticket, agents)

    assert result["assigned"] is True
    assert result["agent_id"] == "A2"


def test_agent_routing_outside_business_hours():
    result = route_ticket(
        {"required_skill": "general"},
        [],
        business_hours=False
    )

    assert result["assigned"] is False
    assert result["message"] == "Outside business hours"


def test_agent_routing_no_available_agent():
    ticket = {"required_skill": "billing"}

    agents = [{
        "agent_id": "A1",
        "available": False,
        "skills": ["billing"],
        "workload": 1
    }]

    result = route_ticket(ticket, agents)

    assert result["assigned"] is False


# 6. SLA CALCULATION

def test_sla_calculation():
    created = datetime(2026, 12, 7, 9, 0)

    result = calculate_sla(
        created_at=created,
        priority="medium"
    )

    assert result["sla_minutes"] == 480
    assert result["priority"] == "medium"
    assert datetime.fromisoformat(result["deadline"]) == datetime(
        2026, 12, 7, 17, 0
    )


def test_critical_sla_calculation():
    created = datetime(2026, 12, 7, 9, 0)

    result = calculate_sla(
        created_at=created,
        priority="critical"
    )

    assert result["sla_minutes"] == 60
    assert datetime.fromisoformat(result["deadline"]) == datetime(
        2026, 12, 7, 10, 0
    )


# 7. SLA MONITORING

def test_sla_within_limit():
    created = datetime(2026, 12, 7, 9, 0)
    deadline = datetime(2026, 12, 7, 17, 0)
    now = datetime(2026, 12, 7, 10, 0)

    result = monitor_sla(created, deadline, now)

    assert result["status"] == "within_sla"


def test_sla_warning():
    created = datetime(2026, 12, 7, 9, 0)
    deadline = datetime(2026, 12, 7, 17, 0)
    now = datetime(2026, 12, 7, 15, 30)

    result = monitor_sla(created, deadline, now)

    assert result["status"] == "warning"


def test_sla_breached():
    created = datetime(2026, 12, 7, 9, 0)
    deadline = datetime(2026, 12, 7, 17, 0)
    now = datetime(2026, 12, 7, 18, 0)

    result = monitor_sla(created, deadline, now)

    assert result["status"] == "breached"


# 8. ESCALATION

def test_ticket_escalation():
    ticket = {
        "ticket_id": "TKT001",
        "issue": "My order is delayed"
    }

    result = escalate_ticket(ticket, "SLA breached")

    assert result["escalated"] is True
    assert result["priority"] == "critical"
    assert result["status"] == "escalated"
    assert result["reason"] == "SLA breached"


def test_sensitive_data_masking():
    text = "Contact me at test@gmail.com or 9876543210"

    result = mask_sensitive_data(text)

    assert "test@gmail.com" not in result
    assert "9876543210" not in result
    assert "[EMAIL MASKED]" in result
    assert "[PHONE MASKED]" in result


def test_escalation_masks_contact_details():
    ticket = {
        "ticket_id": "TKT002",
        "issue": "Contact test@gmail.com at 9876543210"
    }

    result = escalate_ticket(ticket, "Urgent issue")

    assert "test@gmail.com" not in result["handoff_summary"]
    assert "9876543210" not in result["handoff_summary"]