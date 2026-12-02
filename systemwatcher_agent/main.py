import json
import time
from collections import deque
from systemd import journal
from ssh_formatter import format_ssh_entry
from http.client import HTTPConnection, HTTPException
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
    reader.seek_tail()
    reader.get_previous()


    while True:
        for entry in reader:
            response = format_ssh_entry(entry)
            print(response, flush=True)
            event = json.loads(response)

            while True:
                try:
                    status = send_events([event], backend_ip, 8000)
                    break
                except (OSError, HTTPException, RuntimeError) as error:
                    time.sleep(5)

        reader.wait()

