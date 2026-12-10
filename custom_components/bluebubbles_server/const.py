"""Constants for BlueBubbles Server."""

from datetime import timedelta
from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "bluebubbles_server"
DEFAULT_PORT = 1234
SCAN_INTERVAL = timedelta(seconds=60)
