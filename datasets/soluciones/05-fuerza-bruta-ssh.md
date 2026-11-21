# Solución · Escenario 05 · Fuerza bruta SSH

[Enunciado](../escenarios/05-fuerza-bruta-ssh.md) · [Línea de tiempo](linea-de-tiempo-05-fuerza-bruta-ssh.md)

## Respuestas

1. **192.0.2.50**, fuerza bruta de contraseñas por SSH (T1110.001): **380 intentos** fallidos en unos 13 minutos desde las 08:40 UTC del 2 de marzo.
2. Intentó `deploy` (192), `ubuntu` (71), `root` (70) y `admin` (47). Comprometió **deploy** a las **08:52:45** con **contraseña** (normalmente la cuenta entra con llave pública desde 10.20.5.10).
3. Por la regla **"Internet-a-DMZ-ssh-temporal"**, que permite SSH desde Internet hacia la IP pública: una regla temporal que nunca se retiró.
4. Con sudo: descarga de `/tmp/.x` desde `pool-mineria.example` con wget (T1105), `chmod +x` (T1222.002) y una entrada de **crontab** cada 5 minutos (T1053.003).
5. **Minero de criptomonedas** (T1496): el firewall registra conexiones persistentes de 172.16.10.20 a **203.0.113.90:3333** (puerto típico de pools de minería) cada 5 minutos desde el compromiso.
6. Eliminar la regla temporal; deshabilitar la autenticación por contraseña en SSH y el acceso directo de root; bloquear la cuenta deploy y rotar sus llaves; eliminar el minero y la entrada de cron, o reconstruir el servidor; limitar intentos (fail2ban); bloquear la salida de la DMZ a Internet salvo lo necesario.
