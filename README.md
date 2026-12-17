# nest-mini-assist

Proyecto en español para convertir un **Google Nest Mini (2.ª generación, modelo H2C)**
en un asistente de voz local, inspirado en la idea de
[echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist): que el altavoz
deje de depender de la nube del fabricante y hable con tu propia casa
(Home Assistant / Assist, Whisper y Piper locales).

> **Estado: Fase 0 — viabilidad y comprobación.** Todavía no hay firmware ni
> instalador. Este repositorio empieza diciendo la verdad: el código de
> echo-dot-assist **no se puede portar** tal cual al Nest Mini, y aquí se
> documenta por qué y qué rutas sí existen.

## La conclusión corta

| | Echo Dot (echo-dot-assist) | Nest Mini H2C (este proyecto) |
| --- | --- | --- |
| Chip | MediaTek, con exploits públicos (amonet/kamakiri) | Synaptics AS370, sin exploit público conocido |
| Sistema | Fire OS (Android), root y TWRP posibles | Cast OS firmado, actualizaciones firmadas, TEE |
| Entrada física | USB / test pads documentados | Sin USB de datos; interfaces físicas deshabilitadas |
| Resultado | Se reemplaza Alexa por un daemon local | No hay root ni bootloader desbloqueado conocidos |

Por eso este proyecto sigue **dos rutas reales**, no un port imaginario:

1. **Ruta puente (sin abrir el altavoz).** Usar el firmware original y su
   palabra de activación «Hey Google», redirigiendo la conversación a un
   servidor local (Whisper + Piper + Home Assistant). Es la ruta que ya
   demuestra [Spoofoogle](https://github.com/bskrobek/spoofoogle) (MIT, alfa
   experimental). Depende de la versión de firmware: hoy consta compatible
   con **3.78.540761** y no con la rama **3.79.x**. Si Google actualiza el
   altavoz, la ruta puede romperse.
2. **Ruta hardware (abriendo el altavoz).** Reemplazar la placa original por
   una placa ESP32-S3 tipo [Onju Voice](https://github.com/justLV/onju-v2),
   reutilizando carcasa, altavoz, micrófonos, LEDs y botón de silencio, con
   ESPHome/Wyoming hacia Home Assistant. Es 100 % local y no depende de
   Google, pero cuesta dinero (placa), exige abrir el equipo y se pierde
   Google Cast.

Detalle y fuentes: [docs/viabilidad.md](docs/viabilidad.md).
Plan por fases y criterios de decisión: [docs/roadmap.md](docs/roadmap.md).

## Primer paso: comprobar tu altavoz

Antes de elegir ruta hay que saber el firmware exacto de tu H2C. En la app
Google Home: mantén pulsado el altavoz → Ajustes → Información del
dispositivo → **Versión de firmware de Cast**. O, desde un PC en la misma
red local:

```bash
python3 tools/check_device.py 192.168.1.50
```

(sustituye la IP por la de tu Nest Mini; la herramienta solo lee el endpoint
local de información del propio altavoz, no envía nada a internet). Añade
`--json` para una salida legible por scripts, también en caso de error.

La lista de firmwares compatibles e incompatibles vive en
[data/firmware.json](data/firmware.json): si pruebas una versión nueva,
abre un PR añadiéndola con su fuente.

## Desarrollo

```bash
pip install "pytest>=7" && pytest -q
```

Los tests se ejecutan también en GitHub Actions en cada push y PR.

## Objetivo del proyecto

- Asistente en **español** (con voz y reconocimiento pensados para
  Latinoamérica), no una traducción tardía.
- Reconocimiento (Whisper) y voz (Piper) **locales**; la nube, si se usa,
  será opcional y elegida por el usuario.
- Integración con **Home Assistant** para controlar la casa.
- Documentación honesta: qué funciona, qué se rompe con cada firmware y
  cuánto cuesta cada ruta, sin prometer un «jailbreak» que no existe.

## Créditos e inspiración

- [Gamer92000/echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist)
  (MIT): la idea y el listón de calidad.
- [bskrobek/spoofoogle](https://github.com/bskrobek/spoofoogle) (MIT): prueba
  de que la ruta puente existe en el firmware original.
- [justLV/onju-v2](https://github.com/justLV/onju-v2) (MIT): la ruta hardware
  con placa ESP32-S3 de reemplazo.

Este proyecto no copia código de ninguno por ahora; si en el futuro se
reutiliza algo, se hará respetando su licencia y con atribución.

## Licencia

MIT. Ver [LICENSE](LICENSE).

Proyecto independiente, sin afiliación con Google. Google, Nest y Google
Home son marcas de Google LLC.
