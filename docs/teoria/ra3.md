# 3. Instal·lació i administració de servidors web

> **RA3.** Administra servidors web aplicant criteris de configuració i assegurant el funcionament del servei.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    La teoria és genèrica; els exemples de configuració mostren Apache HTTP Server i Nginx perquè són els
    servidors lliures més estesos. La pràctica amb Apache, Nginx, IIS, certbot i el monitoratge és a la
    [guia del laboratori de l'RA3](../ra3-web.md).

## 3.1 Característiques generals d'un servidor web

### El web: clients, servidors i recursos

Un **servidor web** és un programa que escolta peticions **HTTP** i retorna **recursos**: fitxers (HTML, CSS,
imatges), o el resultat d'executar una aplicació. El client habitual és el navegador, però també ho són les
aplicacions mòbils, `curl`, els robots dels cercadors i altres servidors (API).

Cada recurs s'identifica amb una **URL**:

```text
https://www.example.com:443/docs/index.html?lang=ca#apartat-2
└─┬─┘   └──────┬──────┘ └┬┘ └──────┬──────┘ └──┬──┘ └────┬───┘
esquema      host       port     camí       consulta  fragment (no s'envia al servidor)
```

### El protocol HTTP

HTTP és un protocol **de petició i resposta**, **sense estat** (cada petició és independent; l'estat de sessió
es manté amb galetes o testimonis). Fonaments (criteri 3.1):

Una petició HTTP/1.1 i la seva resposta, en text:

```text
GET /index.html HTTP/1.1              HTTP/1.1 200 OK
Host: www.example.com                 Date: Mon, 14 Dec 2026 10:00:00 GMT
User-Agent: curl/8.18                 Content-Type: text/html; charset=utf-8
Accept: */*                           Content-Length: 1256
                                      Cache-Control: max-age=3600

                                      <!doctype html> ...
```

| Mètode | Ús | Té cos? |
| --- | --- | --- |
| `GET` | Obtenir un recurs | No |
| `HEAD` | Com GET però només capçaleres | No |
| `POST` | Enviar dades (formularis, API) | Sí |
| `PUT` / `PATCH` | Crear o substituir / modificar parcialment un recurs | Sí |
| `DELETE` | Esborrar un recurs | No |
| `OPTIONS` | Consultar què permet el servidor (CORS) | No |

| Família de codis | Significat | Exemples |
| --- | --- | --- |
| 1xx | Informació | `101 Switching Protocols` (WebSocket) |
| 2xx | Èxit | `200 OK`, `201 Created`, `204 No Content` |
| 3xx | Redirecció | `301 Moved Permanently`, `302 Found`, `304 Not Modified` |
| 4xx | Error del client | `400`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `429 Too Many Requests` |
| 5xx | Error del servidor | `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable` |

Capçaleres importants: `Host` (obligatòria a HTTP/1.1; permet els llocs virtuals), `Content-Type`,
`Cache-Control`, `Location` (redireccions), `Set-Cookie`/`Cookie`, `Authorization`, `Accept-Encoding`/`Content-Encoding`
(compressió gzip o Brotli).

### Versions d'HTTP

| Versió | Any | Novetats | Transport |
| --- | --- | --- | --- |
| HTTP/1.0 | 1996 | Una connexió per petició | TCP |
| HTTP/1.1 | 1997 (RFC 9112) | Connexions persistents, capçalera `Host`, transferència per trossos | TCP |
| HTTP/2 | 2015 (RFC 9113) | Binari, multiplexació de peticions en una connexió, compressió de capçaleres | TCP + TLS |
| HTTP/3 | 2022 (RFC 9114) | Multiplexació sense bloqueig de capçalera de línia, connexió més ràpida | QUIC (UDP) |

Ports per defecte: **80** per a HTTP i **443** per a HTTPS (TCP per a HTTP/1.1 i 2; UDP per a HTTP/3).

### Contingut estàtic i dinàmic

- **Estàtic**: el servidor envia un fitxer tal com és al disc. És molt ràpid i fàcil de posar en memòria cau.
- **Dinàmic**: el servidor genera la resposta executant codi. Formes d'integrar-ho:
  CGI (un procés per petició, obsolet); mòduls dins del servidor (`mod_php` d'Apache);
  **FastCGI** amb un gestor de processos (PHP-FPM); o **proxy invers** cap a un servidor d'aplicacions
  (Node.js, Gunicorn per a Python, Tomcat per a Java).

### Arquitectures i productes

| Servidor | Model de processament | Característiques |
| --- | --- | --- |
| **Apache HTTP Server** | Mòduls de multiprocessament (MPM): `prefork`, `worker`, `event` | Molt modular, configuració per directori amb `.htaccess` |
| **Nginx** | Esdeveniments asíncrons, pocs processos | Molt eficient amb moltes connexions; habitual com a proxy invers |
| **Microsoft IIS** | Integrat a Windows Server | Gestió gràfica i PowerShell, ASP.NET |
| **Caddy**, **LiteSpeed**, **Lighttpd** | Diversos | Caddy obté certificats automàticament; LiteSpeed és compatible amb `.htaccess` |

En arquitectures més grans, davant dels servidors web hi sol haver un **balancejador** o **proxy invers**
(HAProxy, Nginx, Traefik) i una **CDN** que serveix el contingut estàtic des d'ubicacions properes a l'usuari.

## 3.2 Configuració bàsica d'un servidor web

Tots els servidors web es configuren amb els mateixos conceptes, encara que la sintaxi canviï (criteri 3.2):

| Concepte | Apache | Nginx |
| --- | --- | --- |
| Fitxer principal | `/etc/apache2/apache2.conf` (Debian/Ubuntu), `/etc/httpd/conf/httpd.conf` (Red Hat) | `/etc/nginx/nginx.conf` |
| Ports d'escolta | `Listen 80` | `listen 80;` dins de `server` |
| Arrel de documents | `DocumentRoot /var/www/html` | `root /var/www/html;` |
| Document per defecte | `DirectoryIndex index.html` | `index index.html;` |
| Usuari del procés | `User www-data` | `user www-data;` |
| Registre d'accessos | `CustomLog ${APACHE_LOG_DIR}/access.log combined` | `access_log /var/log/nginx/access.log;` |
| Registre d'errors | `ErrorLog ${APACHE_LOG_DIR}/error.log` | `error_log /var/log/nginx/error.log;` |
| Pàgines d'error pròpies | `ErrorDocument 404 /404.html` | `error_page 404 /404.html;` |
| Tipus MIME | `/etc/mime.types` | `include mime.types;` |

Altres paràmetres que cal conèixer:

- **Connexions persistents**: `KeepAlive` i `KeepAliveTimeout` (Apache), `keepalive_timeout` (Nginx).
- **Límits**: nombre màxim de clients o de processos, mida màxima del cos de la petició
  (`LimitRequestBody`, `client_max_body_size`).
- **Llistat de directoris**: si no hi ha document per defecte, el servidor pot mostrar el contingut de la carpeta
  (`Options Indexes`, `autoindex on`). Per seguretat, s'ha de desactivar si no cal.
- **Informació del servidor**: amagar la versió exacta (`ServerTokens Prod`, `ServerSignature Off`, `server_tokens off`).

Bones pràctiques d'administració:

1. Validar la sintaxi abans d'aplicar canvis: `apachectl configtest` o `nginx -t`.
2. **Recarregar** (no reiniciar) per aplicar canvis sense tallar connexions: `systemctl reload apache2|nginx`.
3. Mantenir els fitxers del lloc amb permisos mínims: el servidor ha de poder llegir, però no escriure, excepte
   a les carpetes on l'aplicació ho necessiti.

## 3.3 Mòduls: instal·lació, configuració i utilització

Els servidors web s'amplien amb **mòduls** (criteri 3.3). A Apache és la seva característica principal; Nginx
els compila o carrega com a mòduls dinàmics.

| Funció | Mòdul Apache | Equivalent a Nginx |
| --- | --- | --- |
| HTTPS | `mod_ssl` | `ngx_http_ssl_module` (inclòs) |
| HTTP/2 | `mod_http2` | `http2 on;` |
| Reescriptura d'URL | `mod_rewrite` | `rewrite`, `return`, `try_files` |
| Proxy invers i balanceig | `mod_proxy`, `mod_proxy_http`, `mod_proxy_balancer` | `proxy_pass`, `upstream` |
| Autenticació bàsica | `mod_auth_basic`, `mod_authn_file` | `auth_basic` |
| Autenticació contra LDAP | `mod_authnz_ldap` | Mòduls externs o `auth_request` |
| Capçaleres | `mod_headers` | `add_header` |
| Compressió | `mod_deflate`, `mod_brotli` | `gzip`, mòdul Brotli |
| Memòria cau | `mod_cache` | `proxy_cache` |
| Estat del servidor | `mod_status` | `stub_status` |
| Execució de PHP | `mod_php` o `mod_proxy_fcgi` + PHP-FPM | `fastcgi_pass` + PHP-FPM |
| Directoris personals | `mod_userdir` | `location ~ ^/~(.+)` |
| Tallafoc d'aplicacions web | ModSecurity | ModSecurity, Coraza |

A Debian i Ubuntu, Apache organitza els mòduls en carpetes `mods-available` i `mods-enabled` i es gestionen amb
`a2enmod` i `a2dismod`; a la família Red Hat es carreguen amb directives `LoadModule` a `conf.modules.d`.
Per veure els mòduls carregats: `apachectl -M`; a Nginx, `nginx -V` mostra els compilats.

Principi general: **activar només els mòduls necessaris**. Cada mòdul afegeix funcionalitat, però també codi
que es pot atacar i memòria consumida.

## 3.4 Llocs web virtuals. Creació, configuració i utilització

Un **lloc virtual** (*virtual host*, a Nginx *server block*) permet que un mateix servidor allotgi diversos llocs
amb configuració pròpia (criteri 3.4). Tipus:

| Tipus | Com distingeix el lloc | Ús |
| --- | --- | --- |
| **Per nom** | Capçalera `Host` de la petició (i SNI a HTTPS) | El més habitual: molts dominis en una sola IP |
| **Per adreça IP** | Adreça de destinació | Servidors amb diverses IP; poc habitual avui |
| **Per port** | Port de destinació | Administració, proves o serveis interns |

<figure markdown="span">
  [![Tres noms arriben a la mateixa adreça i el servidor tria la carpeta segons la capçalera Host](../assets/images/web-llocs-virtuals.svg){ width="800" loading=lazy }](../assets/images/web-llocs-virtuals.svg)
  <figcaption>El nom que demana el navegador decideix quin web surt.</figcaption>
</figure>

El mecanisme **SNI** (*Server Name Indication*) fa que el client enviï el nom del lloc en començar la negociació
TLS. Així el servidor sap quin certificat ha de presentar abans de rebre la capçalera `Host`.

Exemple de dos llocs per nom:

=== "Apache"

    ```apache
    <VirtualHost *:80>
        ServerName www.example.com
        ServerAlias example.com
        DocumentRoot /var/www/example
        ErrorLog ${APACHE_LOG_DIR}/example-error.log
        CustomLog ${APACHE_LOG_DIR}/example-access.log combined
    </VirtualHost>

    <VirtualHost *:80>
        ServerName intranet.example.com
        DocumentRoot /var/www/intranet
    </VirtualHost>
    ```

=== "Nginx"

    ```nginx
    server {
        listen 80;
        server_name www.example.com example.com;
        root /var/www/example;
        access_log /var/log/nginx/example-access.log;
    }

    server {
        listen 80;
        server_name intranet.example.com;
        root /var/www/intranet;
    }
    ```

Coses a tenir en compte:

- Cada nom ha d'existir al **DNS** (o al fitxer `hosts` per a proves) i apuntar al servidor.
- Si la petició porta un `Host` que no coincideix amb cap lloc, respon el **lloc per defecte**: el primer
  carregat a Apache, o el marcat amb `default_server` a Nginx. És bona idea que aquest lloc no mostri res
  (per exemple, que respongui 444 o 404) per no exposar contingut a qui accedeix per IP.
- Separar els registres per lloc facilita l'anàlisi i les estadístiques.

## 3.5 Autenticació i control d'accés

Cal distingir dos conceptes (criteri 3.5):

- **Autenticació**: comprovar **qui** és l'usuari (usuari i contrasenya, certificat, testimoni).
- **Autorització** o control d'accés: decidir **què** pot fer o veure.

### Control d'accés per origen

Es permet o es denega segons l'adreça IP o la xarxa del client:

```apache
<Directory /var/www/intranet>
    Require ip 192.0.2.0/24
</Directory>
```

```nginx
location /admin/ {
    allow 192.0.2.0/24;
    deny  all;
}
```

### Autenticació HTTP

| Mètode | Funcionament | Seguretat |
| --- | --- | --- |
| **Basic** | Usuari i contrasenya codificats en Base64 a cada petició | Només acceptable amb HTTPS (Base64 no és xifrat) |
| **Digest** | Resum amb un valor aleatori del servidor | Millor que Basic sense TLS, però obsolet (MD5) |
| **Formulari i sessió** | L'aplicació valida i crea una galeta de sessió | Depèn de l'aplicació |
| **Certificat de client** (TLS mutu) | El client presenta un certificat signat per una CA de confiança | Molt fort; habitual entre serveis |
| **Federació** (OpenID Connect, SAML) | Un proveïdor d'identitat autentica i el lloc confia en ell | Inici de sessió únic, doble factor centralitzat |
| **Integrada de Windows** (Kerberos/NTLM) | Usa la sessió del domini | Habitual a IIS en intranets |

Exemple d'autenticació bàsica amb un fitxer d'usuaris (creat amb `htpasswd`, contrasenyes en bcrypt):

```apache
<Location /privat>
    AuthType Basic
    AuthName "Zona privada"
    AuthUserFile /etc/apache2/.htpasswd
    Require valid-user
</Location>
```

Les credencials poden venir d'un fitxer, d'una base de dades o d'un directori LDAP o Directori Actiu, cosa que
permet usar els mateixos usuaris de l'organització. Els fitxers `.htaccess` d'Apache permeten aplicar aquestes
directives per carpeta sense tocar la configuració principal, però alenteixen el servidor i escampen la
configuració; si no calen, es desactiven amb `AllowOverride None`.

## 3.6 Certificats. Servidors de certificats

### Per què calen

**HTTPS** és HTTP dins de **TLS**. TLS aporta tres garanties: **confidencialitat** (xifratge), **integritat**
(no es pot modificar el trànsit) i **autenticació del servidor** (el client comprova que parla amb qui diu ser).
Aquesta última depèn dels **certificats digitals X.509** (criteri 3.6).

### Què conté un certificat

- La **clau pública** del servidor (la privada es queda al servidor i no es comparteix mai).
- Els **noms** per als quals és vàlid, a l'extensió *Subject Alternative Name* (SAN). Pot incloure diversos noms
  o un comodí (`*.example.com`, vàlid per a un sol nivell).
- El **període de validesa**. Els certificats públics són cada cop més curts, per acord dels navegadors i les
  CA: màxim **200 dies** des del 15 de març de 2026, **100** des del 15 de març de 2027 i **47** des del 15 de març de 2029.
  Per això la renovació ha de ser **automàtica**.
- L'**emissor** i la seva **signatura**.

### Infraestructura de clau pública (PKI) i cadena de confiança

```text
CA arrel (al magatzem de confiança del sistema o del navegador)
   └── CA intermèdia (signada per l'arrel)
          └── Certificat del servidor www.example.com (signat per la intermèdia)
```

El servidor ha d'enviar el seu certificat **i les intermèdies** (la *cadena* o *fullchain*); el client ja té les
arrels. Si falta la intermèdia, alguns clients fallen.

Nivells de validació:

| Tipus | Què comprova la CA | Ús |
| --- | --- | --- |
| DV (domini) | Que el sol·licitant controla el domini | La gran majoria de llocs; és el que emet Let's Encrypt |
| OV (organització) | També l'existència de l'organització | Empreses |
| EV (validació ampliada) | Verificació exhaustiva | Els navegadors ja no el mostren de manera diferent |

### Obtenció d'un certificat

1. Generar una **clau privada** i una **sol·licitud de signatura** (CSR) amb els noms del lloc:
   `openssl req -new -newkey rsa:3072 -nodes -keyout lloc.key -out lloc.csr -subj "/CN=www.example.com"`
   (o una clau ECDSA, més curta i ràpida).
2. Enviar la CSR a una **autoritat de certificació** (CA), que comprova el control del domini i emet el certificat.
3. Instal·lar el certificat, la cadena i la clau al servidor web.

El protocol **ACME** (RFC 8555) automatitza els passos 1–3 i la renovació. Ho fan clients com **certbot**,
`acme.sh` o el mateix Caddy. La CA comprova el control del domini amb un repte:

| Repte | Com es demostra el control | Requisits |
| --- | --- | --- |
| HTTP-01 | Publicant un fitxer a `http://domini/.well-known/acme-challenge/` | Port 80 accessible des d'Internet |
| DNS-01 | Creant un registre `TXT` `_acme-challenge.domini` | Accés a l'API del DNS; permet comodins i servidors interns |
| TLS-ALPN-01 | Responent amb un certificat especial pel port 443 | Port 443 accessible |

### Servidors de certificats propis

Una organització pot tenir la seva **CA interna** per a serveis interns, VPN, certificats de client o correu.
Opcions: Serveis de Certificats del Directori Actiu (AD CS) a Windows Server, `step-ca`, EJBCA, o una CA
senzilla amb OpenSSL o `easy-rsa`. Perquè els equips confiïn en aquests certificats, cal distribuir el
certificat arrel de la CA (per exemple, amb directives de grup). Els **certificats autosignats** només serveixen
per a proves: el navegador no els pot verificar i acostuma l'usuari a acceptar avisos.

Revocació: si una clau privada es compromet, el certificat s'ha de **revocar**. Els clients ho poden comprovar
amb llistes (CRL) o en línia (OCSP), tot i que la tendència és usar certificats tan curts que la revocació
sigui poc necessària.

## 3.7 Navegadors web. Paràmetres d'aparença i ús

El navegador és el client principal del servei. Per a l'administrador és també una **eina de diagnòstic**.

Paràmetres d'ús i d'aparença que cal saber configurar o explicar als usuaris:

- **Pàgina d'inici, motor de cerca, idioma preferit** (envia la capçalera `Accept-Language`, que el servidor pot
  fer servir per triar l'idioma).
- **Proxy**: manual, automàtic per fitxer PAC o detecció WPAD.
- **Certificats**: magatzem de CA de confiança, importació d'una CA interna, certificats de client.
- **Privadesa**: galetes de tercers, bloqueig de seguiment, esborrat de dades, navegació privada.
- **DNS segur** (DoH) i mode **només HTTPS**.
- **Accessibilitat**: mida del text, zoom, contrast, lector de pantalla.
- **Gestió centralitzada**: en una empresa, aquests paràmetres es fixen amb polítiques (directives de grup per a
  Edge i Chrome, `policies.json` per a Firefox).

**Eines de desenvolupador** (F12), molt útils per verificar el servidor:

| Pestanya | Què permet comprovar |
| --- | --- |
| Xarxa | Codis d'estat, capçaleres de petició i resposta, versió d'HTTP, redireccions, mides, temps |
| Seguretat | Versió de TLS, xifratge negociat, certificat i cadena |
| Emmagatzematge | Galetes (atributs `Secure`, `HttpOnly`, `SameSite`) i memòria cau |
| Consola | Errors de contingut mixt (recursos HTTP dins d'una pàgina HTTPS), CSP |

Des de la línia d'ordres, `curl -I https://www.example.com` mostra les capçaleres i `curl -v` la negociació TLS.

## Complements (criteris sense contingut orientatiu específic)

### Assegurar les comunicacions entre el client i el servidor

El criteri 3.7 demana establir mecanismes per assegurar les comunicacions. Un cop instal·lat el certificat:

| Mesura | Configuració típica |
| --- | --- |
| Redirigir HTTP a HTTPS | Lloc del port 80 que respon `301` cap a `https://` |
| Només versions segures de TLS | TLS 1.2 i 1.3; desactivar SSLv3, TLS 1.0 i 1.1 |
| Xifratges moderns | AEAD (AES-GCM, ChaCha20-Poly1305) amb secret perfecte cap endavant (ECDHE) |
| HSTS | Capçalera `Strict-Transport-Security: max-age=31536000` perquè el navegador no torni a usar HTTP |
| Capçaleres de seguretat | `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy` |
| Galetes | Atributs `Secure`, `HttpOnly` i `SameSite` |
| Grapat OCSP | El servidor adjunta l'estat del certificat, si la CA encara ofereix OCSP (Let's Encrypt el va retirar el 2025) |

Per triar la configuració hi ha generadors de referència, com el de Mozilla, i analitzadors externs que puntuen
el servidor. La seguretat de les aplicacions web (injeccions, sessions) es treballa al mòdul C037.

### Monitoratge del servei

El criteri 3.8 demana fer proves de monitoratge. Nivells:

- **Disponibilitat**: comprovar periòdicament que el lloc respon `200` i que el certificat no està a punt de caducar
  (Zabbix, Nagios/Icinga, Uptime Kuma, Prometheus amb *blackbox exporter*).
- **Estat intern**: connexions actives, peticions per segon, processos ocupats (`mod_status`, `stub_status`).
- **Rendiment**: temps de resposta i proves de càrrega (`ab`, `wrk`, `k6`).
- **Recursos del sistema**: CPU, memòria, disc i xarxa del servidor.

Un bon monitoratge genera **alertes** (correu, missatgeria) quan es supera un llindar, i guarda l'historial per
veure tendències.

### Registres i estadístiques

El criteri 3.9 demana analitzar els registres per a estadístiques i resolució d'incidències. Una línia del format
*combined*:

```text
203.0.113.9 - - [14/Dec/2026:10:00:00 +0100] "GET /index.html HTTP/2.0" 200 1256 "https://www.example.com/" "Mozilla/5.0 ..."
   client        data i hora                   petició                 codi mida   referent                  agent d'usuari
```

- **Diagnòstic**: buscar errors 4xx i 5xx, IP amb moltes peticions, rutes inexistents que es proven
  (`grep`, `awk`, `journalctl`), i llegir el registre d'errors del servidor.
- **Estadístiques**: analitzadors de registres com **GoAccess** (informe en temps real al terminal o en HTML) o
  plataformes d'analítica web com **Matomo**, que respecten la privadesa si es configuren bé.
- **Rotació**: els registres es comprimeixen i s'esborren periòdicament (`logrotate`) per no omplir el disc.
- **Protecció de dades**: les adreces IP són dades personals; s'ha de limitar el temps de conservació o
  anonimitzar-les.

### Documentació del servei

El criteri 3.10 demana documentar la instal·lació, la configuració i recomanacions d'ús: llocs i noms servits,
mòduls actius, certificats i la seva renovació, control d'accés, ubicació dels registres, monitoratge configurat
i procediment de recuperació.

## Aprofundiment

### Què passa quan s'obre una pàgina HTTPS

```text
 Client                                                        Servidor
   │ TCP: SYN ─────────────────────────────────────────────────▶ │
   │ ◀───────────────────────────────────────────────── SYN-ACK  │
   │ ACK + ClientHello (versions, xifratges, SNI, ALPN, clau) ──▶ │
   │ ◀─── ServerHello (clau) + {certificat, signatura, Finished}  │
   │ {Finished} + petició HTTP xifrada ─────────────────────────▶ │
   │ ◀──────────────────────────────────────── resposta xifrada  │
```

<figure markdown="span">
  [![El navegador i el servidor pacten claus, es comprova el certificat i tot passa a anar xifrat](../assets/images/https-tls.svg){ width="800" loading=lazy }](../assets/images/https-tls.svg)
  <figcaption>El certificat es comprova abans d'enviar cap contrasenya.</figcaption>
</figure>

Amb **TLS 1.3** n'hi ha prou amb **una** anada i tornada abans d'enviar la petició (amb TLS 1.2 en calien dues). Entre claus, el que ja va xifrat:
a TLS 1.3 també el certificat. El que un observador encara veu és l'adreça IP i l'**SNI**, és a dir, el nom del lloc.

- **SNI** diu quin lloc es demana, i el servidor tria el certificat.
- **ALPN** negocia la versió d'HTTP (`h2` o `http/1.1`).
- Les claus de sessió són **efímeres**: si algú roba la clau privada demà, no pot desxifrar el trànsit gravat avui.

`curl -v` ho mostra tot (sortida real, retallada):

```text
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / X25519MLKEM768 / RSASSA-PSS
* ALPN: server accepted h2
*   subject: CN=www.example.com
*   expire date: Mar 29 15:24:12 2027 GMT
*   issuer: CN=Exemple Intermedia CA
< HTTP/2 200
< strict-transport-security: max-age=31536000
```

`X25519MLKEM768` és l'intercanvi de claus **híbrid**: combina una corba el·líptica amb ML-KEM, resistent als ordinadors quàntics. Protegeix
del trànsit que algú gravi avui per desxifrar-lo d'aquí a uns anys. A Ubuntu 26.04 (OpenSSL 3.5) surt sense configurar res.

### La cadena de certificats, quan falla

Un mateix servidor amb dues configuracions: una envia `fullchain.pem` (certificat + intermèdia) i l'altra, només el certificat.

```text
$ openssl s_client -connect www.example.com:443 -servername www.example.com </dev/null
Certificate chain
 0 s:CN=www.example.com            i:CN=Exemple Intermedia CA
 1 s:CN=Exemple Intermedia CA      i:CN=Exemple Root CA
Verify return code: 0 (ok)
```

Sense la intermèdia, el client no pot enllaçar el certificat amb una arrel que conegui:

```text
curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)
```

**El mateix missatge** surt si falta la intermèdia o si el client no confia en l'arrel. Per distingir-ho es mira la cadena que envia el servidor: si
només hi ha l'element 0, és culpa del servidor.

| Missatge del navegador o de `curl` | Causa |
| --- | --- |
| *unable to get local issuer certificate* | Falta la intermèdia o CA no instal·lada |
| *no alternative certificate subject name matches* | El nom demanat no és al SAN |
| *certificate has expired* | Caducat, o rellotge del client malament |
| *self-signed certificate* | Certificat autosignat |

### Redirecció i lloc per defecte

```nginx
server { listen 80 default_server;  return 444; }          # peticions per IP o amb un nom desconegut
server { listen 80;  server_name www.example.com example.com;
         return 301 https://www.example.com$request_uri; }  # conserva el camí i la consulta
```

```text
$ curl -I 'http://www.example.com/docs?x=1'
HTTP/1.1 301 Moved Permanently
Location: https://www.example.com/docs?x=1
$ curl http://192.0.2.80/
curl: (52) Empty reply from server
```

`301` és permanent i els navegadors **el recorden**: mentre es fan proves, millor `302`. El codi 444 és propi de Nginx i vol dir «tanca sense
contestar».

### Proxy invers

El servidor web rep les peticions i les passa a una aplicació interna:

```nginx
location /app/ {
    proxy_pass http://127.0.0.1:3000/;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

Sense `X-Forwarded-For`, l'aplicació registra **totes** les visites com a `127.0.0.1`. Sense `X-Forwarded-Proto`, creu que l'han visitada
per HTTP i pot fer un bucle de redireccions. Un `502 Bad Gateway` vol dir que el proxy funciona i l'aplicació no respon; un `504`, que
ha trigat massa.

### Memòria cau del navegador

| Capçalera | Efecte |
| --- | --- |
| `Cache-Control: max-age=31536000, immutable` | Un any sense preguntar: per a fitxers amb la versió al nom (`app.4f2a.css`) |
| `Cache-Control: no-cache` | Es pot guardar, però s'ha de revalidar sempre |
| `Cache-Control: no-store` | No es guarda mai: dades privades |
| `ETag` / `Last-Modified` | Permeten revalidar: si no ha canviat, `304` sense cos |

### Dimensionar els processos

A Apache, cada petició simultània ocupa un treballador. Amb `prefork` i `mod_php`, un procés pot ocupar uns 40 MB. Si el servidor té 4 GB i se'n
reserven 1,5 per al sistema i la base de dades: 2500 / 40 ≈ **62 processos** (`MaxRequestWorkers 60`). Posar-ne més no el fa més ràpid: quan la memòria
s'acaba, el servidor fa servir l'espai d'intercanvi i s'alenteix del tot. Els models per esdeveniments (`event`, Nginx) no lliguen un procés a cada
connexió i n'admeten moltes més.

### Mètode de diagnòstic

| Símptoma | Prova | Causa probable |
| --- | --- | --- |
| No connecta | `ss -ltnp`, tallafoc, `curl -v` des del mateix servidor | Servei aturat, port o tallafoc |
| Surt un altre lloc | `curl -H 'Host: …'`, `apachectl -S` o `nginx -T` | `server_name` mal escrit o lloc no activat |
| `403` | Registre d'errors, `namei -l ruta` | Permisos en algun directori del camí, o SELinux |
| `404` d'un fitxer que hi és | `DocumentRoot` efectiu | Arrel equivocada o majúscules |
| `500` | Registre de l'aplicació o de PHP | Error del codi o `.htaccess` incorrecte |
| Lent només a estones | Estat del servidor, `%{time_total}` de `curl` | Treballadors esgotats o base de dades |

## Exercicis resolts

??? example "1. Llegir un registre"
    ```text
    203.0.113.9 - - [14/Dec/2026:10:02:11 +0100] "GET /wp-login.php HTTP/1.1" 404 196 "-" "python-requests/2.32"
    203.0.113.9 - - [14/Dec/2026:10:02:11 +0100] "GET /.env HTTP/1.1" 404 196 "-" "python-requests/2.32"
    ```

    Un robot busca fitxers vulnerables: moltes rutes habituals, el mateix segon i un agent que no és un navegador. Els `404` diuen que no ha trobat
    res. Si algun fos `200`, caldria mirar què s'ha servit. Rànquing d'adreces: `awk '$9==404{print $1}' access.log | sort | uniq -c | sort -rn`.

??? example "2. Quin repte ACME?"
    a) `www.example.com`, públic. b) `*.example.com`. c) `erp.intern.example.com`, sense accés des d'Internet.

    a) HTTP-01, el més senzill. b) DNS-01, l'únic que admet comodins. c) DNS-01: la CA consulta el DNS públic i no necessita arribar al servidor.

??? example "3. Calendari de renovació"
    Amb certificats de 47 dies, quantes renovacions l'any té un servidor si es renoven quan queda un terç de vida?

    Es renoven cada 31 dies aproximadament: unes **12 l'any**. Amb 40 certificats són 470 renovacions, impossibles de fer a mà. Cal automatitzar-les **i**
    vigilar des de fora la data de caducitat, perquè la renovació pot fallar en silenci o no recarregar el servidor.

## Glossari

| Terme | Definició breu |
| --- | --- |
| URL | Adreça d'un recurs web |
| Lloc virtual | Configuració que permet servir diversos llocs des d'un mateix servidor |
| SNI | Extensió TLS que indica el nom del lloc demanat |
| Proxy invers | Servidor que rep les peticions i les passa a servidors interns |
| CSR | Sol·licitud de signatura d'un certificat |
| CA | Autoritat de certificació |
| ACME | Protocol d'emissió automàtica de certificats |
| HSTS | Política que obliga el navegador a usar HTTPS |

## Autoavaluació

??? question "1. Per què dos llocs amb noms diferents poden compartir la mateixa adreça IP i el mateix port?"
    Perquè el servidor els distingeix per la capçalera `Host` de la petició (i, a HTTPS, per l'SNI).

??? question "2. Un lloc amb autenticació Basic funciona per HTTP. Quin problema té?"
    Les credencials viatgen codificades en Base64, que no és xifratge: qualsevol que capturi el trànsit les llegeix.

??? question "3. El navegador d'alguns usuaris diu que el certificat no és de confiança, però el d'altres no. Causa probable?"
    El servidor no envia el certificat intermedi de la cadena; alguns navegadors el tenen en memòria i d'altres no.

??? question "4. Quin repte ACME faríeu servir per obtenir un certificat comodí o per a un servidor intern sense accés des d'Internet?"
    DNS-01, perquè només cal crear un registre TXT al DNS públic del domini.

??? question "5. Quina diferència hi ha entre recarregar i reiniciar el servidor web?"
    Recarregar aplica la configuració nova sense tallar les connexions en curs; reiniciar atura i torna a arrencar el servei.

??? question "6. Quins codis buscaríeu als registres per detectar un problema de l'aplicació i no del client?"
    Els 5xx, especialment 500, 502 i 503.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 3.1 Descriu els fonaments i protocols en els quals es basa el funcionament d'un servidor web | 3.1 |
| 3.2 Instal·la i configura servidors web | 3.2 (teoria); laboratori |
| 3.3 Amplia la funcionalitat del servidor mitjançant l'activació i configuració de mòduls | 3.3 |
| 3.4 Crea i configura llocs web virtuals | 3.4 |
| 3.5 Configura els mecanismes d'autenticació i control d'accés del servidor | 3.5 |
| 3.6 Obté i instal·la certificats digitals | 3.6 |
| 3.7 Estableix mecanismes per assegurar les comunicacions entre el client i el servidor | Complements |
| 3.8 Realitza proves de monitoratge del servei | Complements |
| 3.9 Analitza els registres del servei per a l'elaboració d'estadístiques i la resolució d'incidències | Complements |
| 3.10 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús del servei | Complements; 3.7 (ús del navegador) |

## Per saber-ne més

- RFC 9110 (semàntica HTTP), RFC 9112–9114 (HTTP/1.1, 2 i 3), RFC 8446 (TLS 1.3), RFC 8555 (ACME).
- [MDN Web Docs: HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP).
- [Documentació d'Apache HTTP Server](https://httpd.apache.org/docs/current/) i [documentació de Nginx](https://nginx.org/en/docs/).
- [Generador de configuració TLS de Mozilla](https://ssl-config.mozilla.org/).
