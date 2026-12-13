# Wayra V3 — aurora build

Cliente de escritorio para Windows x64 con interfaz propia Wayra. La release incluye el ejecutable, el runtime que carga al arrancar, el bundle web interno, las fuentes de la skin y las herramientas de verificación.

![Wayra V3 — IDE](<img width="1152" height="864" alt="Gemini_Generated_Image_2zn7dy2zn7dy2zn7" src="https://github.com/user-attachments/assets/caabe22b-dda9-4d58-8e6c-57d509fd0336" />
)

## Contenido

| Ruta | Qué es |
|---|---|
| `wayra.exe` | Ejecutable Windows x64, 20.613.632 B |
| `bin/dll/SolaraV3.dll` | Runtime nativo que `wayra.exe` carga al arrancar. Sin este archivo la app abre igual, pero attach/execute no funcionan |
| `bin/slaunch/SLaunch.exe` | Launcher sidecar que usa el botón de arranque |
| `bin/solara-mcp/solara-mcp.exe` | Puente MCP local |
| `wayra_assets/` | Bundle web interno que sirve el WebView: HTML, CSS, JS, logo y splash GIF |
| `build/` | Fuente de la skin (`_wayra_skin.css`), scripts de rediseño, repack y verificación, e iconos de la app |
| `preview/` | Vista previa de la skin en un navegador, sin el runtime |
| `screenshots/` | Capturas de la build final |
| `docs/ASSET_MAP.md` | Mapa del bundle embebido y del layout del ejecutable |
| `SHA256SUMS.txt` | Integridad de cada archivo publicado |

## Ejecutar

1. Descarga la release y descomprime (o clona el repositorio).
2. Mantén la estructura de carpetas: `wayra.exe` busca el runtime en `bin\dll\`.
3. Ejecuta `wayra.exe`.

Si mueves solo el ejecutable, la interfaz abre pero la carga del runtime falla con `SolaraV3.dll not found`.

Requisitos: Windows 10/11 x64 con WebView2 Runtime. Windows 11 lo trae de fábrica; en Windows 10 instala el Evergreen Runtime de Microsoft si falta.

La configuración de usuario se guarda en `%APPDATA%\com.solara.v3\`. Ese identificador interno del runtime se conserva por compatibilidad con los datos existentes; la marca visible en la interfaz es Wayra.

## Verificar integridad

```powershell
Get-FileHash .\wayra.exe -Algorithm SHA256
```

Debe devolver:

```
E1827B53A61B29F7EF9B32F70ACB1B3B0FA69CC3BF7CAA25E8031B5C939A3B8C
```

`SHA256SUMS.txt` cubre además cada asset, runtime, script y captura.

## Diseño

Tres capas sobre el bundle original:

- **v2 — paleta y tipografía.** Canvas `#00070d`–`#00090d`, acento `#a0aec8` (azul viento), función `#94dbd4` (menta), superficies `#0f181c` / `#1a2528`, bordes hairline `#212d31`, Bahnschrift para UI y Cascadia Mono para código.
- **v3 — geometría.** Esquinas achaflanadas, ribs hairline, micro-labels mono en mayúsculas, tab activo con regla superior, radios reducidos.
- **v4.1 — control del tema.** Fuerza `accent-color:#8be9d9` en checkbox, radio, range y progress, y anula con `!important` el repintado inline del theme engine.

El splash es un GIF de 640×400, 120 frames a 100 ms, 360.875 B, sin créditos. Permanece visible un mínimo de 3,2 s (`Bt=3200`), con abort a 8 s (`Vt=8e3`).

## Reconstruir

```powershell
python -m pip install brotli pefile pillow
python build/_css_redesign.py     # skin -> wayra_assets/assets_index-BNyxkkL2.css
python build/_repack_final.py     # assets -> wayra_build.exe (SHIFT=0x2000)
python build/_verify_final.py     # extrae el bundle y compara cada asset
```

Los scripts parten de dos insumos que no se distribuyen aquí: `assets_all/` (bundle pristine de la build upstream) y `wayra_build.exe.bak_brand` (ejecutable upstream sin parchear). El repositorio publica el resultado final y el método; los insumos de origen pertenecen a la build anterior.

Offsets, capacidades y tabla de assets en [`docs/ASSET_MAP.md`](docs/ASSET_MAP.md).

## Preview

```powershell
cd preview
python -m http.server 8777
```

Abre `http://127.0.0.1:8777/`.

## Notas

- El splash permanece en pantalla un mínimo de 3,2 s (`Bt=3200` en `wayra_assets/assets_index-gjpJwbhc.js`) y usa el GIF brillante de 360.875 B. El shim de `_web/` no se empaqueta: el binario es la fuente de verdad.
- Barrido de marca: 0 apariciones de `zax`, `ZAX`, `anasa`, `MADE BY` y `made by` en `wayra_assets/` y en `wayra.exe`. Los créditos de Ajustes dicen `Wayra V3 · aurora build`.
- `wayra.exe` no está firmado. SmartScreen puede pedir confirmación la primera vez.

## Capturas

| | |
|---|---|
| ![Splash](screenshots/01_splash.png) | ![Clientes](screenshots/03_clients.png) |
| ![Ajustes](screenshots/04_settings.png) | ![Búsqueda](screenshots/05_search.png) |
