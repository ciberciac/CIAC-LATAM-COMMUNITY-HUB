# Línea de tiempo · 04-compromiso-cuenta-m365

Generada automáticamente a partir de `verdad-terreno.csv`. Horas en UTC (Colombia = UTC−5).

| Inicio (UTC) | Fin (UTC) | Eventos | Fuente | Fase | Técnica | Descripción |
|---|---|---|---|---|---|---|
| 2026-03-06 06:30:00 | 07:10:09 | 220 | azure_entra_signin | Acceso a credenciales | T1110.003 | Rociado de contraseñas contra cuentas de la organización |
| 2026-03-06 07:18:00 | 07:20:40 | 5 | azure_entra_signin | Acceso a credenciales | T1621 | Solicitudes repetidas de MFA rechazadas (fatiga de MFA) |
| 2026-03-06 07:22:00 |  | 1 | azure_entra_signin | Acceso inicial | T1078.004 | Inicio de sesión exitoso tras aceptar la notificación de MFA |
| 2026-03-06 07:25:00 |  | 1 | azure_entra_audit | Persistencia | T1528 | Consentimiento a una aplicación con permisos de correo |
| 2026-03-06 07:28:00 |  | 1 | m365_audit | Evasión de defensas | T1564.008 | Regla que oculta las respuestas del cliente en la carpeta RSS |
| 2026-03-06 07:29:00 |  | 1 | m365_audit | Recolección | T1114.003 | Regla de reenvío externo de correos de pagos |
| 2026-03-06 07:30:00 | 07:34:50 | 30 | m365_audit | Recolección | T1114.002 | Acceso masivo a correos desde la IP del atacante |
| 2026-03-06 08:32:00 |  | 1 | m365_audit | Impacto | T1656 | Correo fraudulento de cambio de cuenta bancaria enviado desde la cuenta comprometida |
