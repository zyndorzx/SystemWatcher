import json
from collections import deque
from systemd import journal
from ssh_formatter import format_ssh_entry
from http.client import HTTPConnection
runtimefilename = "runtimelogs.json"
events = []

backend_ip = "put backend ip here pls"




def send_events(events, ip, port):
    body = json.dumps(events).encode("utf-8")
    connection = HTTPConnection(ip, port, timeout=10)

    try:
        connection.request(
            "POST",
            "/events",
            body=body,
            headers={"Content-Type": "application/json"},
        )
        response = connection.getresponse()

        if not 200 <= response.status < 300:
            raise RuntimeError(f"Backend returned HTTP {response.status}")

        return response.status
    finally:
        connection.close()


with journal.Reader(journal.LOCAL_ONLY) as reader:
    reader.this_boot()
    reader.add_match(_SYSTEMD_UNIT="ssh.service")
    last_five = deque(reader, maxlen=50)
for entry in last_five:
    response = format_ssh_entry(entry)
    print(response)
    events.append(json.loads(response))
#with open(runtimefilename, "w", encoding="utf-8") as file:
#    json.dump(events,file,indent=2)


status = send_events(events, backend_ip, 8000)
print(f"Sent {len(events)} SSH events. Backend returned HTTP {status}.")