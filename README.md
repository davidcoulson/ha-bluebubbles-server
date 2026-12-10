# BlueBubbles Server for Home Assistant

Monitors a [BlueBubbles Server](https://bluebubbles.app) (the Mac app that bridges iMessage) so Home Assistant can tell you when it stops working. It only reads from the server; it does not send messages.

## Entities

One device per server, with:

| Entity | What it shows |
| --- | --- |
| **Server** (connectivity) | On while the server answers. Turns **off** (not unavailable) when it stops answering, so automations can trigger on it. |
| **iMessage signed in** | On while BlueBubbles detects an iMessage account in Messages. Off means Messages was signed out. |
| **Messages** | Total messages in the Mac's Messages database. |
| **Server update** (diagnostic) | On when a newer BlueBubbles Server release is out. |
| **Private API** (diagnostic) | Whether the Private API is enabled. |
| **iMessage account** (diagnostic) | The iMessage address the server detected. |
| **Chats**, **Private API helper** | Disabled by default. |

The device shows the BlueBubbles Server version and the macOS version. The server is polled every 60 seconds.

## Install

In the Marketplace (HACS), add `https://github.com/davidcoulson/ha-bluebubbles-server` as a custom repository of type Integration, install **BlueBubbles Server** and restart Home Assistant. Or copy `custom_components/bluebubbles_server` into your configuration's `custom_components` folder.

## Set up

Settings → Devices & services → Add integration → **BlueBubbles Server**, then enter:

- **Server URL**: the server's local address, for example `http://10.0.0.5:1234`.
- **Password**: the server password set in BlueBubbles Server.

The connection is checked before the entry is saved. If the password changes later, Home Assistant asks for the new one.

Diagnostics leave out the password, the iMessage account, the Mac's name and its IP addresses.

## Example alert

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.bluebubbles_mac_mini_server
    to: "off"
    for: "00:05:00"
actions:
  - action: notify.notify
    data:
      message: BlueBubbles stopped answering.
```

## Development

`scripts/develop` starts a local Home Assistant with this integration (use the devcontainer). Tests: `pip install -r requirements_test.txt && pytest`.
