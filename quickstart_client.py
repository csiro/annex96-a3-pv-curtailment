""" Quickstart client script for interacting with the Envoy server.
    This script performs discovery and periodically checks for DERControl updates.
"""
from loguru import logger
import requests
import time
from urllib.parse import urljoin
import xml.dom.minidom

DISCOVERY_INTERVAL_SECONDS = 300
LOOP_INTERVAL_SECONDS = 5
DEFAULT_SITE_ID = 1
DEFAULT_CONTROL_GROUP_ID = 1

def log_response(response, status_code=None):
    """Helper function to log API responses."""
    if response is not None:
        pretty_xml = xml.dom.minidom.parseString(response).toprettyxml(indent="  ", newl="\n")
        pretty_xml = "\n".join([line for line in pretty_xml.splitlines() if line.strip()])
        logger.debug(f"API Response:\n{pretty_xml}")
    else:
        if status_code is not None:
            logger.warning(f"Failed to retrieve data: {status_code}")
        else:
            logger.warning("Received empty response from API.")

def perform_discovery(site_id):
    """ Performs the discovery process by making API calls to the Envoy server.
        Paths to the resources are hard-coded, but the links would be extracted from the
        API in a real client implementation.
    """
    # DeviceCapability
    get_and_log_response(urljoin(base_url, f"dcap"))

    # TimeLink
    get_and_log_response(urljoin(base_url, f"tm"))

    # EndDeviceList
    get_and_log_response(urljoin(base_url, f"edev"))

    # EndDevice
    get_and_log_response(urljoin(base_url, f"edev/{site_id}"))

    # Registration
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/rg"))

    # DERList
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/der"))

    # DER
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/der/1"))

    # FunctionSetAssignmentList
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/fsa"))

    # DERProgramList
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/fsa/1/derp"))

    # DERProgram
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/derp/1"))

    # Get DefaultDERControl
    get_and_log_response(urljoin(base_url, f"edev/{site_id}/derp/{DEFAULT_CONTROL_GROUP_ID}/dderc"))

def get_and_log_response(path):
    """Helper function to get a response from the API and log it."""
    result = session.get(
        path,
        params={"l": 10},
        timeout=5
    )

    if result:
        log_response(result.text, result.status_code)
    else:
        logger.warning(f"Failed to retrieve data from {path}")

if __name__ == "__main__":
    # Add a logger
    logger.add(f"c:/temp/client_{int(time.time())}.log", rotation="1 day", retention=7, level="DEBUG")

    # Create requests session with TLS configuration
    base_url = "https://device:8443/"
    session = requests.Session()
    session.verify = ".\\tls-termination\\test_certs\\testca.crt"
    session.cert = (
        ".\\tls-termination\\test_certs\\testaggregator.crt",
        ".\\tls-termination\\test_certs\\testaggregator-unencrypted.key"
    )
    session.headers.update({
        'Content-Type': 'application/sep+xml'
    })

    last_discovery = 0
    site_id = DEFAULT_SITE_ID
    while True:
        now = time.time()
        if now - last_discovery > DISCOVERY_INTERVAL_SECONDS:
            # Perform discovery every DISCOVERY_INTERVAL_SECONDS seconds
            #
            logger.debug("Performing discovery...")
            perform_discovery(site_id)
            last_discovery = now

        # Check for DERControlList every cycle
        #
        path = f"edev/{site_id}/derp/{DEFAULT_CONTROL_GROUP_ID}/derc"
        result = session.get(
            urljoin(base_url, path),
            params={"l": 10},
            timeout=5
        )

        if result:
            log_response(result.text, result.status_code)
        else:
            logger.warning(f"Failed to retrieve data from {path}")

        time.sleep(LOOP_INTERVAL_SECONDS)
