#!/usr/bin/env python3
"""Actualiza el bloque de diseño del README según el día y la hora.

Uso:
    python scripts/update_profile.py
    python scripts/update_profile.py --at 2026-12-26T22:00   # simular fecha/hora
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "design_schedule.json"
README_PATH = ROOT / "README.md"
DESIGNS_DIR = ROOT / "designs"

START = "<!-- DESIGN:START -->"
END = "<!-- DESIGN:END -->"

DAY_KEYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
DESIGN_NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def parse_hhmm(value: str) -> time:
    try:
        hour, minute = value.split(":")
        return time(int(hour), int(minute))
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(
            f"Hora inválida {value!r}: usa el formato HH:MM (ej. '20:00')."
        ) from exc


def in_time_range(now: time, start: time, end: time) -> bool:
    """True si `now` está en [start, end). Si start >= end, el rango cruza medianoche."""
    if start == end:
        return True
    if start < end:
        return start <= now < end
    return now >= start or now < end


def validate_design(name: str, context: str) -> None:
    if not isinstance(name, str) or not DESIGN_NAME_RE.match(name):
        raise SystemExit(f"{context}: nombre de diseño inválido {name!r}.")
    if not (DESIGNS_DIR / f"{name}.svg").is_file():
        disponibles = ", ".join(sorted(p.stem for p in DESIGNS_DIR.glob("*.svg")))
        raise SystemExit(
            f"{context}: no existe designs/{name}.svg. "
            f"Diseños disponibles: {disponibles or '(ninguno)'}."
        )


def load_config() -> dict:
    if not CONFIG_PATH.is_file():
        raise SystemExit(f"No se encontró {CONFIG_PATH}.")
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"design_schedule.json no es un JSON válido: {exc}") from exc

    validate_design(config.get("default", ""), "default")
    for index, rule in enumerate(config.get("rules", []), start=1):
        if not isinstance(rule, dict) or not any(k in rule for k in ("days", "from", "to")):
            raise SystemExit(
                f"Regla #{index} inválida: debe ser un objeto con 'days' y/o 'from'+'to'."
            )
        if ("from" in rule) != ("to" in rule):
            raise SystemExit(f"Regla #{index} inválida: 'from' y 'to' deben ir juntos.")
        validate_design(rule.get("design", ""), f"Regla #{index}")
        for day in rule.get("days", []):
            if str(day).lower() not in DAY_KEYS:
                raise SystemExit(
                    f"Regla #{index}: día inválido {day!r}. Usa: {', '.join(DAY_KEYS)}."
                )
        if "from" in rule:
            parse_hhmm(rule["from"])
            parse_hhmm(rule["to"])
    return config


def load_timezone(name: str):
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        if name.upper() == "UTC":
            return timezone.utc
        raise SystemExit(
            f"Zona horaria desconocida {name!r}. Usa una IANA válida "
            "(ej. Europe/Madrid, America/Mexico_City, America/Bogota, "
            "America/Argentina/Buenos_Aires, America/Lima, UTC). "
            "Si lo ejecutas en Windows y falla, instala tzdata con: pip install tzdata"
        ) from exc


def rule_matches(rule: dict, now: datetime) -> bool:
    days = rule.get("days")
    if days is not None:
        current_day = DAY_KEYS[now.weekday()]
        if current_day not in {str(d).lower() for d in days}:
            return False
    if "from" in rule:
        if not in_time_range(now.time(), parse_hhmm(rule["from"]), parse_hhmm(rule["to"])):
            return False
    return True


def choose_design(config: dict, now: datetime) -> str:
    for rule in config.get("rules", []):
        if rule_matches(rule, now):
            return rule["design"]
    return config["default"]


def greeting_for(hour: int) -> str:
    if 6 <= hour < 12:
        return "☀️ Buenos días"
    if 12 <= hour < 20:
        return "🌤️ Buenas tardes"
    return "🌙 Buenas noches"


def render_block(design: str, greeting: str) -> str:
    return "\n".join(
        [
            START,
            f'<img src="designs/{design}.svg" alt="Banner de perfil — diseño {design}" width="100%" />',
            "",
            f"{greeting} · Diseño activo: **{design}**",
            END,
        ]
    )


def main() -> None:
    # Evita errores de codificación al imprimir emojis en consolas de Windows.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    config = load_config()
    tz_name = config.get("timezone", "UTC")
    tz = load_timezone(tz_name)

    now_arg = None
    if len(sys.argv) == 3 and sys.argv[1] == "--at":
        now_arg = sys.argv[2]
    elif len(sys.argv) != 1:
        raise SystemExit("Uso: python scripts/update_profile.py [--at YYYY-MM-DDTHH:MM]")

    if now_arg:
        try:
            now = datetime.fromisoformat(now_arg).replace(tzinfo=tz)
        except ValueError as exc:
            raise SystemExit(
                f"Fecha/hora inválida {now_arg!r}. Usa formato ISO: 2026-12-26T22:00"
            ) from exc
    else:
        now = datetime.now(tz)

    design = choose_design(config, now)
    greeting = greeting_for(now.hour)

    if not README_PATH.is_file():
        raise SystemExit(f"No se encontró {README_PATH}.")
    text = README_PATH.read_text(encoding="utf-8")
    if (
        text.count(START) != 1
        or text.count(END) != 1
        or text.index(START) > text.index(END)
    ):
        raise SystemExit(
            f"README.md debe contener los marcadores {START} y {END} "
            "una sola vez y en ese orden."
        )

    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    new_text, count = pattern.subn(lambda _match: render_block(design, greeting), text, count=1)
    if count != 1:
        raise SystemExit("No se pudo reemplazar el bloque de diseño en README.md.")

    if new_text == text:
        print(f"Sin cambios ({now:%Y-%m-%d %H:%M} {tz_name}): diseño={design}")
        return

    README_PATH.write_text(new_text, encoding="utf-8", newline="\n")
    print(
        f"README.md actualizado ({now:%Y-%m-%d %H:%M} {tz_name}): "
        f"diseño={design}, saludo={greeting}"
    )


if __name__ == "__main__":
    main()
