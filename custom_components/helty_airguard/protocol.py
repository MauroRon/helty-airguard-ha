"""Local Air Guard commands supported by the integration."""

import asyncio
from dataclasses import dataclass

PORT = 5001


class ProtocolError(Exception):
    """The panel did not return the expected response."""


@dataclass(frozen=True)
class Readings:
    indoor_temperature: float
    outdoor_temperature: float
    humidity: float
    co2: int | None
    voc: int | None


@dataclass(frozen=True)
class PanelState:
    mode: int
    readings: Readings | None
    sensors_enabled: bool
    panel_led: bool


def parse_fields(reply: str, *headers: str) -> list[int]:
    """Decode a status or sensor frame."""
    header, *fields = reply.split(",")
    if header not in headers or len(fields) != 15:
        raise ProtocolError("Unexpected frame from Air Guard panel")
    try:
        return [int(field) for field in fields]
    except ValueError as err:
        raise ProtocolError("Invalid numeric field from Air Guard panel") from err


class AirGuardClient:
    """Issue one command per connection and serialize access to the panel."""

    def __init__(self, host: str, port: int = PORT) -> None:
        self.host = host
        self.port = port
        self._lock = asyncio.Lock()

    async def _exchange(self, command: str) -> str:
        async with asyncio.timeout(4):
            reader, writer = await asyncio.open_connection(
                self.host, self.port, limit=1024
            )
            try:
                writer.write(command.encode("ascii") + b"\r\n\r")
                await writer.drain()
                while line := await reader.readline():
                    if reply := line.decode("latin-1").strip():
                        return reply
                raise ProtocolError("Empty response from Air Guard panel")
            except ValueError as err:
                raise ProtocolError("Oversized response from Air Guard panel") from err
            finally:
                writer.close()
                await writer.wait_closed()

    async def get_name(self) -> str:
        async with self._lock:
            reply = await self._exchange("VMNM?")
        if not reply.startswith("VMNM ") or not reply[5:].strip():
            raise ProtocolError("Invalid Air Guard panel name")
        return reply[5:].strip()

    async def get_state(self) -> PanelState:
        async with self._lock:
            status = parse_fields(await self._exchange("VMGH?"), "VMGO")
            if status[0] not in range(8):
                raise ProtocolError("Unknown ventilation mode")
            readings = None
            try:
                fields = parse_fields(await self._exchange("VMGI?"), "VMIO", "VMGI")
            except (OSError, TimeoutError, ProtocolError):
                pass
            else:
                readings = Readings(
                    fields[0] / 10,
                    fields[1] / 10,
                    fields[2] / 10,
                    fields[3] if fields[3] > 0 else None,
                    fields[10] if fields[10] >= 0 else None,
                )
            return PanelState(status[0], readings, status[3] == 0, status[1] != 0)

    async def set_mode(self, mode: int) -> None:
        if mode not in range(8):
            raise ValueError("Invalid ventilation mode")
        await self._write_command(f"VMWH000000{mode}")

    async def set_sensors(self, enabled: bool) -> None:
        await self._write_command("VMWH0300000" if enabled else "VMWH0300002")

    async def set_panel_led(self, enabled: bool) -> None:
        await self._write_command("VMWH0100010" if enabled else "VMWH0100000")

    async def reset_filter(self) -> None:
        """Reset the panel's filter maintenance counter."""
        await self._write_command("VMWH0417744")

    async def _write_command(self, command: str) -> None:
        async with self._lock:
            reply = await self._exchange(command)
        if reply != "OK":
            raise ProtocolError("The Air Guard panel rejected the command")
