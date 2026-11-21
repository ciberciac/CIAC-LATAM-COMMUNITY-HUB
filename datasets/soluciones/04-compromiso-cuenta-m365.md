# Solución · Escenario 04 · Compromiso de cuenta de Microsoft 365

[Enunciado](../escenarios/04-compromiso-cuenta-m365.md) · [Línea de tiempo](linea-de-tiempo-04-compromiso-cuenta-m365.md)

## Respuestas

1. **Rociado de contraseñas** (T1110.003) el 6 de marzo desde las 06:30 UTC: **220 intentos** fallidos (código 50126) contra las **30 cuentas**, desde **20 IPs** (198.51.100.151–170) ubicadas en Ámsterdam, contra *Office 365 Exchange Online* con autenticación de un solo factor.
2. **marta.rios** (finanzas). El atacante tenía la contraseña y provocó **5 notificaciones de MFA** rechazadas (código 500121) hasta que la usuaria aceptó una: **fatiga de MFA** (T1621).
3. A las **07:22 UTC** desde **198.51.100.150** (Ámsterdam), con riesgo **alto** durante el inicio de sesión.
4. A las 07:25 marta.rios dio **consentimiento** a la aplicación **"Visor PDF Pro"** con permisos `Mail.Read Mail.Send offline_access User.Read` (T1528): acceso persistente al correo aunque se cambie la contraseña.
5. Dos reglas (T1564.008 y T1114.003): **"."** mueve los correos de `pagos@cliente-mayorista.example` a *RSS Feeds* y los marca como leídos, para que la víctima no vea las respuestas del cliente; **".."** reenvía a `marta.rios.finanzas@correo-gratis.example` los correos con *factura*, *pago* o *transferencia*. Además, 30 accesos masivos al buzón (MailItemsAccessed).
6. A las 08:32, *"Actualización de datos bancarios para pagos"* a **tesoreria@cliente-mayorista.example** (T1656): fraude BEC.
7. Revocar sesiones y tokens, restablecer la contraseña y revisar los métodos MFA; **eliminar el consentimiento** y la aplicación; borrar las reglas; avisar al cliente por un canal verificado; buscar otras cuentas con inicio de sesión exitoso desde esas IPs. Prevención: MFA resistente a phishing o con **coincidencia de números**, bloqueo de autenticación heredada, acceso condicional por riesgo y ubicación, **restringir el consentimiento** de usuarios a aplicaciones, alertas de reglas de reenvío externo y verificación telefónica de cambios bancarios.
