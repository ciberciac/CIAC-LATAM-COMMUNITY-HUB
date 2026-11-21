# Cómo usar los datasets

## Opción 1 · DuckDB (sin instalar un SIEM)
[DuckDB](https://duckdb.org) consulta CSV y JSON Lines directamente con SQL. Funciona en Windows, macOS y Linux, o desde Python (`pip install duckdb`).

```sql
-- Desde la carpeta datasets/fuentes
-- Procesos lanzados por wscript.exe
SELECT UtcTime, host, User, Image, CommandLine
FROM 'sysmon/sysmon.jsonl'
WHERE EventID = 1 AND ParentImage ILIKE '%wscript.exe';

-- Destinos con conexiones a intervalos regulares (posible baliza)
SELECT ip_origen, ip_destino, count(*) AS sesiones,
       round(avg(bytes_enviados)) AS bytes_promedio
FROM 'firewall/firewall.csv'
WHERE accion = 'allow' AND zona_destino = 'INTERNET'
GROUP BY ALL HAVING count(*) > 50 ORDER BY bytes_promedio LIMIT 20;

-- Mayor volumen de datos enviados a Internet
SELECT ip_origen, ip_destino, sum(bytes_enviados)/1e9 AS gb_enviados
FROM 'firewall/firewall.csv' GROUP BY ALL ORDER BY gb_enviados DESC LIMIT 10;

-- Inicios de sesión fallidos por IP en Entra ID
SELECT ipAddress, count(*) AS fallos, count(DISTINCT userPrincipalName) AS cuentas
FROM 'azure-entra-signin/azure-entra-signin.jsonl'
WHERE status.errorCode <> 0 GROUP BY ALL ORDER BY fallos DESC;

-- Acciones de IAM en CloudTrail
SELECT eventTime, userIdentity.userName, sourceIPAddress, eventName, errorCode
FROM 'aws-cloudtrail/aws-cloudtrail.jsonl'
WHERE eventSource = 'iam.amazonaws.com' AND NOT readOnly ORDER BY eventTime;
```

## Opción 2 · Python y pandas

```python
import pandas as pd
sysmon = pd.read_json("datasets/fuentes/sysmon/sysmon.jsonl", lines=True)
fw = pd.read_csv("datasets/fuentes/firewall/firewall.csv")
print(sysmon[sysmon.EventID == 1].groupby("Image").size().sort_values().head(15))  # procesos menos frecuentes
```

## Opción 3 · Azure Data Explorer (KQL gratis)
El **clúster gratuito de Azure Data Explorer** permite practicar KQL, el mismo lenguaje de Microsoft Sentinel y Defender.
1. Crea un clúster gratuito en dataexplorer.azure.com.
2. **Get data → Local file**, sube el `.jsonl` o el `.csv` y crea una tabla (por ejemplo `Sysmon`).
3. Consulta:

```kql
Sysmon
| where EventID == 1 and ParentImage endswith "wscript.exe"
| project UtcTime, host, User, CommandLine
```

## Opción 4 · Splunk
**Settings → Add Data → Upload**, elige el `.jsonl` con *sourcetype* `_json` (o el `.csv` con `csv`). Ajusta el campo de tiempo: `UtcTime` (Sysmon), `timestamp` (la mayoría), `eventTime` (CloudTrail), `createdDateTime` (Entra inicios de sesión), `activityDateTime` (Entra auditoría), `CreationTime` (Microsoft 365). En WAF, `timestamp` está en milisegundos *epoch*.

```spl
index=main source="sysmon.jsonl" EventID=1 ParentImage="*wscript.exe"
| table UtcTime host User CommandLine
```

## Opción 5 · Elastic
En Kibana: **Integrations → Upload a file**, sube el `.jsonl` o el `.csv` y crea el índice. Luego explora en **Discover** o con ES|QL:

```esql
FROM sysmon | WHERE EventID == 1 AND ParentImage LIKE "*wscript.exe" | KEEP UtcTime, host, User, CommandLine
```

## Opción 6 · Otros SIEM y XDR
La mayoría permite cargar archivos JSON o CSV como fuente personalizada. Mapea el campo de tiempo indicado arriba y, si la plataforma lo admite, usa `evento_id` como identificador único.

## Consejos
- Empieza por el **contexto**: ¿qué es normal en la empresa? Mira los procesos, destinos y usuarios más frecuentes antes de buscar lo raro.
- Las horas están en **UTC**: el horario laboral de la empresa es de 13:00 a 23:00 UTC.
- Correlaciona por **host, IP, usuario y tiempo** entre fuentes.
- Compara tus hallazgos con [`soluciones/verdad-terreno.csv`](soluciones/verdad-terreno.csv) para medir aciertos y omisiones de tus detecciones.
