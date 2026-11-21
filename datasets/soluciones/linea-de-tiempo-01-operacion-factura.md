# Línea de tiempo · 01-operacion-factura

Generada automáticamente a partir de `verdad-terreno.csv`. Horas en UTC (Colombia = UTC−5).

| Inicio (UTC) | Fin (UTC) | Eventos | Fuente | Fase | Técnica | Descripción |
|---|---|---|---|---|---|---|
| 2026-03-04 18:05:00 |  | 1 | correo | Acceso inicial | T1566.001 | Correo de phishing con adjunto comprimido entregado a laura.gomez |
| 2026-03-04 18:05:10 |  | 1 | correo | Acceso inicial | T1566.001 | Mismo correo enviado a marta.rios, retenido en cuarentena |
| 2026-03-04 18:05:26 |  | 1 | correo | Acceso inicial | T1566.001 | Mismo correo enviado a paula.suarez, retenido en cuarentena |
| 2026-03-04 18:12:00 |  | 1 | sysmon | Ejecución | T1204.002 | Extracción del script desde el ZIP |
| 2026-03-04 18:12:20 |  | 1 | sysmon | Ejecución | T1059.007 | La víctima ejecuta el JavaScript con wscript.exe |
| 2026-03-04 18:12:24 |  | 1 | sysmon | Ejecución | T1059.001 | PowerShell oculto y codificado lanzado por wscript.exe (descarga de la segunda etapa) |
| 2026-03-04 18:12:25 |  | 1 | sysmon | Comando y control | T1071.004 | Resolución DNS del dominio del atacante |
| 2026-03-04 18:12:25 |  | 1 | dns | Comando y control | T1071.004 | Consulta DNS al dominio del atacante |
| 2026-03-04 18:12:26 |  | 1 | proxy | Ejecución | T1105 | Descarga de la segunda etapa por PowerShell |
| 2026-03-04 18:12:33 |  | 1 | sysmon | Ejecución | T1105 | Escritura del troyano de acceso remoto en AppData |
| 2026-03-04 18:12:36 |  | 1 | sysmon | Ejecución | T1036.005 | Ejecución del troyano con nombre que imita un binario del sistema |
| 2026-03-04 18:12:39 |  | 1 | sysmon | Persistencia | T1547.001 | Persistencia en la clave Run del usuario |
| 2026-03-04 18:12:42 |  | 1 | sysmon | Persistencia | T1053.005 | Tarea programada para persistencia |
| 2026-03-04 18:12:43 |  | 1 | windows_security | Persistencia | T1053.005 | Evento 4698 de la tarea programada maliciosa |
| 2026-03-04 18:12:54 | 08:54:41 | 148 | firewall | Comando y control | T1071.001 | Baliza periódica al servidor de comando y control |
| 2026-03-04 18:12:54 | 08:42:38 | 30 | sysmon | Comando y control | T1071.001 | Conexión del troyano al servidor de comando y control |
| 2026-03-04 19:00:00 |  | 1 | sysmon | Descubrimiento | T1033 | Comando de reconocimiento: whoami /all |
| 2026-03-04 19:00:40 |  | 1 | sysmon | Descubrimiento | T1087.002 | Comando de reconocimiento: net group "Domain Admins" /domain |
| 2026-03-04 19:01:20 |  | 1 | sysmon | Descubrimiento | T1018 | Comando de reconocimiento: nltest /dclist:andina |
| 2026-03-04 19:02:00 |  | 1 | sysmon | Descubrimiento | T1018 | Comando de reconocimiento: net view \\SRV-FS01 |
| 2026-03-04 19:17:00 |  | 1 | sysmon | Acceso a credenciales | T1003.001 | Volcado de memoria de LSASS con comsvcs.dll |
| 2026-03-04 19:17:01 |  | 1 | sysmon | Acceso a credenciales | T1003.001 | Acceso total al proceso lsass.exe |
| 2026-03-04 19:17:03 |  | 1 | edr_alertas | Acceso a credenciales | T1003.001 | Alerta del EDR por volcado de LSASS (no bloqueado) |
| 2026-03-04 19:40:00 |  | 1 | windows_security | Movimiento lateral | T1078.002 | Inicio de sesión de red de adm.carlos desde la estación de laura.gomez |
| 2026-03-04 19:40:01 |  | 1 | windows_security | Movimiento lateral | T1078.002 | Privilegios especiales para la cuenta robada |
| 2026-03-04 19:40:04 |  | 1 | windows_security | Movimiento lateral | T1569.002 | Servicio de ejecución remota instalado en el servidor de archivos |
| 2026-03-04 19:40:06 |  | 1 | sysmon | Movimiento lateral | T1021.002 | Consola remota en SRV-FS01 vía servicio de ejecución remota |
| 2026-03-04 20:05:00 |  | 1 | sysmon | Recolección | T1560.001 | Compresión con contraseña de carpetas de Finanzas y RRHH |
| 2026-03-04 20:23:00 |  | 1 | sysmon | Exfiltración | T1567.002 | Exfiltración con rclone a almacenamiento en la nube |
| 2026-03-04 20:23:01 |  | 1 | dns | Exfiltración | T1567.002 | Resolución del servicio de almacenamiento usado para exfiltrar |
| 2026-03-04 20:23:03 | 20:23:10 | 8 | firewall | Exfiltración | T1567.002 | Sesiones con gran volumen de datos enviados desde el servidor de archivos |
| 2026-03-05 07:10:00 |  | 1 | sysmon | Impacto | T1490 | Borrado de instantáneas de volumen |
| 2026-03-05 07:10:02 |  | 1 | edr_alertas | Impacto | T1490 | El EDR bloquea el borrado de instantáneas y genera alerta crítica |
| 2026-03-05 07:10:25 |  | 1 | sysmon | Impacto | T1490 | Desactivación de la recuperación de Windows |
| 2026-03-05 07:10:50 |  | 1 | sysmon | Impacto | T1070.001 | Borrado del registro de seguridad |
| 2026-03-05 07:10:51 |  | 1 | windows_security | Evasión de defensas | T1070.001 | Evento 1102: el registro de seguridad fue borrado |
