# Perfil de GitHub de Arturo Chapid (`EulerArturo`)

Guía del repositorio de perfil **`github.com/EulerArturo/EulerArturo`**, que se muestra en tu página de GitHub.

## Cómo funciona

- Todo lo que hay en `README.md` se muestra en tu perfil.
- Arriba del todo hay un bloque delimitado por `<!-- DESIGN:START -->` y `<!-- DESIGN:END -->` que el GitHub Action regenera automáticamente:
  - **Banner fijo**: `designs/banner.jpeg`
  - **Saludo dinámico** según la hora en Bogotá: `☀️ Buenos días` (06:00–12:00), `🌤️ Buenas tardes` (12:00–20:00), `🌙 Buenas noches` (20:00–06:00).
- El Action (`.github/workflows/update-profile.yml`) se ejecuta cada hora (minuto 17 UTC), cuando haces push y manualmente desde la pestaña **Actions** (*Run workflow*).
- La zona horaria se configura en `design_schedule.json` (`America/Bogota`).

## Estructura

```text
README.md                              ← perfil (secciones inspiradas en readme.so)
design_schedule.json                   ← zona horaria y reglas de diseño
designs/banner.jpeg                    ← banner principal (1920×480, ~110 KB)
scripts/update_profile.py              ← actualiza banner + saludo en el README
.github/workflows/update-profile.yml   ← Action programado (cron)
INSTRUCCIONES.md                       ← esta guía
```

## Editar el perfil

### Cambiar el banner

Reemplaza `designs/banner.jpeg` por otro archivo con el mismo nombre (el script también acepta `.svg`, `.png`, `.jpg`, `.jpeg` y `.webp`; si cambias el nombre, actualiza `"default"` en `design_schedule.json`). Proporción recomendada: **4:1** (por ejemplo 1920×480 o 2560×640).

### Cambiar textos o secciones con readme.so

Las secciones actuales siguen el esquema de las plantillas de perfil de readme.so (*Introduction*, *About Me*, *Skills*, *Links*, *Other* + secciones personalizadas).

1. Abre el editor: <https://readme.so/editor>.
2. Añade o edita secciones (plantillas de perfil, *Badges* de shields.io, *Custom Section*, etc.) y usa la vista previa.
3. Copia el Markdown resultante (botón de descarga/copiar).
4. Pégalo en `README.md` **siempre debajo de la línea `<!-- DESIGN:END -->`**.
5. Haz commit/push: el Action se ejecutará y mantendrá el banner y el saludo.

> ⚠️ **Importante:** no borres ni muevas los marcadores `<!-- DESIGN:START -->` y `<!-- DESIGN:END -->` ni el bloque que hay entre ellos. Si pegas un README exportado completo de readme.so, perderás esos marcadores y el Action fallará; si ocurre, vuelve a colocar el bloque `DESIGN` arriba del todo.

### Programar otros diseños (opcional)

El diseño se elige en `design_schedule.json` (las reglas se evalúan de arriba abajo y gana la primera que coincide):

```json
{
  "timezone": "America/Bogota",
  "default": "banner",
  "rules": [
    { "design": "noche", "from": "20:00", "to": "07:00" },
    { "design": "finde", "days": ["sat", "sun"] }
  ]
}
```

- `days`: `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun`.
- `from` / `to`: rango `HH:MM` (puede cruzar medianoche).
- Añade los archivos correspondientes en `designs/` (`noche.svg`, `finde.png`, etc.).

### Cambiar cada cuánto se ejecuta

Edita la línea `cron` en `.github/workflows/update-profile.yml` (GitHub usa **UTC**):

| Cron | Significado |
| --- | --- |
| `17 * * * *` | cada hora (actual) |
| `0 11 * * *` | todos los días a las 11:00 UTC (06:00 en Bogotá) |
| `0 11 * * 1` | todos los lunes a las 11:00 UTC |
| `*/30 * * * *` | cada 30 minutos |

El script solo hace commit si el saludo cambia, así que ejecutarlo cada hora no llena el historial.

## Publicar cambios

```powershell
cd C:\Users\juancarlos\Desktop\linkedin\EulerArturo
git pull --rebase
git add .
git commit -m "docs: actualizar perfil"
git push
```

También puedes editar directamente desde GitHub (botón del lápiz en `README.md`).

Requisito (ya configurado): repo → **Settings → Actions → General → Workflow permissions → Read and write permissions**.

## Probar el script en tu PC (opcional)

```powershell
python scripts/update_profile.py
python scripts/update_profile.py --at 2026-12-22T22:00
```

`--at` simula una fecha/hora en la zona horaria del JSON. En Windows puede que necesites `pip install tzdata` para que funcionen las zonas horarias.

## Solución de problemas

- **El Action falla con “README.md debe contener los marcadores…”** → restaura `<!-- DESIGN:START -->` / `<!-- DESIGN:END -->` arriba del README, en ese orden y una sola vez.
- **El Action falla al hacer push (403 / permission denied)** → revisa *Settings → Actions → General → Workflow permissions → Read and write permissions*.
- **El saludo cambia unos minutos tarde** → los cron de GitHub pueden retrasarse en horas pico; para forzarlo: **Actions → Actualizar diseño del perfil → Run workflow**.
- **No sale el README en mi perfil** → el repo debe ser público, llamarse igual que tu usuario (`EulerArturo`) y tener `README.md` en la raíz.
- **Los cambios del bot no lanzan otros workflows** → es normal: los commits hechos con `GITHUB_TOKEN` no disparan nuevos workflows.
- **El workflow se desactiva solo** → GitHub desactiva los workflows programados tras 60 días sin actividad; como el bot hace commits, se mantiene activo. Si se desactiva: pestaña **Actions** → **Enable workflow**.
