# Solución · Escenario 02 · Ataque a la tienda en línea

[Enunciado](../escenarios/02-ataque-web.md) · [Línea de tiempo](linea-de-tiempo-02-ataque-web.md)

## Respuestas

1. **198.51.100.23** (geolocalizada en el dataset como Alemania). Herramientas: **Nmap Scripting Engine** para el escaneo y **sqlmap 1.8.2** para la inyección; luego un agente de navegador falso y **curl**.
2. El 3 de marzo a las 03:12 UTC, **escaneo de rutas** (T1595.003): `/admin/`, `/backup.zip`, `/.git/config`, `/.env`, `/server-status`, etc.
3. De 203 solicitudes del atacante, el WAF **bloqueó 170** y **dejó pasar 33**: las rutas que no coincidían con reglas, dos inyecciones ofuscadas y la web shell. "Bloqueó todo" no es cierto.
4. Sí. A las 03:29 dos inyecciones en `/rastreo` usaron **comentarios en línea (`/**/`), mayúsculas y minúsculas alternadas y codificación URL** (`uNiOn/**/sElEcT … from clientes`), que evadieron el grupo de reglas SQLi.
5. El servidor respondió **200** con **1,48 MB y 1,7 MB**, frente a respuestas normales de pocos KB para `/rastreo`, y con tiempos de 2,3 s: probable extracción de usuarios, claves, correos y teléfonos de la tabla `clientes`.
6. Sí: a las 03:35, `POST /static/uploads/img_7781.php?c=whoami` respondido con 200: **web shell** en la carpeta de cargas (T1505.003).
7. Corregir la inyección con **consultas parametrizadas**; tratar el WAF como defensa adicional, no única; alertar sobre respuestas de tamaño anómalo y sobre solicitudes permitidas de IPs que generaron muchos bloqueos; impedir la ejecución de scripts en la carpeta de cargas; eliminar la web shell y revisar el servidor; rotar credenciales de la base de datos y evaluar la notificación por exposición de datos personales.
