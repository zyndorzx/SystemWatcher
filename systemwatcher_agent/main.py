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







def _validsshlogs(_events):
    specific_events_list = []


    for event in _events:
        if event["source_ip"] is not None :
            print(json.dumps(event,indent=2))
            specific_events_list.append(json.loads(json.dumps(event,indent=2)))
            print("specific")
            print(specific_events_list)
    return specific_events_list
# test _validsshlogs() 
#with open("specific.json", "w", encoding="utf-8") as file:
#    json.dump(_validsshlogs(events),file,indent=2)




#this will only list the stuff we need
def _specific_ssh(_events, _type):
    # 1 = ALL
    # 2 = Accepted 
    # 3 = rejected
    specific_events_list = []
    _calltype = None
    if _type == 2:
        _calltype = "accepted"
    elif _type == 3:
        _calltype = "failed"
    elif _type == 1:
        return _validsshlogs(_events)

    for event in _events:
        if event["result"] == _calltype :
            print(json.dumps(event,indent=2))
            specific_events_list.append(json.loads(json.dumps(event,indent=2)))
            print("specific")
            print(specific_events_list)
    return specific_events_list


# test _specific_ssh( )
# _specific_ssh(events, 1)
# with open("specific.json", "w", encoding="utf-8") as file:
#    json.dump(_specific_ssh(events,3),file,indent=2)


def getallips(_events):
    iplist = []
    for event in _events:
        ip = event["source_ip"]
        if ip is not None and ip not in iplist:
            iplist.append(ip)
    return iplist

# print(getallips(events))


def flagcheck(_events):
    
    flagged_ips = []
    test_ips = getallips(_events)
    for ip in test_ips:
        failed_counter = 0

        for event in _events:
            if event["source_ip"] == ip and event["result"] == "failed":
                failed_counter += 1

        if failed_counter > 3:
            flagged_ips.append({"source_ip": ip, "failed_count": failed_counter})
    return flagged_ips



# print(flagcheck(events))

            
        
