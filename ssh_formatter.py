import json
import re
from datetime import datetime, timezone
from ipaddress import ip_address


AUTH = re.compile(
    r"^(?P<result>Accepted|Failed) (?P<auth_method>\S+) for "
    r"(?:invalid user )?(?P<username>\S+) from "
    r"(?P<source_ip>\S+) port (?P<source_port>[0-9]{1,5}) ssh2\b"
)


def format_ssh_entry(entry):
    timestamp = entry.get("__REALTIME_TIMESTAMP")
    if isinstance(timestamp, datetime):
        timestamp = timestamp.astimezone(timezone.utc).isoformat()

    message = entry.get("MESSAGE", "")
    if isinstance(message, bytes):
        message = message.decode("utf-8", errors="replace")

    event = {
        "service": "ssh",
        "timestamp": timestamp,
        "result": "other",
        "username": None,
        "auth_method": None,
        "source_ip": None,
        "source_port": None,
        "message": message,
    }

    match = AUTH.match(message) if isinstance(message, str) else None
    if match:
        fields = match.groupdict()
        port = int(fields["source_port"])
        try:
            address = ip_address(fields["source_ip"])
        except ValueError:
            address = None
        if address is not None and port <= 65535:
            fields["result"] = fields["result"].lower()
            fields["source_ip"] = str(address)
            fields["source_port"] = port
            event.update(fields)

    return json.dumps(event, indent=2, default=str)
