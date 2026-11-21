# Línea de tiempo · 02-ataque-web

Generada automáticamente a partir de `verdad-terreno.csv`. Horas en UTC (Colombia = UTC−5).

| Inicio (UTC) | Fin (UTC) | Eventos | Fuente | Fase | Técnica | Descripción |
|---|---|---|---|---|---|---|
| 2026-03-03 03:12:00 | 03:13:52 | 8 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /backup.zip |
| 2026-03-03 03:12:02 | 03:13:58 | 7 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /.git/config |
| 2026-03-03 03:12:04 | 03:13:54 | 12 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /admin/ |
| 2026-03-03 03:12:06 | 03:13:56 | 9 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /config.php.bak |
| 2026-03-03 03:12:10 | 03:13:26 | 6 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /api/v1/usuarios |
| 2026-03-03 03:12:12 | 03:13:50 | 6 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /.env |
| 2026-03-03 03:12:20 | 03:13:46 | 8 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /server-status |
| 2026-03-03 03:12:44 | 03:13:14 | 4 | waf | Reconocimiento | T1595.003 | Escaneo de rutas: /robots.txt |
| 2026-03-03 03:20:00 | 03:26:57 | 140 | waf | Acceso inicial | T1190 | Intento de inyección SQL bloqueado por el WAF |
| 2026-03-03 03:29:00 | 03:29:40 | 2 | waf | Acceso inicial | T1190 | Inyección SQL con ofuscación que evade el WAF |
| 2026-03-03 03:29:00 | 03:29:40 | 2 | servidor_web | Recolección | T1213 | Respuesta de gran tamaño: probable extracción de datos de clientes |
| 2026-03-03 03:35:00 |  | 1 | waf | Persistencia | T1505.003 | Solicitud a un archivo PHP en la carpeta de cargas (web shell) |
| 2026-03-03 03:35:00 |  | 1 | servidor_web | Persistencia | T1505.003 | La web shell responde |
