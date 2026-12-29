# RA3 · Servidors web

> **RA3.** Administra servidors web aplicant criteris de configuració i assegurant el funcionament del servei.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra3.md).

!!! abstract "A3 · Servidors web, certificats i monitoratge (12 h)"
    - **Pt3.1** Apache a `us1` i Nginx a `us2`, amb un lloc virtual per alumne amb el domini propi: en local, a Proxmox, a casa i a Amazon.
    - **Pt3.2** Zona `/privat` amb autenticació Basic o Digest; mòduls rewrite, headers, userdir i PHP-FPM.
    - **Pt3.3** Certificats amb CA pròpia (OpenSSL) i Let's Encrypt amb certbot a Amazon; redirecció a HTTPS, HSTS i HTTP/2.
    - **Pt3.4** server-status i server-info integrats a Zabbix; estadístiques amb GoAccess i comparativa amb Matomo.
    - **Pt3.5** Àlies `/netboot` al lloc virtual i lloc intranet a IIS amb protecció d'URL.
    - **D3** Documentació (inclou la lectura de documentació oficial en anglès).

## 1. Fonaments i protocols

El **web** és un sistema client-servidor: el **client** (navegador, `curl`, una app) demana
**recursos** identificats per una **URL** i el **servidor** els retorna.

```text
https://www.asix2.lan:443/docs/index.html?lang=ca#apartat2
└─┬─┘   └─────┬──────┘└┬┘└───────┬──────┘└───┬───┘└───┬───┘
esquema     host     port      camí        consulta  fragment (no s'envia al servidor)
```

### HTTP

HTTP és un protocol de text, **sense estat** (cada petició és independent; l'estat es manté amb
*cookies* o *tokens*).

```http
GET /index.html HTTP/1.1
Host: www.asix2.lan
User-Agent: curl/8.x
Accept: */*

HTTP/1.1 200 OK
Date: Fri, 04 Dec 2026 10:00:00 GMT
Server: Apache
Content-Type: text/html; charset=UTF-8
Content-Length: 1234

<!doctype html>...
```

| Mètode | Ús |
| --- | --- |
| `GET` | Obtenir un recurs |
| `HEAD` | Com GET, però només les capçaleres |
| `POST` | Enviar dades (formularis) |
| `PUT` / `PATCH` / `DELETE` | Crear, modificar o esborrar recursos (API REST) |
| `OPTIONS` | Consultar els mètodes permesos |

