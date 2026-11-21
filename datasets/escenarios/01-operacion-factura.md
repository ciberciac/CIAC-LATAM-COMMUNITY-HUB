# Escenario 01 · Operación Factura

| | |
|---|---|
| **Nivel** | 🔴 avanzado |
| **Fuentes** | Correo, Sysmon, Seguridad de Windows, DNS, proxy, firewall, EDR |

## Situación
El jueves 5 de marzo a las 02:10 (hora de Colombia), el EDR generó una alerta **crítica** en el servidor de archivos `SRV-FS01`: intento de borrado de instantáneas de volumen. El equipo de guardia necesita saber cómo llegó el atacante hasta ahí, qué hizo y qué se perdió.

## Preguntas
1. ¿Por qué vía entró el atacante? ¿Quién recibió el mensaje inicial, quién lo abrió y qué pasó con los demás destinatarios?
2. ¿Qué proceso ejecutó la primera etapa y qué proceso sospechoso generó? Decodifica su línea de comandos: ¿qué hace?
3. ¿Qué archivo malicioso quedó en el equipo y qué dos mecanismos de persistencia creó?
4. ¿Cuál es el servidor de comando y control? Describe el patrón de comunicación que lo delata en el firewall.
5. ¿Cómo obtuvo el atacante credenciales administrativas? ¿Hubo alguna alerta en ese momento y qué pasó con ella?
6. ¿A qué servidor se movió, con qué cuenta y con qué técnica?
7. ¿Qué datos se robaron, cómo se prepararon y por qué medio salieron? Estima el volumen.
8. ¿Qué acciones de impacto intentó el atacante y cuál fue bloqueada?
9. ¿Cuánto tiempo pasó entre la apertura del correo y la alerta crítica? ¿Qué detecciones habrían cortado el ataque antes?

## Entregable sugerido
Una línea de tiempo con los eventos clave (hora UTC, fuente, hallazgo, técnica ATT&CK), las respuestas y al menos una detección que hubiera identificado el ataque.

[Solución](../soluciones/01-operacion-factura.md) · [Línea de tiempo](../soluciones/linea-de-tiempo-01-operacion-factura.md)
