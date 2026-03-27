import requests
from urllib.parse import urljoin
session = requests.Session()
base_url = "https://device:8443/"
site_id = 1
session.verify = ".\\tls-termination\\test_certs\\testca.crt"
session.cert = (".\\tls-termination\\test_certs\\testaggregator.crt", ".\\tls-termination\\test_certs\\testaggregator.key")
session.headers.update({'Content-Type': 'application/sep+xml'})

# Discovery process - this should be done at the poll rate specified in DeviceCapability
# In a real client implementation, the links would be extracted from the API responses rather than hard-coded
#
# Device Capability
result = session.get(urljoin(base_url, "/dcap"), params={"l": 10})
# TimeLink
result = session.get(urljoin(base_url, "/tm"), params={"l": 10})
# EndDeviceList
result = session.get(urljoin(base_url, "/edev"), params={"l": 10})
# Client Registration
result = session.get(urljoin(base_url, f"edev/{site_id}/rg"), params={"l": 10})
# DERList
result = session.get(urljoin(base_url, f"edev/{site_id}/der"), params={"l": 10})
# FunctionSet AssignmentList
result = session.get(urljoin(base_url, f"edev/{site_id}/fsa"), params={"l": 10})
# DERProgramList
result = session.get(urljoin(base_url, f"edev/{site_id}/fsa/1/derp"), params={"l": 10})
# DefaultDERControl
result = session.get(urljoin(base_url, f"edev/{site_id}/derp/1/dderc"), params={"l": 10})
print(result.text)
