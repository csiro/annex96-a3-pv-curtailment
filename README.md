# IEA EBC Annex 96 - CSIP-AUS PV Curtailment

This repository is provided as supplementary material to the IEA EBC Annex 96 Common Exercise A3 Use Case II: PV Generation Curtailment presentation given by CSIRO on April 16th, 2026.
This repository contains resources to enable the replication of interactions between a CSIP-AUS Utility Server and client, as per the Australian use case of Flexible Exports. This resource provides instructions for standing up the open-source Utility Server developed by the Australian National University, called Envoy, as well as a script for accessing the admin API of the server to configure the required controls. Also, provided are simple, quickstart client scripts which replicate the way a real CSIP-AUS client would retrieve the controls from the server's CSIP-AUS interface.

## Folder Contents

```
annex96-a3-pv-curtailment/
├── README.md                        # This file
├── pypoetry.toml                    # Poetry config file for Python dependencies
├── poetry.lock                      # Poetry lock file
├── gen11_server_script.py           # Envoy admin script for setting up controls for GEN-11 test
├── quickstart_client.py             # Quickstart client script
├── discovery.py                     # Simple client discovery script
├── registration.py                  # Simple client registration script
├── controls.py                      # Simple client controls script
├── tls-termination                  # Empty directory structure for storing the TLS certificates
    |── test_certs
├── sample_data/                     # GEN-11 Flexible Exports demo data
├── presentation/                    # Presentation slides
```

## Installation of this Repository

```bash
pip install -r requirements.txt
```

## Deployment of the Envoy Utility Server

Envoy is an open-source Utility Server and the official CSIP-AUS Reference Server, developed by the Centre for Energy Systems at the Australian National University in Canberra, Australia. The ANU CES has taken on the role of providing Australia’s official CSIP-AUS testing and certification service, established to ensure consistency in interpretation and deployment of CSIP-AUS across Australia.
Download the open-source repository from `https://github.com/bsgip/envoy`. The repository contains a demo folder with a Docker compose file that enables deploying a demonstration version of the Envoy server. The README.md file in that directory contains comprehensive instructions for building the Docker image and standing up the Docker containers for the demo.
The first time the server is stood up, it will generate a set of server and client TLS certificates. The README contains instructions on where to find the generated client certificates, the purpose of each one and a sample curl command for using them.
Please note, the demo version of Envoy is only designed to be accessed from `localhost`. In order to access the TLS termination container from a remote machine, a small change to the docker-compose.yaml file is required. In the `tls-termination` section of the file, `127.0.0.1` is specified as the only interface that can access the container. If you want to open the container to access from any interface, change the ports section to this:

```yaml
ports:
    - 0.0.0.0:8443:443
```

Alternatively, you can restrict access to a specific interface by specifying the ip address of the server on that interface, eg:

```yaml
ports:
    - <server ip address>:8443:443
```

The demo version of the Envoy server only accepts requests from three urls:

| Url      | Description                        |
|----------|------------------------------------|
| device | Required by the TLS termination for requests to access the CSIP-AUS interface if not accessing from localhost |
| admin  | Required by the TLS termination for requests to access the Envoy Admin interface if not accessing from localhost |
| localhost | Requests from localhost are able to access either interface. |

## Device Registration
When the Envoy server is first stood up, it will know about your aggregator because of the certificate you'll use to access the server. However, you'll need to register a site device in order for the server to issue controls to this device.
For the purposes of using the Quickstart scripts, this device doesn't need to actually exist, we just want to generate communication between the client and server. Running the discovery Quickstart script will register a device with an LFDI of `5F8A3C7D1E4B9A6C2D0F3E1B7C8D4A9F0B6E2C1D` and assign it a ConnectionPointId of `12345678907`.

```bash
python discovery.py
```

This device will be created in the server and will be given a default site ID of 1. The site ID for the device can be confirmed by using Postman to call the sites list on the Admin interface. See the Postman Collection.


## GEN-11 Server Configuration Script

Envoy includes an Admin interface for configuring the Utility Server with conditions required for CSIP-AUS standard tests. A Postman Collection for this Admin  interface can be found in the Envoy repository. This repository contains a script for configuring the server with the DERControls it would need to serve for the GEN-11 CSIP-AUS Standard Test. GEN-11 is the variable export limit test that tests the client's ability to curtail PV generation as the export limit reduces to zero.

Any client attempting to access the Envoy server will need to utilise the TLS certificates generated by the server when it was first stood up.
Find the certificates in the `demo/tls-termination/test_certs/` directory of the server, and copy the testaggregator files from the server to the location of the client implementation. If usiing the Quickstart Client scripts, copy the files to the `tls-termination/test_certs/` of this repository.
Please note, some versions of Python cannot use encrypted keys with the requests library. In that case, the key can be decrypted with the openssl command:

```bash
openssl rsa -in testaggregator.key -out testaggregator-unencrypted.key
```

Also note, the Envoy Admin interface will only accept requests from the `admin` url. This requires the need to add `admin` to your machine's hosts file in order to access the server.

```hosts
<client machine ip address> admin
```

Usage:
```bash
python gen11_server_script.py
```

## ANU Reference Client
The Envoy repository contains Postman Collections for accessing both the Envoy and Envoy Admin interfaces. The Envoy Postman Collection serves as the official CSIP-AUS Reference Client.
The Envoy README.md file contains instructions for using the test certificates to connect to the server from Postman.

## Quickstart Client Scripts
This repository contains a Quickstart Client script that can be used to demonstrate the interactions between a CSIP-AUS client and the Utility Server.
This requires the need to add `device` to your client machine's hosts file in order to access the server.

```hosts
<client machine ip address> device
```

Running the Quickstart client will cause it to perform discovery and start polling the server for controls.

```bash
python quickstart_client.py
```
