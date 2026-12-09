from src.task3_ticket_management import (
    extract_ticket,
    validate_ticket,
    calculate_priority,
    detect_duplicate,
    route_ticket,
    calculate_sla,
    monitor_sla,
    escalate_ticket
)

from datetime import datetime, timedelta

# TEST 1: Ticket Extraction
ticket = extract_ticket(
    "My order ORD-12345 has not arrived",
    evidence=[]
)

assert ticket["order_id"] == "ORD-12345"
print("TEST 1 PASSED: Ticket Extraction")

# TEST 2: Ticket Validation
result = validate_ticket({
    "issue": "Order not delivered",
    "email": "customer@example.com",
    "phone": "9876543210"
})

assert result["valid"] is True
print("TEST 2 PASSED: Ticket Validation")

# TEST 3: Priority Calculation
priority = calculate_priority(
    severity="critical"
)

assert priority["priority"] == "critical"
print("TEST 3 PASSED: Priority Calculation")

# TEST 4: Duplicate Detection
old_ticket = {
    "ticket_id": "TKT-001",
    "email": "customer@example.com",
    "order_id": "ORD-123",
    "issue": "Order not delivered"
}

new_ticket = {
    "email": "customer@example.com",
    "order_id": "ORD-123",
    "issue": "Order not delivered"
}

result = detect_duplicate(
    new_ticket,
    [old_ticket]
)

assert result["duplicate"] is True
print("TEST 4 PASSED: Duplicate Detection")

# TEST 5: Agent Routing
agents = [{
    "agent_id": "AGENT-01",
    "available": True,
    "skills": ["general"],
    "workload": 2
}]

result = route_ticket(
    {"required_skill": "general"},
    agents
)

assert result["assigned"] is True
print("TEST 5 PASSED: Agent Routing")

# TEST 6: SLA Calculation
sla = calculate_sla(
    datetime.now(),
    "high"
)

assert sla["sla_minutes"] == 240
print("TEST 6 PASSED: SLA Calculation")

# TEST 7: SLA Monitoring
start = datetime.now()
deadline = start + timedelta(hours=4)

result = monitor_sla(start, deadline, start)

assert result["status"] == "within_sla"
print("TEST 7 PASSED: SLA Monitoring")

# TEST 8: Escalation
result = escalate_ticket(
    ticket,
    "Critical customer issue"
)

assert result["escalated"] is True
print("TEST 8 PASSED: Escalation")

print("\nALL TASK 3 TESTS COMPLETED SUCCESSFULLY!")