def validate_ticket(ticket):

    errors = []

    required_fields = [
        "issue",
        "email",
        "phone"
    ]

    for field in required_fields:
        if not ticket.get(field):
            errors.append(
                f"Missing required field: {field}"
            )

    if ticket.get("email"):
        if "@" not in ticket["email"]:
            errors.append("Invalid email address")

    if ticket.get("phone"):
        phone = str(ticket["phone"])

        if not phone.isdigit() or len(phone) != 10:
            errors.append("Invalid phone number")

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }