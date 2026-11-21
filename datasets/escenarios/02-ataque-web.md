# Escenario 02 · Ataque a la tienda en línea

| | |
|---|---|
| **Nivel** | 🟡 intermedio |
| **Fuentes** | WAF, servidor web |

## Situación
El equipo de la tienda en línea reporta que el martes por la madrugada la base de datos tuvo picos de carga inusuales. El WAF está activo y "bloqueó todo", según el proveedor.

## Preguntas
1. ¿Qué IP atacó la tienda y qué herramientas usó? (pista: `userAgent`)
2. ¿Qué hizo en la primera fase del ataque?
3. ¿Cuántas solicitudes del atacante bloqueó el WAF y cuántas dejó pasar?
4. ¿Alguna inyección SQL evadió el WAF? ¿Qué técnica de evasión usó?
5. ¿Qué evidencia del servidor web sugiere que hubo extracción de datos?
6. ¿Dejó el atacante algún mecanismo de acceso persistente?
7. ¿Qué recomendaciones harías al equipo de la tienda y al administrador del WAF?

## Entregable sugerido
Una línea de tiempo con los eventos clave (hora UTC, fuente, hallazgo, técnica ATT&CK), las respuestas y al menos una detección que hubiera identificado el ataque.

[Solución](../soluciones/02-ataque-web.md) · [Línea de tiempo](../soluciones/linea-de-tiempo-02-ataque-web.md)
