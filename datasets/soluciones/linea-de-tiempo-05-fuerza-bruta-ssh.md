# Línea de tiempo · 05-fuerza-bruta-ssh

Generada automáticamente a partir de `verdad-terreno.csv`. Horas en UTC (Colombia = UTC−5).

| Inicio (UTC) | Fin (UTC) | Eventos | Fuente | Fase | Técnica | Descripción |
|---|---|---|---|---|---|---|
| 2026-03-02 08:40:00 | 08:52:38 | 380 | linux_auth | Acceso a credenciales | T1110.001 | Intento de fuerza bruta por SSH |
| 2026-03-02 08:40:00 | 08:52:32 | 95 | firewall | Acceso a credenciales | T1110.001 | Conexiones SSH entrantes permitidas por una regla temporal |
| 2026-03-02 08:52:45 |  | 1 | linux_auth | Acceso inicial | T1078.003 | Acceso exitoso con contraseña de la cuenta deploy |
| 2026-03-02 08:54:45 |  | 1 | linux_auth | Ejecución | T1105 | Descarga de un minero de criptomonedas |
| 2026-03-02 08:55:15 |  | 1 | linux_auth | Ejecución | T1222.002 | Permisos de ejecución al binario |
| 2026-03-02 08:55:45 |  | 1 | linux_auth | Ejecución | T1053.003 | Persistencia con cron |
| 2026-03-02 08:57:45 | 14:47:45 | 359 | firewall | Impacto | T1496 | Conexión persistente al pool de minería |