| Codi | Classe | Exemples |
| --- | --- | --- |
| 1xx | Informatiu | `101 Switching Protocols` (WebSocket) |
| 2xx | Èxit | `200 OK`, `201 Created`, `204 No Content` |
| 3xx | Redirecció | `301 Moved Permanently`, `302 Found`, `304 Not Modified` |
| 4xx | Error del client | `400`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found` |
| 5xx | Error del servidor | `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable` |

**Versions.** HTTP/1.1 (connexions persistents, capçalera `Host` obligatòria) · HTTP/2 (binari,
multiplexació de peticions en una connexió, sempre amb TLS als navegadors) · HTTP/3 (sobre
**QUIC/UDP 443**, menys latència).

**MIME.** La capçalera `Content-Type` indica el tipus de contingut (`text/html`, `image/png`,
`application/json`) perquè el client sàpiga com tractar-lo.

### Contingut estàtic i dinàmic

- **Estàtic**: fitxers que el servidor envia tal com són (HTML, CSS, imatges).
- **Dinàmic**: un programa genera la resposta (PHP, Python, Node.js). El servidor web el crida per
  **FastCGI** (`php-fpm`), com a mòdul o fent de **proxy invers** cap a l'aplicació.

### Servidors web habituals

| Servidor | Característiques |
| --- | --- |
| **Apache HTTP Server** | Modular, configuració distribuïda (`.htaccess`), molt documentat |
| **Nginx** | Basat en esdeveniments, molt eficient amb moltes connexions, molt usat com a proxy invers |
| **IIS** | Servidor web de Windows Server, integrat amb Active Directory |
| Caddy, LiteSpeed, Lighttpd | Alternatives (Caddy obté certificats TLS automàticament) |

## 2. Instal·lació

=== "Ubuntu 26.04 · Apache"

    ```bash
    sudo apt install apache2
    sudo ufw allow "Apache Full"        # 80 i 443
    ```

    | Element | Ruta |
    | --- | --- |
    | Configuració principal | `/etc/apache2/apache2.conf` |
    | Ports | `/etc/apache2/ports.conf` |
    | Llocs | `/etc/apache2/sites-available/` → `a2ensite` / `a2dissite` |
    | Mòduls | `/etc/apache2/mods-available/` → `a2enmod` / `a2dismod` |
    | Arrel per defecte | `/var/www/html` |
    | Registres | `/var/log/apache2/access.log`, `error.log` |
    | Usuari del procés | `www-data` |

=== "AlmaLinux 10 (ampliació) · Apache"

    ```bash
    sudo dnf install httpd mod_ssl
    sudo systemctl enable --now httpd
    sudo firewall-cmd --permanent --add-service={http,https} && sudo firewall-cmd --reload
    ```

    | Element | Ruta |
    | --- | --- |
    | Configuració principal | `/etc/httpd/conf/httpd.conf` |
    | Configuracions addicionals | `/etc/httpd/conf.d/*.conf` (no hi ha `a2ensite`) |
    | Mòduls | `/etc/httpd/conf.modules.d/` |
    | Arrel per defecte | `/var/www/html` |
    | Registres | `/var/log/httpd/` |
    | Usuari del procés | `apache` |

=== "Nginx (totes dues)"

    ```bash
    sudo apt install nginx        # Ubuntu
    sudo dnf install nginx        # AlmaLinux
    sudo systemctl enable --now nginx
    ```

    Configuració a `/etc/nginx/nginx.conf`; llocs a `/etc/nginx/sites-available/` (Ubuntu) o
    `/etc/nginx/conf.d/*.conf` (AlmaLinux).

### IIS (Windows Server 2025)

```powershell
Install-WindowsFeature Web-Server, Web-Url-Auth, Web-Basic-Auth, Web-Windows-Auth -IncludeManagementTools
New-Item -ItemType Directory C:\inetpub\intranet
New-Website -Name "intranet" -HostHeader "intranet.windows.asix2.lan" -Port 80 -PhysicalPath "C:\inetpub\intranet"
```

Al **Gestor d'IIS**, cada lloc té *enllaços* (*bindings*: IP, port, nom de host i certificat),
mòduls i regles d'accés. La **protecció d'URL** (autorització d'URL) permet o denega l'accés a una
carpeta segons l'usuari o el grup de Windows:

```xml title="C:\inetpub\intranet\privat\web.config"
<configuration>
  <system.webServer>
    <security>
      <authorization>
        <remove users="*" roles="" verbs="" />
        <add accessType="Allow" roles="Administradors" />
      </authorization>
    </security>
  </system.webServer>
</configuration>
```

Cal desactivar l'autenticació anònima en aquesta carpeta i activar-ne una altra (Windows o Basic sobre HTTPS).

!!! tip "Comprova sempre la sintaxi abans de recarregar"
    `sudo apachectl configtest` · `sudo nginx -t` · després `sudo systemctl reload apache2|httpd|nginx`.

## 3. Mòduls i contingut dinàmic

Apache s'amplia amb mòduls:

| Mòdul | Funció |
| --- | --- |
| `mod_ssl` | HTTPS |
| `mod_rewrite` | Reescriptura d'URL i redireccions |
| `mod_headers` | Afegir o modificar capçaleres |
| `mod_proxy`, `mod_proxy_http`, `mod_proxy_fcgi` | Proxy invers i connexió amb PHP-FPM |
| `mod_auth_basic`, `mod_auth_digest`, `mod_authnz_ldap` | Autenticació |
| `mod_status`, `mod_info` | Estat i configuració del servidor |
| `mod_userdir` | Pàgines personals `~usuari` |
| `mod_http2` | HTTP/2 |

Exemples de `mod_alias`, `mod_userdir` i `mod_info`:

```apache
# Àlies: publica un directori de fora de l'arrel del lloc (p. ex. les imatges de l'arrencada per xarxa)
Alias /netboot /srv/tftp
<Directory /srv/tftp>
    Options +Indexes
    Require ip 192.168.150.0/24
</Directory>

# Pàgines personals: http://servidor/~anna → /home/anna/public_html  (a2enmod userdir)

# Configuració carregada del servidor (a2enmod info)
<Location "/server-info">
    SetHandler server-info
    Require ip 192.168.150.0/24
</Location>
```

**MPM** (*Multi-Processing Module*): Apache fa servir `event` per defecte. Per executar PHP es
recomana **PHP-FPM** en lloc de `mod_php`:

=== "Ubuntu 26.04"

    ```bash
    sudo apt install php-fpm
    sudo a2enmod proxy_fcgi setenvif
    sudo a2enconf php8.5-fpm        # la versió depèn del paquet instal·lat
    sudo systemctl reload apache2
    echo '<?php phpinfo();' | sudo tee /var/www/html/info.php   # esborra-ho després de provar
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo dnf install php php-fpm
    sudo systemctl enable --now php-fpm   # httpd ja inclou la configuració a conf.d/php.conf
    sudo systemctl restart httpd
    ```

## 4. Llocs virtuals

Un mateix servidor pot servir diversos llocs. Hi ha tres maneres de distingir-los:

| Tipus | Com es distingeixen | Ús |
| --- | --- | --- |
| **Basat en nom** | Capçalera `Host` (i SNI amb TLS) | El més habitual: molts dominis en una IP |
| Basat en IP | IP de destinació | Quan cada lloc té la seva IP |
| Basat en port | Port de destinació | Serveis interns, administració |

<figure markdown="span">
  [![Tres noms arriben a la mateixa adreça i el servidor tria la carpeta segons la capçalera Host](assets/images/web-llocs-virtuals.svg){ width="800" loading=lazy }](assets/images/web-llocs-virtuals.svg)
  <figcaption>El nom que demana el navegador decideix quin web surt.</figcaption>
</figure>

Cal que el nom resolgui a la IP del servidor (registre `A` o `CNAME` al DNS de l'[RA1](ra1-dns.md)).

=== "Apache"

    ```apache title="/etc/apache2/sites-available/intranet.asix2.lan.conf"
    <VirtualHost *:80>
        ServerName intranet.asix2.lan
        ServerAlias intra.asix2.lan
        DocumentRoot /var/www/intranet
        ServerAdmin admin@asix2.lan

        <Directory /var/www/intranet>
            Options -Indexes +FollowSymLinks
            AllowOverride None
            Require all granted
        </Directory>

        ErrorDocument 404 /errors/404.html
        ErrorLog  ${APACHE_LOG_DIR}/intranet_error.log
        CustomLog ${APACHE_LOG_DIR}/intranet_access.log combined
    </VirtualHost>
    ```

    ```bash
    sudo mkdir -p /var/www/intranet && echo "Intranet" | sudo tee /var/www/intranet/index.html
    sudo a2ensite intranet.asix2.lan && sudo systemctl reload apache2
    ```

    A AlmaLinux el fitxer va a `/etc/httpd/conf.d/intranet.conf` i les variables de registre són rutes completes (`/var/log/httpd/...`).

=== "Nginx"

    ```nginx title="/etc/nginx/sites-available/intranet.asix2.lan"
    server {
        listen 80;
        server_name intranet.asix2.lan intra.asix2.lan;
        root /var/www/intranet;
        index index.html index.php;

        access_log /var/log/nginx/intranet_access.log;
        error_log  /var/log/nginx/intranet_error.log;

        location / {
            try_files $uri $uri/ =404;
        }
        location ~ \.php$ {
            include snippets/fastcgi-php.conf;
            fastcgi_pass unix:/run/php/php-fpm.sock;
        }
    }
    ```

    ```bash
    sudo ln -s /etc/nginx/sites-available/intranet.asix2.lan /etc/nginx/sites-enabled/
    sudo nginx -t && sudo systemctl reload nginx
    ```

**Proxy invers.** Nginx o Apache reben la petició i la passen a una aplicació interna:

```nginx
location /app/ {
    proxy_pass http://127.0.0.1:8080/;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

## 5. Autenticació i control d'accés

**Control d'accés per origen** (qui pot connectar-se):

```apache
<Directory /var/www/intranet/admin>
    Require ip 192.168.150.0/24
</Directory>
```

```nginx
location /admin/ { allow 192.168.150.0/24; deny all; }
```

**Autenticació d'usuaris:**

| Mètode | Funcionament | Seguretat |
| --- | --- | --- |
| **Basic** | Usuari i contrasenya en Base64 a cada petició | Només acceptable sobre HTTPS |
| **Digest** | Envia un *hash* amb un valor únic (*nonce*) | Millor que Basic sense TLS, però obsolet |
| LDAP / Active Directory | Valida contra un directori (`mod_authnz_ldap`) | Centralitzat |
| OAuth 2.0 / OpenID Connect, SAML | Inici de sessió únic amb un proveïdor d'identitat | Aplicacions modernes |

=== "Apache · Basic"

    ```bash
    sudo htpasswd -c /etc/apache2/.htpasswd anna     # -c només la primera vegada
    sudo htpasswd /etc/apache2/.htpasswd pere
    ```

    ```apache
    <Directory /var/www/intranet/privat>
        AuthType Basic
        AuthName "Zona privada"
        AuthUserFile /etc/apache2/.htpasswd
        Require valid-user
    </Directory>
    ```

=== "Apache · Digest"

    ```bash
    sudo a2enmod auth_digest
    sudo htdigest -c /etc/apache2/.htdigest "Zona privada" anna
    ```

    ```apache
    <Directory /var/www/intranet/privat>
        AuthType Digest
        AuthName "Zona privada"
        AuthDigestProvider file
        AuthUserFile /etc/apache2/.htdigest
        Require valid-user
    </Directory>
    ```

=== "Nginx · Basic"

    ```nginx
    location /privat/ {
        auth_basic "Zona privada";
        auth_basic_user_file /etc/nginx/.htpasswd;
    }
    ```

Combinar regles amb Apache: `<RequireAll>` (totes) i `<RequireAny>` (qualsevol).

## 6. Certificats digitals i HTTPS

**TLS** xifra la comunicació, garanteix la integritat i autentica el servidor amb un
**certificat X.509** signat per una **autoritat de certificació (CA)**.

<figure markdown="span">
  [![El navegador i el servidor pacten claus, es comprova el certificat i tot passa a anar xifrat](assets/images/https-tls.svg){ width="800" loading=lazy }](assets/images/https-tls.svg)
  <figcaption>El certificat es comprova abans d'enviar cap contrasenya.</figcaption>
</figure>

Tipus de certificat:

- **Autosignat**: per a proves; el navegador mostra un avís.
- **CA interna**: l'organització en crea una i la distribueix als seus equips.
- **CA pública**: Let's Encrypt (gratuïta, protocol **ACME**, 90 dies; **64 a partir del 10/2/2027** i 45 del 16/2/2028) o comercials (DV, OV, EV).

=== "Autosignat (laboratori)"

    ```bash
    sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
      -keyout /etc/ssl/private/intranet.key -out /etc/ssl/certs/intranet.crt \
      -subj "/CN=intranet.asix2.lan" -addext "subjectAltName=DNS:intranet.asix2.lan"
    ```

    ```apache
    <VirtualHost *:443>
        ServerName intranet.asix2.lan
        DocumentRoot /var/www/intranet
        SSLEngine on
        SSLCertificateFile    /etc/ssl/certs/intranet.crt
        SSLCertificateKeyFile /etc/ssl/private/intranet.key
    </VirtualHost>
    ```

    ```bash
    sudo a2enmod ssl && sudo systemctl reload apache2
    ```

=== "Let's Encrypt (domini públic)"

    ```bash
    sudo apt install certbot python3-certbot-apache      # o python3-certbot-nginx
    # AlmaLinux: sudo dnf install epel-release && sudo dnf install certbot python3-certbot-apache
    sudo certbot --apache -d www.elteudomini.cat
    sudo certbot renew --dry-run                         # la renovació és automàtica (timer)
    ```

    Els certificats públics duren cada cop menys (màxim 100 dies des del 15/3/2027 i 47 des del
    15/3/2029): no programis res «cada 60 dies». Deixa que decideixi certbot, i vigila la data
    connectant-t'hi, no mirant el fitxer.

    Cal un domini públic que apunti al servidor i el port 80 accessible (repte HTTP-01), o
    accés a l'API del DNS (repte DNS-01, necessari per a certificats comodí `*.domini`).

### Servidors de certificats (CA pròpia)

Una organització pot tenir la seva pròpia **autoritat de certificació** per emetre certificats als
seus servidors interns. El certificat arrel de la CA s'instal·la als equips de l'organització
(per GPO a Windows, a `/usr/local/share/ca-certificates/` + `update-ca-certificates` a Ubuntu, o a
`/etc/pki/ca-trust/source/anchors/` + `update-ca-trust` a AlmaLinux) i així els navegadors hi confien.

```bash
# CA mínima amb OpenSSL (laboratori)
umask 077
# 1. La CA: clau amb contrasenya i certificat que només serveix per signar
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-384 -aes-256-cbc -out ca.key
openssl req -x509 -new -key ca.key -days 1825 -subj "/CN=CA ASIX2" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.crt
# 2. El servidor: clau i petició
openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout web.key -out web.csr \
  -subj "/CN=intranet.asix2.lan"
# 3. La CA decideix noms i usos, i signa
cat > web.ext <<'FI'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature
extendedKeyUsage=serverAuth
subjectAltName=DNS:intranet.asix2.lan
subjectKeyIdentifier=hash
authorityKeyIdentifier=keyid
FI
openssl x509 -req -in web.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 90 -extfile web.ext -out web.crt
openssl verify -x509_strict -purpose sslserver -verify_hostname intranet.asix2.lan -CAfile ca.crt web.crt
```

!!! danger "La CA no copia el que li demanen"
    Molts exemples fan servir `-copy_extensions copy`: la CA signa **els noms i permisos que porta la
    petició**, siguin els que siguin. Qui la faci hi podria posar un nom que no és seu. Escriu les
    extensions a la CA, com aquí, i mira la petició abans: `openssl req -in web.csr -noout -text`.

En producció es fan servir eines com **step-ca** (amb ACME, com Let's Encrypt però intern),
Active Directory Certificate Services o EJBCA.

### Assegurar la comunicació

```bash
sudo a2enmod ssl headers http2 && sudo systemctl restart apache2
```

```apache
# Redirigeix HTTP → HTTPS
<VirtualHost *:80>
    ServerName intranet.asix2.lan
    Redirect permanent / https://intranet.asix2.lan/
</VirtualHost>

# Dins del VirtualHost *:443
SSLProtocol -all +TLSv1.2 +TLSv1.3
Header always set Strict-Transport-Security "max-age=31536000"
Protocols h2 http/1.1
```

Altres bones pràctiques: `ServerTokens Prod` i `ServerSignature Off` (Apache) o
`server_tokens off;` (Nginx) per no revelar la versió; `Options -Indexes`; capçaleres
`X-Content-Type-Options: nosniff` i `Content-Security-Policy`; un tallafoc d'aplicació (WAF) com
ModSecurity.

!!! tip "Practica-ho: vuit webs trencats"
    Material opcional. Al [lab 2 de Certificats segurs](https://diegogonzalez48.github.io/Certificats-Segurs/labs/lab2/) diagnostiques vuit errors d'HTTPS (caducat, sense la intermèdia, nom equivocat…). La [L4](https://diegogonzalez48.github.io/Certificats-Segurs/l4-renovar/) explica com renovar-los sols.

## 7. Monitorització

=== "mod_status (Apache)"

    ```apache
    <Location "/server-status">
        SetHandler server-status
        Require ip 192.168.150.0/24
    </Location>
    ExtendedStatus On
    ```

    `https://servidor/server-status?auto` dona les dades en format llegible per a eines com Zabbix.

=== "stub_status (Nginx)"

    ```nginx
    location = /nginx_status { stub_status; allow 192.168.150.0/24; deny all; }
    ```

Proves de càrrega i disponibilitat:

```bash
ab -n 1000 -c 50 http://intranet.asix2.lan/        # Apache Bench (paquet apache2-utils / httpd-tools)
curl -o /dev/null -s -w "%{http_code} %{time_total}s\n" https://intranet.asix2.lan/
```

**Zabbix 8.0 LTS** recull aquestes dades i avisa si el servei cau o va lent. Té plantilles
preparades: **Apache by HTTP** (llegeix `server-status?auto`) i **Nginx by HTTP** (llegeix
`stub_status`). S'afegeix el servidor com a *host*, se li assigna la plantilla i es defineix la URL
de l'estat a les macros. Altres eines: Prometheus + Grafana, Uptime Kuma.

## 8. Registres i estadístiques

El format `combined` d'Apache (i el predeterminat de Nginx) registra:

```text
192.168.150.105 - anna [04/Dec/2026:10:15:32 +0100] "GET /privat/ HTTP/1.1" 200 5120 "-" "Mozilla/5.0 ..."
IP client        usuari data i hora                  petició                codi  bytes referent agent
```

```bash
sudo tail -f /var/log/apache2/access.log
awk '{print $1}' /var/log/apache2/access.log | sort | uniq -c | sort -rn | head   # IP que més accedeixen
awk '{print $9}' /var/log/apache2/access.log | sort | uniq -c                      # codis de resposta
grep " 404 " /var/log/apache2/access.log | awk '{print $7}' | sort | uniq -c | sort -rn | head
sudo goaccess /var/log/apache2/access.log --log-format=COMBINED -o /var/www/html/informe.html
```

**GoAccess o Matomo?**

| | GoAccess | Matomo |
| --- | --- | --- |
| Font de dades | Registres del servidor (`access.log`) | Codi JavaScript a les pàgines (o importació de registres) |
| Instal·lació | Una ordre, sense base de dades | Aplicació PHP + MySQL/MariaDB |
| Informació | Visites, IP, codis d'estat, robots, ample de banda | Comportament de l'usuari: recorreguts, objectius, dispositius |
| Privadesa | No envia res a tercers | Autoallotjat; es pot configurar sense galetes (RGPD) |

Webalizer, que es feia servir abans, ja no és als repositoris d'Ubuntu 26.04.

Els registres es roten automàticament amb **logrotate** (`/etc/logrotate.d/apache2`).
El registre d'errors (`error.log`) és el primer lloc on mirar quan una pàgina dona `500` o `403`.

## 9. Navegadors web

El navegador és el client del servei. Paràmetres d'aparença i d'ús que cal conèixer:

| Paràmetre | On es configura | Per a què |
| --- | --- | --- |
| Pàgina d'inici, motor de cerca, idioma | Configuració general | L'idioma s'envia al servidor amb la capçalera `Accept-Language` |
| Aparença: tema, mida de lletra, zoom | Configuració → Aparença | Accessibilitat |
| Servidor intermediari (proxy) | Configuració de xarxa o del sistema | Accés a través del proxy de l'empresa |
| Galetes (*cookies*) i dades de llocs | Privadesa i seguretat | Sessions; esborrar-les per provar un inici de sessió |
| Memòria cau | Privadesa → Esborrar dades | Veure canvis del servidor; `Ctrl+Maj+R` recarrega sense cau |
| Certificats | Privadesa i seguretat → Certificats | Importar la CA pròpia, veure la cadena d'un lloc |
| Permisos de llocs | Icona del cadenat | Càmera, micròfon (videoconferència), notificacions |
| DNS segur (DoH) | Privadesa i seguretat | Pot saltar-se el DNS intern: cal desactivar-lo o definir-lo per política |
| Polítiques d'empresa | `about:policies` (Firefox), `chrome://policy` | Configuració centralitzada |

**Eines per a desenvolupadors (`F12`)**, imprescindibles per diagnosticar el servidor:

- **Xarxa**: cada petició amb el mètode, el codi d'estat, les capçaleres, la mida i el temps.
  Permet comprovar redireccions, la compressió, la memòria cau i la versió d'HTTP.
- **Seguretat**: protocol TLS, certificat i errors de contingut mixt.
- **Consola**: errors de JavaScript i de polítiques de seguretat (CSP).
- **Emmagatzematge**: galetes i dades locals del lloc.

## Autoavaluació

??? question "Com sap Apache quin lloc virtual ha de servir si tots comparteixen IP i port?"
    Per la capçalera `Host` de la petició HTTP (i, amb HTTPS, per l'extensió SNI del ClientHello).

??? question "Per què l'autenticació Basic sense HTTPS és insegura?"
    Perquè l'usuari i la contrasenya viatgen codificats en Base64, que no és xifratge: qualsevol que capturi el trànsit els pot llegir.

??? question "Quina diferència hi ha entre un 401 i un 403?"
    `401` vol dir que cal autenticar-se (o que les credencials no són vàlides); `403` vol dir que el servidor sap qui ets (o no cal saber-ho) però no et deixa accedir al recurs.

??? question "Què comprova un navegador d'un certificat?"
    Que estigui signat per una cadena fins a una CA de confiança, que el nom (SAN) coincideixi amb el domini, que no hagi caducat i que no estigui revocat.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 3.1 Descriu els fonaments i protocols en els quals es basa el funcionament d'un servidor web. | 1 |
| 3.2* Instal·la i configura servidors web (Apache a us1, Nginx a us2 i IIS a Windows Server). | 2 |
| 3.3 Amplia la funcionalitat del servidor mitjançant l'activació i configuració de mòduls. | 3 |
| 3.4* Crea i configura llocs web virtuals (un per alumne amb el domini propi). | 4 |
| 3.5 Configura els mecanismes d'autenticació i control d'accés del servidor. | 2 (IIS), 5 |
| 3.6* Obté i instal·la certificats digitals (CA pròpia i Let's Encrypt amb certbot). | 6 |
| 3.7 Estableix mecanismes per assegurar les comunicacions entre el client i el servidor. | 6 |
| 3.8* Realitza proves de monitoratge del servei (server-status, server-info i Zabbix). | 3, 7, 9 |
| 3.9* Analitza els registres del servei per a l'elaboració d'estadístiques i la resolució d'incidències (GoAccess i Matomo). | 8 |
| 3.10 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús del servei. | Informe de la pràctica (D) |
| 3.11* Interpreta documentació professional en llengua anglesa (criteri afegit). | Bibliografia; D |
