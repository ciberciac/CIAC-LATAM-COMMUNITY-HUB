# Escenario 05 · Fuerza bruta SSH

| | |
|---|---|
| **Nivel** | 🟢 básico |
| **Fuentes** | Linux, firewall |

## Situación
El servidor `lnx-web02` de la DMZ está lento desde el lunes y su uso de CPU está al máximo.

## Preguntas
1. ¿Qué IP atacó el servidor, con qué técnica y cuántos intentos hizo?
2. ¿Qué cuentas intentó y cuál logró comprometer? ¿A qué hora?
3. ¿Por qué el firewall permitió el acceso SSH desde Internet?
4. ¿Qué comandos ejecutó después del acceso?
5. ¿Qué explica el uso de CPU y cómo se confirma en el firewall?
6. ¿Qué medidas recomendarías?

## Entregable sugerido
Una línea de tiempo con los eventos clave (hora UTC, fuente, hallazgo, técnica ATT&CK), las respuestas y al menos una detección que hubiera identificado el ataque.

[Solución](../soluciones/05-fuerza-bruta-ssh.md) · [Línea de tiempo](../soluciones/linea-de-tiempo-05-fuerza-bruta-ssh.md)
