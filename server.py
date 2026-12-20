from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("IT Support Server")

# Dummy database
tickets = {
    101: {
        "id": 101,
        "title": "Login issue",
        "status": "open",
        "assigned_to": "Rahul"
    },
    102: {
        "id": 102,
        "title": "Email not working",
        "status": "closed",
        "assigned_to": "Amit"
    },
    103: {
        "id": 103,
        "title": "VPN connection issue",
        "status": "open",
        "assigned_to": "Priya"
    }
}


# TOOL 1: Get ticket details
@mcp.tool()
def get_ticket(ticket_id: int) -> dict:
    """Get details of a support ticket by its ID."""

    ticket = tickets.get(ticket_id)

    if not ticket:
        return {"error": "Ticket not found"}

    return ticket


# TOOL 2: Update ticket status
@mcp.tool()
def update_ticket_status(
    ticket_id: int,
    status: str
) -> dict:
    """Update a ticket status to open, in_progress, or closed."""

    if status not in ["open", "in_progress", "closed"]:
        return {"error": "Invalid status"}

    if ticket_id not in tickets:
        return {"error": "Ticket not found"}

    tickets[ticket_id]["status"] = status

    return {
        "message": "Ticket updated successfully",
        "ticket": tickets[ticket_id]
    }


# TOOL 3: List open tickets
@mcp.tool()
def list_open_tickets() -> list:
    """Get all currently open support tickets."""

    return [
        ticket
        for ticket in tickets.values()
        if ticket["status"] == "open"
    ]

# TOOL 3: List open tickets
@mcp.tool()
def list_all_tickets() -> list:
    """Get all currently all support tickets."""

    return [
        ticket
        for ticket in tickets.values()        
    ]


if __name__ == "__main__":
    mcp.run()
