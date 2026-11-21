# Línea de tiempo · 03-llave-aws-expuesta

Generada automáticamente a partir de `verdad-terreno.csv`. Horas en UTC (Colombia = UTC−5).

| Inicio (UTC) | Fin (UTC) | Eventos | Fuente | Fase | Técnica | Descripción |
|---|---|---|---|---|---|---|
| 2026-03-05 04:02:00 |  | 1 | aws_cloudtrail | Descubrimiento | T1087.004 | Verificación de la identidad de la llave robada |
| 2026-03-05 04:02:40 |  | 1 | aws_cloudtrail | Descubrimiento | T1087.004 | Enumeración de usuarios de IAM |
| 2026-03-05 04:03:05 |  | 1 | aws_cloudtrail | Descubrimiento | T1069.003 | Revisión de permisos de la llave |
| 2026-03-05 04:04:00 |  | 1 | aws_cloudtrail | Descubrimiento | T1619 | Enumeración de buckets |
| 2026-03-05 04:05:00 |  | 1 | aws_cloudtrail | Exfiltración | T1530 | Descarga de un respaldo de base de datos |
| 2026-03-05 04:06:20 |  | 1 | aws_cloudtrail | Persistencia | T1136.003 | Creación de un usuario de IAM para persistencia |
| 2026-03-05 04:06:50 |  | 1 | aws_cloudtrail | Escalada de privilegios | T1098.003 | Asignación de AdministratorAccess al usuario nuevo |
| 2026-03-05 04:07:10 |  | 1 | aws_cloudtrail | Persistencia | T1098.001 | Creación de llave de acceso para el usuario nuevo |
| 2026-03-05 04:08:40 |  | 1 | aws_cloudtrail | Evasión de defensas | T1562.008 | Intento fallido de detener CloudTrail |
| 2026-03-05 04:14:00 |  | 1 | aws_cloudtrail | Impacto | T1496 | Lanzamiento de instancias GPU en sa-east-1 (probable criptominería) |
| 2026-03-05 04:15:00 |  | 1 | aws_cloudtrail | Impacto | T1496 | Lanzamiento de instancias GPU en us-east-1 (probable criptominería) |
| 2026-03-05 04:16:00 |  | 1 | aws_cloudtrail | Impacto | T1496 | Lanzamiento de instancias GPU en us-west-2 (probable criptominería) |
