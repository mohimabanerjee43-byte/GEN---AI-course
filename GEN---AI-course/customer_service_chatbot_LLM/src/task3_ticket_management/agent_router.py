def route_ticket(ticket, agents, business_hours=True):

    if not business_hours:

        return {
            "assigned": False,
            "message": "Outside business hours"
        }

    required_skill = ticket.get(
        "required_skill", "general"
    )

    available_agents = []

    for agent in agents:

        if not agent.get("available", False):
            continue

        if required_skill not in agent.get(
            "skills", []
        ) and "general" not in agent.get(
            "skills", []
        ):
            continue

        available_agents.append(agent)

    if not available_agents:

        return {
            "assigned": False,
            "message": "No suitable agent available"
        }

    selected_agent = min(
        available_agents,
        key=lambda x: x.get("workload", 0)
    )

    return {
        "assigned": True,
        "agent_id": selected_agent["agent_id"],
        "message": "Ticket assigned successfully"
    }