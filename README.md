# NetBox Device View Plugin

![Version](https://img.shields.io/pypi/v/netbox-device-view)
![Downloads](https://img.shields.io/pypi/dm/netbox-device-view)
![CI](https://github.com/peterbaumert/netbox-device-view/actions/workflows/test.yml/badge.svg)
![License](https://img.shields.io/github/license/peterbaumert/netbox-device-view)

See the ports of a device the way they look in the rack. The plugin adds a **Device View** tab to each device in NetBox and draws its front and rear panel as a scalable SVG, with the state of every port from your NetBox data.

![A two-member switch stack in the Device View tab, with the popover of a connected port](https://github.com/peterbaumert/netbox-device-view/blob/main/docs/assets/example_view.png?raw=true)

**Full documentation: [peterbaumert.github.io/netbox-device-view](https://peterbaumert.github.io/netbox-device-view/)**

## Features

- **Port states at a glance:** green is connected, yellow has a cable but no far end, grey is free and red is disabled.
- **Links on every port:** hover over a port to see its far end and open the cable trace, or click it to open the component.
- **Virtual chassis:** all members are shown on one page.
- **Module variants:** the panel changes with the installed module, for example an uplink module.
- **Simple layouts:** a short YAML text per device type. You can import layouts from a NetBox Data Source, for example a Git repository.
- **API:** other tools can get the [rendered layout](https://peterbaumert.github.io/netbox-device-view/rendered-layout-api/) of a device.

### Cable colours

Fill each port with the colour of its cable. A cable without a colour gets stripes.

![Switch ports filled with their cable colours](https://github.com/peterbaumert/netbox-device-view/blob/main/docs/assets/cable-colors.png?raw=true)

### Patch panels

Front and rear side of a panel, one above the other.

![Front and rear of a 24-port fibre patch panel](https://github.com/peterbaumert/netbox-device-view/blob/main/docs/assets/patch-panel.png?raw=true)

### Hardware artwork

Draw sockets, fans, vents and more with [built-in shapes](https://peterbaumert.github.io/netbox-device-view/svg-renderer/#optional-hardware-artwork-web-svg). Ports with artwork keep their state colour, link and popover.

![An appliance with RJ45, SFP, USB, fan and power socket artwork](https://github.com/peterbaumert/netbox-device-view/blob/main/docs/assets/hardware-artwork.png?raw=true)

## Requirements

- Python 3.12+
- NetBox 4.5+ (see [COMPATIBILITY.md](https://github.com/peterbaumert/netbox-device-view/blob/main/COMPATIBILITY.md))

## Installation

Install from PyPI into the NetBox virtual environment:

```bash
source /opt/netbox/venv/bin/activate
pip install netbox-device-view
```

Add to `local_requirements.txt` to survive NetBox upgrades:

```bash
echo netbox-device-view >> /opt/netbox/local_requirements.txt
```

Enable in `configuration.py`:

```python
PLUGINS = ["netbox_device_view"]
```

Run migrations and collect static files:

```bash
cd /opt/netbox/netbox
python manage.py migrate netbox_device_view
python manage.py collectstatic --no-input
```

## Your first layout

Go to *Plugins → Device Views → Add*, select a device type and enter a YAML layout. This one draws a 24-port switch with two rows, odd ports on top:

```yaml
version: 1
canvas:
  columns: 12
  rows: 2
views:
  front:
    rows:
      - sequence:
          kind: interface
          prefix: "gigabitethernet0-"
          start: 1
          count: 24
          pattern: top-odd
```

The form lists the port keys of the selected device type, for example `gigabitethernet0-1` for `GigabitEthernet1/0/1`. Ready-made layouts for some Cisco and Ubiquiti devices and generic patch panels are in [`examples/yaml`](https://github.com/peterbaumert/netbox-device-view/tree/main/examples/yaml).

The older CSS layouts and the CSS render mode still work, but they are deprecated. See [Move to SVG](https://peterbaumert.github.io/netbox-device-view/svg-renderer/#move-to-svg).

## More

- [Configuration](https://peterbaumert.github.io/netbox-device-view/configuration/)
- [YAML layout reference](https://peterbaumert.github.io/netbox-device-view/layout-yaml/)
- [Import from a Data Source](https://peterbaumert.github.io/netbox-device-view/import-from-data-source/)
- [Troubleshooting](https://peterbaumert.github.io/netbox-device-view/troubleshooting/)
- [Changelog](https://github.com/peterbaumert/netbox-device-view/blob/main/CHANGELOG.md)
