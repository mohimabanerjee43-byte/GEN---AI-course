from datetime import datetime
from task3_ticket_management.agent_router import route_ticket

from task3_ticket_management.ticket_extractor import extract_ticket
from task3_ticket_management.ticket_validator import validate_ticket
#from task3_ticket_management.priority_engine import calculate_priority
from task3_ticket_management.priority_engine import analyze_ticket_priority

from task3_ticket_management.duplicate_detector import detect_duplicate
from task3_ticket_management.sla_calculator import calculate_sla
from task3_ticket_management.sla_monitor import monitor_sla
from task3_ticket_management.escalation_manager import escalate_ticket


class TicketServices:

    def create_ticket(self, message, email=None, phone=None,
                      existing_tickets=None, sentiment="neutral"):

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Ticket message cannot be empty.")

        ticket = extract_ticket(message)
        ticket["email"] = email
        ticket["phone"] = phone

        validation = validate_ticket(ticket)

        if not validation["valid"]:
            return {
                "success": False,
                "ticket": ticket,
                "validation": validation,
                "message": "Ticket validation failed."
            }

        priority_result = analyze_ticket_priority(message)
        ticket["priority"]=priority_result["priority"]
        ticket["priority_score"]=priority_result["score"]
             
        

        ticket["priority"] = priority_result["priority"]
        ticket["priority_score"] = priority_result["score"]

        # Duplicate detection
        duplicate_result = detect_duplicate(
            ticket,
            existing_tickets or []
        )

        ticket["duplicate_check"] = duplicate_result

        # SLA calculation
        created_at = datetime.fromisoformat(ticket["created_at"])

        sla_result = calculate_sla(
            created_at=created_at,
            priority=ticket["priority"]
        )

        ticket["sla"] = sla_result

        return {
            "success": True,
            "ticket": ticket,
            "validation": validation,
            "priority": priority_result,
            "duplicate": duplicate_result,
            "sla": sla_result,
            "message": "Ticket created successfully."
        }

    def check_sla(self, ticket):
        sla = ticket.get("sla")

        if not sla:
            return {
                "success": False,
                "message": "No SLA information found."
            }

        return monitor_sla(
            created_at=ticket["created_at"],
            deadline=sla["deadline"]
        )

    def escalate(self, ticket, reason):
        return escalate_ticket(ticket, reason)
    def route_support_ticket(self, ticket, agents=None):
        if not agents:
            return {
                "assigned": False,
                "message": "No support agents are currently configured."
            }

        return route_ticket(
            ticket,
            agents,
            business_hours=True
        )