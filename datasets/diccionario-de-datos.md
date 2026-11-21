# Diccionario de datos

Campo común a todas las fuentes: **`evento_id`** (UUID único, relaciona el evento con las soluciones).

## Sysmon
| Campo | Descripción |
|---|---|
| `UtcTime` | Fecha y hora UTC del evento |
| `host` | Equipo |
| `EventID` | 1 creación de proceso · 3 conexión de red · 10 acceso a proceso · 11 creación de archivo · 13 cambio en el registro · 22 consulta DNS |
| `Image`, `CommandLine`, `ProcessGuid`, `ProcessId`, `Hashes` | Proceso (evento 1 y otros) |
| `ParentImage` | Proceso padre (evento 1) |
| `User` | Usuario |
| `SourceIp`, `SourcePort`, `DestinationIp`, `DestinationPort`, `DestinationHostname`, `Protocol`, `Initiated` | Conexión (evento 3) |
| `SourceImage`, `TargetImage`, `GrantedAccess` | Acceso a proceso (evento 10) |
| `TargetFilename` | Archivo creado (evento 11) |
| `TargetObject`, `Details`, `EventType` | Clave y valor del registro (evento 13) |
| `QueryName`, `QueryResults`, `QueryStatus` | Consulta DNS (evento 22) |

## Seguridad de Windows
| Campo | Descripción |
|---|---|
| `timestamp`, `host`, `canal` (Security / System), `EventID`, `descripcion` | Generales |
| `TargetUserName`, `TargetDomainName`, `SubjectUserName` | Cuentas involucradas |
| `LogonType` | 2 interactivo · 3 red · 10 remoto interactivo (RDP) |
| `IpAddress`, `WorkstationName`, `AuthenticationPackageName` | Origen del inicio de sesión |
| `Status`, `SubStatus`, `FailureReason` | Motivo del error (4625) |
| `PrivilegeList` | Privilegios asignados (4672) |
| `NewProcessName`, `ParentProcessName`, `CommandLine` | Proceso creado (4688) |
| `TaskName` | Tarea programada (4698) |
| `ServiceName`, `ImagePath` | Servicio instalado (7045) |

## EDR
`timestamp`, `host`, `usuario`, `severidad`, `nombre_alerta`, `tecnica_attack`, `proceso`, `linea_comandos`, `hash_sha256`, `accion` (detectado / bloqueado), `estado`.

## Firewall
`timestamp`, `dispositivo`, `accion` (allow / deny), `regla`, `zona_origen`, `zona_destino` (LAN, SERVIDORES, DMZ, INTERNET), `ip_origen`, `puerto_origen`, `ip_destino`, `puerto_destino`, `protocolo`, `aplicacion`, `usuario`, `bytes_enviados`, `bytes_recibidos`, `duracion_s`, `pais_destino` (geolocalización ficticia).

## Proxy
`timestamp`, `proxy`, `ip_cliente`, `usuario`, `metodo`, `url`, `host`, `codigo_http`, `bytes`, `user_agent`, `categoria`, `accion` (permitido / bloqueado), `tipo_contenido`.

## DNS
`timestamp`, `servidor_dns`, `ip_cliente`, `host_cliente`, `consulta`, `tipo`, `respuesta`, `rcode` (NOERROR / NXDOMAIN).

## WAF (formato AWS WAF)
`timestamp` (milisegundos *epoch*), `webaclId`, `action` (ALLOW / BLOCK), `terminatingRuleId`, `terminatingRuleType`, `httpSourceName`, `httpRequest.clientIp`, `httpRequest.country`, `httpRequest.uri`, `httpRequest.args`, `httpRequest.httpMethod`, `httpRequest.host`, `httpRequest.userAgent`, `responseCodeSent`.

## Servidor web
`timestamp`, `servidor`, `host`, `ip_cliente`, `metodo`, `uri`, `query`, `codigo`, `bytes`, `tiempo_ms`, `user_agent`.

## Correo
`timestamp`, `gateway`, `remitente`, `destinatario`, `asunto`, `ip_remitente`, `spf`, `dkim`, `dmarc`, `adjuntos`, `hash_adjunto`, `url_en_cuerpo`, `veredicto` (entregado / cuarentena).

## AWS CloudTrail
Estructura estándar de CloudTrail: `eventTime`, `eventSource`, `eventName`, `awsRegion`, `sourceIPAddress`, `userAgent`, `userIdentity` (`type`, `arn`, `accountId`, `accessKeyId`, `userName`), `requestParameters`, `responseElements`, `errorCode`, `errorMessage`, `readOnly`, `eventType`, `eventCategory`. En este dataset `eventID` es igual a `evento_id`. `cloudtrail-formato-nativo.json` tiene la estructura `{"Records": [...]}` que entrega AWS.

## Entra ID · inicios de sesión
`createdDateTime`, `userPrincipalName`, `appDisplayName`, `ipAddress`, `clientAppUsed`, `status.errorCode` (0 éxito · 50126 credenciales inválidas · 500121 falló la autenticación fuerte), `status.failureReason`, `isInteractive`, `conditionalAccessStatus`, `authenticationRequirement`, `location.city`, `location.countryOrRegion`, `deviceDetail.operatingSystem`, `deviceDetail.browser`, `riskLevelDuringSignIn`, `correlationId`.

## Entra ID · auditoría
`activityDateTime`, `activityDisplayName`, `category`, `result`, `loggedByService`, `initiatedBy.user.userPrincipalName`, `initiatedBy.user.ipAddress`, `targetResources` (lista con `displayName`, `type`, `modifiedProperties`).

## Microsoft 365 · auditoría
`CreationTime`, `Operation`, `Workload`, `UserId`, `ClientIP`, `ResultStatus`, `Parameters` (lista de `Name` / `Value`), `OrganizationName`.

## Linux · autenticación
`timestamp`, `host`, `proceso` (sshd, sudo, CRON), `pid`, `usuario`, `ip_origen`, `resultado` (exito / fallo / info), `mensaje` (línea al estilo `auth.log`).
