import requests
from urllib.parse import urljoin
session = requests.Session()
base_url = "https://device:8443/"
site_id = 1
session.verify = ".\\tls-termination\\test_certs\\testca.crt"
session.cert = (".\\tls-termination\\test_certs\\testaggregator.crt", ".\\tls-termination\\test_certs\\testaggregator.key")
session.headers.update({'Content-Type': 'application/sep+xml'})


# POST the new EndDevice to the server
#
post_payload = """
<EndDevice xmlns="urn:ieee:std:2030.5:ns">
    <lFDI>5F8A3C7D1E4B9A6C2D0F3E1B7C8D4A9F0B6E2C1D</lFDI>
    <sFDI>25646319569</sFDI>
    <changedTime>1773103220</changedTime>
</EndDevice>"""
result = session.post(urljoin(base_url, "edev"), data=post_payload)
print(f"{result.text} {result.status_code}")

# Get the EndDeviceList to confirm the new EndDevice is registered and find the
# href for the new EndDevice's ConnectionPointLink.
#
result = session.get(urljoin(base_url, "edev"), params={"l": 10})
print(f"{result.text} {result.status_code}")

# Update the connectionPointId via the ConnectionPointLink for the new EndDevice
# In a real client implementation, the link to ConnectionPointLink would be
# extracted from the EndDeviceList response rather than hard-coded
#
put_payload = """
<csipaus:ConnectionPoint xmlns="https://csipaus.org/ns" xmlns:csipaus="https://csipaus.org/ns/v1.3-beta/storage">
    <csipaus:connectionPointId>12345678907</csipaus:connectionPointId>
</csipaus:ConnectionPoint>
"""
result = session.put(urljoin(base_url, f"edev/{site_id}/cp"), data=put_payload)
print(f"{result.text} {result.status_code}")