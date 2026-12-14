#!/usr/bin/env python3
"""Lee modelo y firmware de un Google Nest Mini en tu red local.

Solo consulta el endpoint local de información del propio altavoz
(http://<ip>:8008/setup/eureka_info). No envía nada a internet y no
necesita tu cuenta de Google.

Uso:
    python3 tools/check_device.py 192.168.1.50
    python3 tools/check_device.py --from-file respuesta.json   # para pruebas
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request

# Compatibilidad conocida de la ruta puente (ver docs/viabilidad.md).
FIRMWARE_COMPATIBLE = {"3.78.540761"}
FIRMWARE_INCOMPATIBLE_PREFIXES = ("3.79.",)

VERSION_RE = re.compile(r"\b\d+\.\d+\.\d+\b")


def fetch_eureka_info(host: str, timeout: float = 5.0) -> dict:
    url = f"http://{host}:8008/setup/eureka_info?options=detail"
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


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


def verdict(versions: list[str]) -> str:
    if any(v in FIRMWARE_COMPATIBLE for v in versions):
        return (
            "COMPATIBLE con la ruta puente hoy (firmware "
            + ", ".join(sorted(FIRMWARE_COMPATIBLE))
            + "). Ojo: una actualización automática puede romperlo."
        )
    if any(v.startswith(FIRMWARE_INCOMPATIBLE_PREFIXES) for v in versions):
        return (
            "NO compatible con la ruta puente hoy: el firmware 3.79.x "
            "todavía no tiene soporte. Quedan la ruta hardware (placa "
            "ESP32-S3) o esperar."
        )
    return (
        "DESCONOCIDO: no se reconoció la versión. Compárala a mano en la "
        "app Google Home (Ajustes > Información del dispositivo > "
        "Versión de firmware de Cast)."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", nargs="?", help="IP o nombre del Nest Mini en tu red local")
    parser.add_argument("--from-file", help="Leer el JSON desde un archivo (pruebas)")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    args = parser.parse_args(argv)

    if args.from_file:
        with open(args.from_file, encoding="utf-8") as handle:
            data = json.load(handle)
    elif args.host:
        try:
            data = fetch_eureka_info(args.host)
        except Exception as error:  # red local: el error exacto importa menos que la guía
            print(f"No se pudo leer el altavoz en {args.host}: {error}", file=sys.stderr)
            print(
                "Comprueba que el Nest Mini está encendido, en la misma red "
                "Wi-Fi que este equipo y que la IP es la suya (mírala en tu "
                "router o en la app Google Home).",
                file=sys.stderr,
            )
            return 1
    else:
        parser.error("Indica la IP del altavoz o usa --from-file")

    name = data.get("name") if isinstance(data, dict) else None
    versions = find_versions(data)
    result = {"name": name, "versions_found": versions, "verdict": verdict(versions)}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Altavoz: {name or '(sin nombre en la respuesta)'}")
        print(f"Versiones encontradas: {', '.join(versions) or 'ninguna'}")
        print(f"Veredicto: {result['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
