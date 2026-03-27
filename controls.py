import requests
import time
from urllib.parse import urljoin
session = requests.Session()
base_url = "https://device:8443/"
LOOP_INTERVAL_SECONDS = 5
site_id = 1
session.verify = ".\\tls-termination\\test_certs\\testca.crt"
session.cert = (".\\tls-termination\\test_certs\\testaggregator.crt", ".\\tls-termination\\test_certs\\testaggregator.key")
session.headers.update({'Content-Type': 'application/sep+xml'})

while True:
    # Poll for control list - this should be done at the poll rate specified in DERProgramList
    #
    # In a real client implementation, the link to DERControlList would be extracted from the DERProgramList rather than hard-coded
    result = session.get(urljoin(base_url, f"edev/{site_id}/derp/1/derc"), params={"l": 10})

    time.sleep(LOOP_INTERVAL_SECONDS)
