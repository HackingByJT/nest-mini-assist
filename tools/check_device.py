#!/usr/bin/env python3
"""Lee modelo y firmware de un Google Nest Mini en tu red local.

Solo consulta el endpoint local de información del propio altavoz
(http://<ip>:8008/setup/eureka_info). No envía nada a internet y no
necesita tu cuenta de Google.

Uso:
    python3 tools/check_device.py 192.168.1.50
    python3 tools/check_device.py 192.168.1.50 --json
    python3 tools/check_device.py --from-file respuesta.json   # para pruebas

Códigos de salida: 0 = leído, 1 = no se pudo contactar con el altavoz,
2 = el altavoz respondió algo que no se pudo interpretar.
"""

from __future__ import annotations

import argparse
import json
import re
import socket
import sys
import urllib.error
import urllib.request
from pathlib import Path

FIRMWARE_DATA = Path(__file__).resolve().parents[1] / "data" / "firmware.json"

# Campos del JSON de eureka_info que llevan la versión de Cast, en orden de
# preferencia. Se buscan en la raíz y dentro de "detail".
FIRMWARE_KEYS = ("cast_build_revision", "cast_firmware", "system_build_number")

# x.y.z que no forma parte de algo más largo (p. ej. una IP 192.168.1.50).
VERSION_RE = re.compile(r"(?<![\d.])\d+\.\d+\.\d+(?!\.?\d)")

APP_HINT = (
    "Compara la versión a mano en la app Google Home (mantén pulsado el "
    "altavoz > Ajustes > Información del dispositivo > Versión de firmware "
    "de Cast)."
)


class DeviceError(Exception):
    """Error al leer el altavoz, con un mensaje ya pensado para el usuario."""

    def __init__(self, message: str, hint: str, exit_code: int = 1):
        super().__init__(message)
        self.message = message
        self.hint = hint
        self.exit_code = exit_code


def load_firmware_data(path: Path = FIRMWARE_DATA) -> tuple[set[str], tuple[str, ...]]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    compatible = {entry["version"] for entry in data.get("compatibles", [])}
    prefixes = tuple(entry["prefijo"] for entry in data.get("incompatibles_prefijos", []))
    return compatible, prefixes


def fetch_eureka_info(host: str, timeout: float = 5.0) -> dict:
    url = f"http://{host}:8008/setup/eureka_info?options=detail"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as error:
        raise DeviceError(
            f"El altavoz en {host} respondió con error HTTP {error.code}.",
            "Algunos firmwares recientes ya no exponen esta información sin "
            "autenticación en el puerto 8008. " + APP_HINT,
        ) from error
    except (socket.timeout, TimeoutError) as error:
        raise DeviceError(
            f"El altavoz en {host} no respondió en {timeout:g} s.",
            "Comprueba que está encendido y en la misma red Wi-Fi que este "
            "equipo (las redes de invitados suelen aislar los dispositivos).",
        ) from error
    except urllib.error.URLError as error:
        raise DeviceError(
            f"No se pudo conectar con {host}: {error.reason}",
            "Comprueba que la IP es la del Nest Mini (mírala en tu router o "
            "en la app Google Home) y que estás en la misma red local.",
        ) from error

    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DeviceError(
            f"{host} respondió, pero no con el JSON esperado de un altavoz Cast.",
            "¿Seguro que esa IP es la del Nest Mini? " + APP_HINT,
            exit_code=2,
        ) from error
    if not isinstance(data, dict):
        raise DeviceError(
            f"{host} respondió con un JSON inesperado.", APP_HINT, exit_code=2
        )
    return data


def find_versions(data) -> list[str]:
    """Busca cadenas con forma de versión (x.y.z) en todo el JSON."""
    found: list[str] = []

    def walk(value):
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, str):
            for match in VERSION_RE.findall(value):
                if match not in found:
                    found.append(match)

    walk(data)
    return found


def find_firmware(data) -> tuple[str | None, str]:
    """Devuelve (versión de firmware, de dónde salió).

    Primero mira los campos conocidos; solo si no están, recurre a buscar en
    todo el JSON y únicamente acepta el resultado si es inequívoco.
    """
    if isinstance(data, dict):
        sources = [("", data)]
        if isinstance(data.get("detail"), dict):
            sources.append(("detail.", data["detail"]))
        for key in FIRMWARE_KEYS:
            for prefix, source in sources:
                value = source.get(key)
                if isinstance(value, str):
                    match = VERSION_RE.search(value)
                    if match:
                        return match.group(0), prefix + key

    versions = find_versions(data)
    if len(versions) == 1:
        return versions[0], "búsqueda general"
    return None, "búsqueda general (ambigua)" if versions else "no encontrada"


def verdict(firmware: str | None, firmware_data=None) -> str:
    compatible, incompatible_prefixes = firmware_data or load_firmware_data()
    if firmware is None:
        return "DESCONOCIDO: no se pudo determinar el firmware. " + APP_HINT
    if firmware in compatible:
        return (
            f"COMPATIBLE con la ruta puente hoy (firmware {firmware}). "
            "Ojo: una actualización automática puede romperlo."
        )
    if firmware.startswith(incompatible_prefixes):
        return (
            f"NO compatible con la ruta puente hoy: el firmware {firmware} "
            "todavía no tiene soporte. Quedan la ruta hardware (placa "
            "ESP32-S3) o esperar."
        )
    return (
        f"DESCONOCIDO: el firmware {firmware} no está en data/firmware.json. "
        "Si lo pruebas con la ruta puente, repórtalo para ampliar la tabla."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("host", nargs="?", help="IP o nombre del Nest Mini en tu red local")
    parser.add_argument("--from-file", help="Leer el JSON desde un archivo (pruebas)")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    parser.add_argument("--timeout", type=float, default=5.0, help="Segundos de espera (5)")
    args = parser.parse_args(argv)

    try:
        if args.from_file:
            try:
                with open(args.from_file, encoding="utf-8") as handle:
                    data = json.load(handle)
            except (OSError, json.JSONDecodeError) as error:
                raise DeviceError(
                    f"No se pudo leer {args.from_file}: {error}",
                    "Debe ser el JSON guardado de /setup/eureka_info.",
                    exit_code=2,
                ) from error
        elif args.host:
            data = fetch_eureka_info(args.host, timeout=args.timeout)
        else:
            parser.error("Indica la IP del altavoz o usa --from-file")
    except DeviceError as error:
        if args.json:
            print(json.dumps({"error": error.message, "hint": error.hint}, ensure_ascii=False, indent=2))
        else:
            print(error.message, file=sys.stderr)
            print(error.hint, file=sys.stderr)
        return error.exit_code

    name = data.get("name") if isinstance(data, dict) else None
    firmware, source = find_firmware(data)
    result = {
        "name": name,
        "firmware": firmware,
        "firmware_source": source,
        "versions_found": find_versions(data),
        "verdict": verdict(firmware),
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Altavoz: {name or '(sin nombre en la respuesta)'}")
        print(f"Firmware: {firmware or 'no determinado'} ({source})")
        print(f"Veredicto: {result['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
