from datetime import timedelta

DOMAIN = "unifiprotect_air_quality"
PROTECT_DOMAIN = "unifiprotect"

CONF_PROTECT_ENTRY_ID = "protect_entry_id"

# The websocket updates that uiprotect hands out don't contain the readings, so they are polled.
POLL_INTERVAL = timedelta(seconds=30)
