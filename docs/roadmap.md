# Roadmap

## Fase 0 — Viabilidad (actual)

- [x] Revisar echo-dot-assist y documentar por qué no es portable al H2C.
- [x] Identificar las rutas reales (puente / placa ESP32-S3 / no tocar).
- [x] Herramienta local para leer modelo y firmware del altavoz
      (`tools/check_device.py`).
- [ ] Confirmar el firmware exacto del H2C de referencia.
- [ ] Decidir ruta (A, B o C) con los tres datos de `docs/viabilidad.md`.

**Criterio de salida:** ruta elegida por escrito, con sus límites aceptados.

## Fase 1 — Prueba de concepto (según ruta)

Ruta A (puente):

- [ ] Servidor local mínimo: Whisper en español + Piper en español.
- [ ] Primera conversación completa sin que la voz salga a Google
      (verificado bloqueando la salida a internet del altavoz en el router).
- [ ] Medir latencia real y documentarla, sin maquillar.

Ruta B (placa):

- [ ] Conseguir placa ESP32-S3 compatible y documentar coste total real.
- [ ] Instalación, ESPHome/Wyoming y primera orden a Home Assistant.
- [ ] Documentar qué se pierde (Cast) y cómo volver atrás.

**Criterio de salida:** una orden de voz funciona de principio a fin en
español, grabada y medida.

## Fase 2 — Producto usable

- [ ] Instalador guiado en español (ruta A) o guía de montaje paso a paso
      con fotos (ruta B).
- [ ] Integración con Home Assistant: habitaciones, temporizadores,
      anuncios.
- [ ] Voz en español latinoamericano afinada; reconocimiento probado con
      acento dominicano.
- [ ] Diagnóstico claro cuando el firmware deja de ser compatible
      (ruta A): avisar, no fallar en silencio.

## Fase 3 — Comunidad

- [ ] Tabla pública de compatibilidad por firmware, actualizada con
      reportes reales.
- [ ] Guía de seguridad y privacidad: qué sale de la casa y qué no, por ruta.
- [ ] Release con notas honestas de qué funciona y qué no.

## Lo que este proyecto no promete

- No promete root, bootloader desbloqueado ni firmware propio corriendo en
  el Synaptics AS370 del H2C: hoy no existe una vía pública.
- No promete que la ruta A sobreviva a la próxima actualización de Google.
- No promete «privacidad total» si el usuario elige un cerebro en la nube.
