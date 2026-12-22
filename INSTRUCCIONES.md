# Cómo programar el diseño de tu perfil de GitHub

GitHub **no tiene un botón nativo** para “programar el diseño” del perfil. Lo que se usa en la práctica es:

1. El repositorio especial de perfil (`https://github.com/EulerArturo/EulerArturo`) con un `README.md`.
2. Un **GitHub Action programado** (cron) que, cada cierto tiempo, elige un diseño según el día/hora y actualiza el `README.md` automáticamente.

Esta carpeta ya tiene todo listo para hacerlo.

## Archivos incluidos

```text
README.md                          ← se muestra en tu perfil (personalízalo)
design_schedule.json               ← aquí programas qué diseño se ve y cuándo
designs/aurora.svg                 ← banner 1 (por defecto)
designs/sunset.svg                 ← banner 2 (atardecer)
designs/ocean.svg                  ← banner 3 (océano)
scripts/update_profile.py          ← elige el diseño según día/hora y reescribe el README
.github/workflows/update-profile.yml ← el Action programado (cron)
```

## Paso 1 — Crea el repositorio de tu perfil

1. Entra en <https://github.com/new>.
2. En **Repository name** escribe **exactamente tu nombre de usuario de GitHub** (por ejemplo, si tu usuario es `ana-dev`, el repo debe llamarse `ana-dev`).
3. Marca **Public**.
4. Marca **Add a README file** y pulsa **Create repository**.

> Debe ser público y llamarse igual que tu usuario; si no, GitHub no lo mostrará como perfil.

## Paso 2 — Sube los archivos de esta carpeta

**Opción A (recomendada, con Git):**

```bash
git clone https://github.com/EulerArturo/EulerArturo.git
cd EulerArturo
# Copia aquí todo el contenido de esta carpeta (incluida la carpeta oculta .github)
git add .
git commit -m "Perfil con diseño programado"
git push
```

En PowerShell, desde esta carpeta (`Desktop\linkedin`):

```powershell
git clone https://github.com/EulerArturo/EulerArturo.git repo-perfil
Copy-Item -Recurse -Force README.md, design_schedule.json, designs, scripts, .github, INSTRUCCIONES.md repo-perfil
cd repo-perfil
git add .
git commit -m "Perfil con diseño programado"
git push
```

**Opción B (sin Git):** en la página del repo, **Add file → Upload files**, arrastra los archivos y carpetas (`designs`, `scripts`, `.github`) y haz commit. Asegúrate de que la carpeta `.github/workflows/update-profile.yml` queda en esa ruta exacta.

## Paso 3 — Personaliza los archivos

Busca y reemplaza en `README.md` y en los SVG de `designs/`:

| Marcador | Cámbialo por |
| --- | --- |
| `EulerArturo` | usuario de GitHub configurado (también en las URLs de `github-readme-stats` y el @ de los banners) |
| `Tu Nombre` | tu nombre real o artístico |
| `Desarrollador · Creador · Aprendiz` | tu rol/lema |
| `TU_LINKEDIN`, `tu@email.com` | tus datos de contacto |

## Paso 4 — Da permiso al Action para hacer commits

En tu repo: **Settings → Actions → General → Workflow permissions** → marca **Read and write permissions** → **Save**.

Así el bot puede subir el `README.md` actualizado.

## Paso 5 — Actívalo y pruébalo

1. Ve a tu repo → pestaña **Actions**.
2. Si pide habilitar workflows, acepta (“I understand my workflows, go ahead and enable them”).
3. Entra en **Actualizar diseño del perfil** → **Run workflow** → **Run workflow**.
4. En unos segundos verás un commit `chore: actualizar diseño del perfil` y tu perfil cambiará.

Después funcionará solo según el cron (`17 * * * *` = cada hora en el minuto 17 UTC).

## Cómo programar los diseños (`design_schedule.json`)

```json
{
  "timezone": "Europe/Madrid",
  "default": "aurora",
  "rules": [
    { "design": "sunset", "days": ["sat", "sun"] },
    { "design": "ocean", "from": "20:00", "to": "07:00" },
    { "design": "sunset", "from": "12:00", "to": "20:00" }
  ]
}
```

- `timezone`: tu zona horaria IANA (ej. `America/Mexico_City`, `America/Bogota`, `America/Lima`, `America/Argentina/Buenos_Aires`, `Europe/Madrid`, `UTC`).
- `default`: diseño cuando ninguna regla coincide.
- `rules`: se evalúan **de arriba abajo** y gana la primera que coincida.
  - `days`: días de la semana (`mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun`).
  - `from` / `to`: rango horario `HH:MM` (se puede cruzar la medianoche, ej. `20:00` → `07:00`). Si son iguales, cubre todo el día.
  - Una regla puede tener solo `days`, solo `from`+`to`, o ambos (ambos = deben cumplirse los dos).

Con el ejemplo actual: fines de semana → `sunset`; entre semana de 20:00 a 07:00 → `ocean`; de 12:00 a 20:00 → `sunset`; de 07:00 a 12:00 → `aurora`.

### Ejemplo: rotar por día de la semana

```json
{
  "timezone": "America/Mexico_City",
  "default": "aurora",
  "rules": [
    { "design": "sunset", "days": ["mon", "tue", "wed"] },
    { "design": "ocean", "days": ["thu", "fri"] },
    { "design": "aurora", "days": ["sat", "sun"] }
  ]
}
```

### Añadir un diseño nuevo

1. Crea `designs/mi-diseno.svg` (copia uno existente y cambia colores/textos).
2. Úsalo en `design_schedule.json` como `"mi-diseno"`.

No hace falta tocar el script ni el workflow.

## Cambiar cada cuánto se ejecuta

En `.github/workflows/update-profile.yml`, edita la línea `cron`. GitHub usa **UTC**:

| Cron | Significado |
| --- | --- |
| `17 * * * *` | cada hora (actual) |
| `0 8 * * *` | todos los días a las 08:00 UTC |
| `0 8 * * 1` | todos los lunes a las 08:00 UTC |
| `*/30 * * * *` | cada 30 minutos |

El script solo hace commit si el diseño o el saludo cambian, así que ejecutarlo cada hora no llena el historial de commits.

## Probar el script en tu PC (opcional)

```powershell
python scripts/update_profile.py
python scripts/update_profile.py --at 2026-12-26T22:00
```

`--at` simula una fecha/hora (en la zona horaria del JSON) para comprobar qué diseño tocaría. En Windows puede que necesites `pip install tzdata` para que funcionen las zonas horarias.

## Solución de problemas

- **No sale el README en mi perfil** → el repo debe ser público, llamarse igual que tu usuario y tener `README.md` en la raíz.
- **El workflow falla al hacer push (403 / permission denied)** → revisa el Paso 4 (Workflow permissions: Read and write).
- **No cambia exactamente a la hora prevista** → los cron de GitHub pueden retrasarse unos minutos en horas pico. Para forzarlo: Actions → Run workflow.
- **Los cambios del bot no lanzan otros workflows** → es normal: los commits hechos con `GITHUB_TOKEN` no disparan nuevos workflows.
- **El workflow se desactiva solo** → GitHub desactiva los workflows programados tras 60 días sin actividad en el repo; como el bot hace commits, se mantiene activo. Si lo reactivas, entra en Actions y pulsa “Enable workflow”.
