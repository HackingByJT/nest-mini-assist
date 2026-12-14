# Viabilidad: ¿se puede adaptar echo-dot-assist al Nest Mini H2C?

Fecha de la revisión: 14 de diciembre de 2026.

## Qué hace echo-dot-assist en un Echo

1. Entra al Echo con exploits públicos para chips MediaTek
   (amonet/kamakiri/saiyaku, trabajo de R0rt1z2), desbloquea el bootloader,
   instala TWRP y obtiene root sobre Fire OS (Android).
2. Conserva el procesamiento de micrófonos y el motor de palabra de
   activación de Amazon.
3. Reemplaza Alexa por `hassmic`, un daemon en C que habla ESPHome o Wyoming
   con Home Assistant, y corta la salida a Amazon con firewall.

Sin el paso 1 no hay paso 2 ni 3: todo el proyecto cuelga de poder ejecutar
código propio dentro del altavoz.

## Por qué ese paso 1 no existe (hoy) en el Nest Mini H2C

- **Otro chip, sin exploit público.** El H2C lleva un Synaptics AS370
  (CPU ARM de cuatro núcleos a 1,4 GHz), no un MediaTek. No se encontró
  ningún desbloqueo de bootloader, root ni recovery publicado para este
  modelo.
- **Arranque y actualizaciones firmados.** La evaluación de seguridad del
  H2C (NCC Group para Google, ioXt, 2021) describe actualizaciones de
  software firmadas, claves privadas del dispositivo protegidas por un
  entorno de ejecución confiable (TEE) e interfaces físicas deshabilitadas.
- **Sin puerta USB.** El H2C se alimenta por conector de barril; no expone
  USB de datos como los Echo compatibles. No hay ADB ni fastboot accesibles.
- **Actualizaciones automáticas sin opt-out.** El firmware se actualiza solo;
  no se puede fijar una versión. Cualquier agujero futuro puede cerrarse
  antes de poder usarlo, y cualquier ruta que dependa de una versión
  concreta (ver abajo) puede romperse de un día para otro.

Conclusión: **no es un port**. Del proyecto de Echo se reutilizan la idea, el
objetivo (satélite local de Home Assistant) y los protocolos (ESPHome /
Wyoming); el código que corre dentro del altavoz no tiene dónde correr en el
Nest Mini.

## Ruta A — Puente con firmware original (sin abrir)

[Spoofoogle](https://github.com/bskrobek/spoofoogle) (MIT, alfa experimental,
publicado el 7 de diciembre de 2026) demuestra que se puede interceptar la
conexión de voz nativa del altavoz en la red local: el Nest Mini sigue
detectando «Hey Google» con su hardware, pero la conversación la procesa un
servidor Linux local con Whisper (reconocimiento) y Piper (voz), con control
opcional de Home Assistant. No instala firmware nuevo.

Límites que hay que asumir antes de construir sobre esto:

- **Depende del firmware.** El propio proyecto declara compatibilidad solo
  con **3.78.540761** y no con **3.79.564706**; Google ya publica la rama
  3.79.x en su programa de vista previa. Un altavoz actualizado puede quedar
  fuera hasta que aparezca una corrección, si aparece.
- **Mecanismo TLS frágil.** Usa un mecanismo de compatibilidad TLS que
  incluye un certificado intermedio revocado conocido. Es ingeniería inversa
  de interoperabilidad sobre tu propio equipo, pero es frágil por diseño y
  Google puede cerrarlo.
- **Necesita un servidor siempre encendido** (Linux, misma red local) y la
  configuración inicial sigue haciéndose en la app Google Home.
- **No es 100 % offline por defecto**: reconocimiento y voz son locales, pero
  el «cerebro» conversacional puede ser un servicio en la nube si se elige.

Ventajas: coste cero en hardware, reversible, conserva Cast y el altavoz
intacto.

## Ruta B — Reemplazo de placa ESP32-S3 (abriendo el altavoz)

[Onju Voice / Onju v2](https://github.com/justLV/onju-v2) (MIT) reemplaza la
placa original del Nest Mini de 2.ª generación por una placa con ESP32-S3
que reutiliza carcasa, altavoz, micrófonos, LEDs, controles táctiles y botón
de silencio. Con ESPHome se convierte en satélite de voz local de Home
Assistant, con palabra de activación en el dispositivo.

Límites:

- **Cuesta dinero**: placa fabricada o componentes, más envío. No es la ruta
  de coste cero.
- **Se pierde Google Cast**, el emparejamiento Bluetooth como altavoz y la
  app Google Home. La vuelta atrás práctica es guardar la placa original y
  reinstalarla.
- **Exige abrir el equipo** y trabajo de electrónica fina; el resultado es un
  proyecto maker, no un producto terminado.

Ventajas: local de verdad, sin cuenta de Google, sin depender de que Google
mantenga o rompa nada, y con el mismo aspecto de siempre.

## Ruta C — No tocar el Nest Mini

Usarlo tal cual como altavoz Cast (música y anuncios TTS desde Home
Assistant) y poner el satélite de voz en otro hardware abierto (ESP32-S3
tipo Home Assistant Voice PE, un teléfono viejo, etc.). Es la opción
sensata si el Nest Mini se usa a diario para Cast.

## Decisión pendiente

La ruta se elige con tres datos, en este orden:

1. **Firmware exacto del H2C** (ver `tools/check_device.py`). Si es
   3.78.540761, la ruta A es viable hoy; si ya es 3.79.x, hoy no.
2. **¿Hay un equipo Linux siempre encendido** en la red local (o se puede
   dejar uno)? Sin eso, la ruta A no tiene dónde correr.
3. **¿Se acepta abrir el altavoz y gastar en una placa?** Solo entonces la
   ruta B entra en juego.

## Fuentes

- echo-dot-assist: https://github.com/Gamer92000/echo-dot-assist
- Spoofoogle: https://github.com/bskrobek/spoofoogle
- Onju v2: https://github.com/justLV/onju-v2
- Evaluación ioXt del Nest Mini H2C (NCC Group, 2021):
  https://storage.googleapis.com/support-kms-prod/aUdYcY7JigJgD1vsMuMZujo4QqahlGthh6xi
- Versiones de firmware oficiales de Google Nest:
  https://support.google.com/googlehome/answer/7365257
