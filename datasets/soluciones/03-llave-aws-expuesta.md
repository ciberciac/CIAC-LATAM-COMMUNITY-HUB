# Solución · Escenario 03 · Llave de AWS expuesta

[Enunciado](../escenarios/03-llave-aws-expuesta.md) · [Línea de tiempo](linea-de-tiempo-03-llave-aws-expuesta.md)

## Respuestas

1. Usuario de IAM **ci-deploy** con la llave **AKIAIOSFODNN7EXAMPLE**, desde **192.0.2.99**, con `aws-cli/2.13.25 … kali` (Kali Linux).
2. ci-deploy normalmente opera desde **203.0.113.5** con **Boto3** y llamadas de despliegue. El 5 de marzo a las 04:02 UTC aparece desde otra IP, con la CLI desde Kali y llamadas de **descubrimiento de IAM** que el sistema de integración continua nunca hace.
3. `GetCallerIdentity`, `ListUsers`, `ListAttachedUserPolicies` y `ListBuckets` (T1087.004, T1069.003, T1619).
4. Sí: `GetObject` de **`andina-respaldos/db/clientes_2026-03-01.sql.gz`**, un respaldo de la base de datos de clientes (T1530).
5. Creó el usuario **backup-svc** (T1136.003), le asignó **AdministratorAccess** (T1098.003) y le creó una llave de acceso (T1098.001). Eso indica que ci-deploy tenía permisos de IAM excesivos.
6. Intentó **StopLogging** sobre `andina-trail` (T1562.008), pero recibió **AccessDenied**: el registro siguió activo.
7. Con la llave de backup-svc lanzó **RunInstances** de **4 instancias p3.8xlarge** (GPU) en **sa-east-1, us-east-1 y us-west-2**: criptominería (T1496).
8. Desactivar las llaves de ci-deploy y backup-svc, eliminar backup-svc, terminar las instancias en todas las regiones, revisar otras regiones y recursos creados, y buscar dónde se filtró la llave (repositorios, variables de CI). Mejoras: credenciales temporales (OIDC) para CI en lugar de llaves estáticas, mínimo privilegio, condiciones por IP de origen, alertas de GuardDuty y de presupuesto, y política que impida cambios en CloudTrail.
