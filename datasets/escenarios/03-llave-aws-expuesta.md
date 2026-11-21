# Escenario 03 · Llave de AWS expuesta

| | |
|---|---|
| **Nivel** | 🟡 intermedio |
| **Fuentes** | AWS CloudTrail |

## Situación
El equipo de finanzas recibe una alerta de presupuesto de AWS: el gasto proyectado del mes se multiplicó. Nadie del equipo reconoce los recursos nuevos.

## Preguntas
1. ¿Qué identidad y qué llave de acceso usó el atacante? ¿Desde qué IP y con qué herramienta?
2. ¿En qué se diferencia ese uso del comportamiento normal de esa identidad?
3. ¿Qué reconocimiento hizo dentro de la cuenta?
4. ¿Accedió a datos? ¿A cuáles?
5. ¿Cómo aseguró su persistencia y cómo escaló privilegios?
6. ¿Intentó ocultar su actividad? ¿Lo logró?
7. ¿Qué explica el aumento del gasto?
8. ¿Qué acciones de contención y mejoras recomendarías?

## Entregable sugerido
Una línea de tiempo con los eventos clave (hora UTC, fuente, hallazgo, técnica ATT&CK), las respuestas y al menos una detección que hubiera identificado el ataque.

[Solución](../soluciones/03-llave-aws-expuesta.md) · [Línea de tiempo](../soluciones/linea-de-tiempo-03-llave-aws-expuesta.md)
