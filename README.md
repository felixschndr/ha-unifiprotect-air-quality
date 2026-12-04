# UniFi Protect Air Quality for Home Assistant

Adds the air-quality readings of UniFi Protect sensors (e.g. the UP Air Quality / vape detector) to Home Assistant: AQI, vape, CO₂, VOC, NOx, particulate matter, temperature and humidity.

Home Assistant's own [UniFi Protect integration](https://www.home-assistant.io/integrations/unifiprotect) can't show them yet: the public UniFi Protect API only reports vape and threshold *events*, not the readings ([uilibs/uiprotect#1154](https://github.com/uilibs/uiprotect/issues/1154)), and the integration doesn't add features on the private API. This integration reads them from the private API until the public one has them. Then it's no longer needed.

**Table of contents**

<!--TOC-->

- [Requirements](#requirements)
- [Installation](#installation)
- [Setup](#setup)
- [How it works](#how-it-works)
- [Development](#development)

<!--TOC-->

## Requirements

- Home Assistant's UniFi Protect integration, set up with a **local user** (username and password), not only with an API key. This integration reuses that login.

## Installation

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=felixschndr&repository=ha-unifiprotect-air-quality&category=integration)

Or add it by hand: **Settings** > **Marketplace** > **Add from link** > `felixschndr/ha-unifiprotect-air-quality`.

## Setup

[![Open your Home Assistant instance and start setting up UniFi Protect Air Quality.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=unifiprotect_air_quality)

Add the integration and pick your UniFi Protect console. Every sensor that reports air quality gets a device with one entity per reading.

## How it works

- The readings are polled every 30 seconds. UniFi Protect sends them over its websocket too, but the library behind the UniFi Protect integration drops them.
- Since Home Assistant 2026.8 a device belongs to a single integration, so each sensor shows up twice: once from UniFi Protect, once from this integration. Both have the sensor's MAC.
- Each entity has a `status` attribute with Protect's own rating of the reading against the thresholds set in the Protect app (e.g. `neutral`).
- Sensors adopted later show up after reloading the integration.
- Only reading is supported. Settings such as thresholds or the LED ring stay in the Protect app.

## Development

```bash
poetry install
poetry run pytest --cov=custom_components/unifiprotect_air_quality
pre-commit run --all-files
```

To see what your console reports, print the private API's data of every air-quality sensor. It needs a local Protect user and asks for its password:

```bash
poetry run python scripts/dump_sensors.py <console host> <local user> > sensors.json
```
