"""Set up a panel by explicitly entering its network address."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT

from . import DOMAIN
from .protocol import AirGuardClient, PORT, ProtocolError


class AirGuardConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Check the panel with read-only requests before saving."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip().lower()
            port = user_input[CONF_PORT]
            if not host:
                errors[CONF_HOST] = "invalid_host"
            else:
                await self.async_set_unique_id(f"{host}:{port}", raise_on_progress=False)
                self._abort_if_unique_id_configured()
                client = AirGuardClient(host, port)
                try:
                    name = await client.get_name()
                    await client.get_state()
                except (OSError, TimeoutError, ProtocolError, UnicodeError):
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=name, data={CONF_HOST: host, CONF_PORT: port}
                    )
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=PORT): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=65535)
                ),
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )
