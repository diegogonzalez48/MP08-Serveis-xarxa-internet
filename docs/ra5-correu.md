# RA5 · Servidors de correu electrònic

> **RA5.** Administra servidors de correu electrònic, aplicant criteris de configuració i garantint la seguretat del servei.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra5.md).

!!! abstract "A5 · Servei de correu electrònic amb Zentyal (12 h)"
    - **Pt5.1** Zentyal 8.1 a la zona taronja d'IPFire: mòduls de DNS, controlador de domini, Jabber, correu, filtre de correu, SOGo, xarxa, tallafoc i antivirus.
    - **Pt5.2** Zona del grup al DNS del professorat (`A`, `MX`, `TXT`, `CNAME`) i reexpedició del DNS de Zentyal.
    - **Pt5.3** Un compte per membre amb bústia d'1 GB i Jabber; accés per SOGo i per Thunderbird (IMAPS i SMTP autenticat).
    - **Pt5.4** Correu signat i xifrat entre grups; cua de sortida i capçaleres completes.
    - **Pt5.5** Alertes per correu: notificacions de Proxmox cap a la bústia del grup.
    - **Demostració** Microsoft 365 i Exchange Online amb el tenant del centre.

!!! info "Per què s'explica Postfix i Dovecot si es fa servir Zentyal?"
    Zentyal configura Postfix i Dovecot per tu des d'una interfície web. Els apartats 3 i 4 expliquen
    què hi ha a sota, i serveixen per entendre els errors, llegir els registres i fer el mateix
    sense Zentyal. L'apartat 10 explica Zentyal.

## 1. Arquitectura i protocols

```text
 Anna (Thunderbird)                                                   Pere (Thunderbird)
      │ MUA                                                                ▲ MUA
      │ SMTP 587 (submission, autenticat, TLS)                             │ IMAP 993 / POP3 995
      ▼                                                                    │
 ┌──────────┐   SMTP 25 (consulta MX al DNS)   ┌──────────┐  LMTP   ┌──────────┐
 │ MTA      │ ───────────────────────────────► │ MTA      │ ──────► │ MDA /    │
 │ Postfix  │                                  │ Postfix  │         │ Dovecot  │  bústies
 │ asix2.lan│                                  │ altre.cat│         │ (Maildir)│
 └──────────┘                                  └──────────┘         └──────────┘
```

| Component | Funció | Exemples |
| --- | --- | --- |
| **MUA** (*Mail User Agent*) | Client: redacta, envia i llegeix | Thunderbird, Outlook, Roundcube (web), `neomutt` |
| **MSA** (*Submission Agent*) | Rep el correu dels usuaris autenticats | Postfix al port 587 |
| **MTA** (*Transfer Agent*) | Encamina el correu entre servidors | Postfix, Exim, Microsoft Exchange |
| **MDA** (*Delivery Agent*) | Desa el missatge a la bústia | Dovecot LDA/LMTP, `procmail` |
| **MRA** / servidor d'accés | Permet als clients llegir la bústia | Dovecot (IMAP, POP3) |

### Protocols

| Protocol | Port | Funció |
| --- | --- | --- |
| **SMTP** | 25 | Transferència entre servidors (MTA ↔ MTA) |
| **Submission** | 587 (STARTTLS) · 465 (TLS implícit) | Enviament des del client, **amb autenticació** |
| **POP3** | 110 · **995** (TLS) | Descarrega els missatges al client (normalment els esborra del servidor) |
| **IMAP** | 143 · **993** (TLS) | Treballa sobre el servidor: carpetes, estat, diversos dispositius sincronitzats |
| **LMTP** | socket local | Lliurament del MTA al MDA |

### Diàleg SMTP

```text
S: 220 us2.asix2.lan ESMTP Postfix
C: EHLO client.asix2.lan
S: 250-us2.asix2.lan
S: 250-STARTTLS
S: 250 AUTH PLAIN LOGIN
C: MAIL FROM:<anna@asix2.lan>
S: 250 2.1.0 Ok
C: RCPT TO:<pere@asix2.lan>
S: 250 2.1.5 Ok
C: DATA
S: 354 End data with <CR><LF>.<CR><LF>
C: Subject: Prova
C:
C: Hola Pere!
C: .
S: 250 2.0.0 Ok: queued as 4F2A1C0
C: QUIT
```

Cal distingir el **sobre** (`MAIL FROM`, `RCPT TO`, el que fan servir els servidors per encaminar)
de les **capçaleres** (`From:`, `To:`, el que veu l'usuari). El format del missatge és
**RFC 5322** i els adjunts es codifiquen amb **MIME** (Base64).

### Paper del DNS

- El servidor emissor busca el registre **MX** del domini de destinació (vegeu [RA1](ra1-dns.md)).
- **PTR** (resolució inversa) coherent amb el nom del servidor: molts servidors rebutgen correu sense PTR.
- Registres **TXT** per a SPF, DKIM i DMARC (apartat 6).

## 2. Comptes, àlies i bústies

- **Usuaris del sistema**: cada compte Linux té una bústia. Senzill, adequat per al laboratori.
- **Usuaris virtuals**: comptes definits en fitxer, BD o LDAP, sense compte de sistema. És el que
  fan els servidors amb molts dominis.
- **Àlies**: un nom que redirigeix a una o més bústies (`info@` → `anna`, `pere`). Una llista
  simple és un àlies amb diversos destinataris.

Formats de bústia:

| Format | Descripció |
| --- | --- |
| **mbox** | Tots els missatges en un sol fitxer. Risc de corrupció, bloquejos |
| **Maildir** | Un fitxer per missatge, carpetes `new/`, `cur/`, `tmp/`. Recomanat |

## 3. Instal·lació del MTA: Postfix

=== "Ubuntu 26.04"

    ```bash
    sudo apt install postfix mailutils
    # Assistent: "Internet Site", nom de correu: asix2.lan
    sudo dpkg-reconfigure postfix          # per repetir l'assistent
    sudo ufw allow 25,587/tcp
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo dnf install postfix s-nail
    sudo systemctl enable --now postfix
    sudo firewall-cmd --permanent --add-service={smtp,smtp-submission} && sudo firewall-cmd --reload
    ```

    A AlmaLinux 10 `sendmail` ja no hi és: Postfix és el MTA de referència.

```ini title="/etc/postfix/main.cf (fragment)"
myhostname = us2.asix2.lan
mydomain = asix2.lan
myorigin = $mydomain
inet_interfaces = all
inet_protocols = ipv4
mydestination = $myhostname, $mydomain, localhost.$mydomain, localhost
mynetworks = 127.0.0.0/8
home_mailbox = Maildir/

# Lliurament a Dovecot per LMTP (quan Dovecot estigui configurat)
mailbox_transport = lmtp:unix:private/dovecot-lmtp

# Mida i quota
# 25 MB per missatge; 1 GB per bústia (només mbox: amb Maildir, la quota és a Dovecot)
message_size_limit = 26214400
mailbox_size_limit = 1073741824

# Àlies
alias_maps = hash:/etc/aliases
alias_database = hash:/etc/aliases
```

!!! warning "Els comentaris, en una línia a part"
    A `main.cf`, un `#` al final d'una línia **no és un comentari**: forma part del valor. Amb
    `message_size_limit = 26214400   # 25 MB`, Postfix no arrenca i diu *bad numerical configuration*.

!!! danger "Mai un *open relay*"
    `mynetworks` ha de contenir només el mateix servidor. Si hi poses tota la xarxa, o
    `0.0.0.0/0`, qualsevol pot enviar correu a través teu i acabaràs a les llistes negres. Els
    usuaris han d'enviar **autenticats** pel port 587.

### Comptes i àlies

```bash
sudo useradd -m -s /bin/bash anna && sudo passwd anna
sudo useradd -m -s /bin/bash pere && sudo passwd pere
```

```text title="/etc/aliases"
postmaster: root
root:       anna
info:       anna, pere
suport:     pere
```

```bash
sudo newaliases
sudo systemctl reload postfix
echo "Prova" | mail -s "Hola" pere@asix2.lan
ls ~pere/Maildir/new/
```

## 4. Servidor IMAP/POP3: Dovecot

=== "Ubuntu 26.04 · Dovecot 2.4"

    ```bash
    sudo apt install dovecot-imapd dovecot-pop3d dovecot-lmtpd
    dovecot --version
    sudo ufw allow 993,995/tcp
    ```

    Dovecot 2.4 té una **sintaxi nova** que no accepta la configuració 2.3. Paràmetres principals
    (repartits a `/etc/dovecot/conf.d/`):

    ```text
    dovecot_config_version = 2.4.0
    dovecot_storage_version = 2.4.0

    protocols = imap pop3 lmtp

    # 10-mail.conf
    mail_driver = maildir
    mail_path = ~/Maildir
    # Ubuntu ve amb la safata d'entrada a /var/mail: cal canviar-la també
    mail_inbox_path = ~/Maildir

    # 10-ssl.conf
    ssl = required
    ssl_server_cert_file = /etc/ssl/certs/correu.crt
    ssl_server_key_file  = /etc/ssl/private/correu.key

    # 10-auth.conf
    auth_mechanisms = plain login
    auth_allow_cleartext = no
    # Postfix lliura a pere@asix2.lan, però el compte de Linux es diu pere
    auth_username_format = %{user | username | lower}

    # 10-master.conf: autenticació SMTP per a Postfix i socket LMTP
    service auth {
      unix_listener /var/spool/postfix/private/auth {
        mode = 0660
        user = postfix
        group = postfix
      }
    }
    service lmtp {
      unix_listener /var/spool/postfix/private/dovecot-lmtp {
        mode = 0600
        user = postfix
        group = postfix
      }
    }
    ```

=== "AlmaLinux 10 (ampliació) · Dovecot 2.3"

    ```bash
    sudo dnf install dovecot
    dovecot --version
    sudo systemctl enable --now dovecot
    sudo firewall-cmd --permanent --add-service={imaps,pop3s} && sudo firewall-cmd --reload
    ```

    Si la versió és 2.3, la sintaxi és la clàssica:

    ```text
    protocols = imap pop3 lmtp
    mail_location = maildir:~/Maildir
    ssl = required
    ssl_cert = </etc/pki/tls/certs/correu.crt
    ssl_key  = </etc/pki/tls/private/correu.key
    disable_plaintext_auth = yes
    auth_mechanisms = plain login
    # i els mateixos blocs service auth / service lmtp
    ```

!!! warning "Apunts antics"
    Molts tutorials són de Dovecot 2.3. Equivalències a la 2.4: `mail_location` → `mail_driver` +
    `mail_path`; `ssl_cert = <fitxer` → `ssl_server_cert_file`; `disable_plaintext_auth` →
    `auth_allow_cleartext`. Comprova la configuració efectiva amb `doveconf -n`.

**Quotes** (per exemple, 1 GB per bústia): s'activen amb el connector `quota` de Dovecot i un
límit per usuari; Dovecot respon amb un error si se supera.

### Autenticació SMTP i port 587

```ini title="/etc/postfix/main.cf (afegir)"
smtpd_sasl_type = dovecot
smtpd_sasl_path = private/auth
smtpd_sasl_auth_enable = yes

smtpd_tls_cert_file = /etc/ssl/certs/correu.crt
smtpd_tls_key_file  = /etc/ssl/private/correu.key
# STARTTLS opcional al 25 (entre servidors), però mai una contrasenya sense xifrar
smtpd_tls_security_level = may
smtp_tls_security_level  = may
smtpd_tls_auth_only = yes
smtpd_tls_protocols = >=TLSv1.2
smtpd_tls_mandatory_protocols = >=TLSv1.2

smtpd_relay_restrictions = permit_mynetworks, permit_sasl_authenticated, defer_unauth_destination
```

```text title="/etc/postfix/master.cf (descomenta)"
submission inet n       -       y       -       -       smtpd
  -o syslog_name=postfix/submission
  -o smtpd_tls_security_level=encrypt
  -o smtpd_sasl_auth_enable=yes
  -o smtpd_client_restrictions=permit_sasl_authenticated,reject
```

```bash
sudo postfix check && sudo systemctl restart postfix dovecot
```

## 5. Clients de correu

**Thunderbird** (configuració manual):

| Camp | Valor |
| --- | --- |
| Servidor entrant | IMAP `us2.asix2.lan`, port 993, SSL/TLS, contrasenya normal |
| Servidor sortint | SMTP `us2.asix2.lan`, port 587, STARTTLS, contrasenya normal |
| Usuari | `anna` (o `anna@asix2.lan` amb usuaris virtuals) |

Altres clients: **Roundcube** (correu web amb PHP sobre Apache/Nginx), `neomutt` (text), Outlook,
apps mòbils. Amb POP3, configura si els missatges s'han de mantenir al servidor.

## 6. Impedir usos indeguts

| Mesura | Què fa |
| --- | --- |
| No ser *open relay* | Només reexpedeix correu d'usuaris autenticats (`smtpd_relay_restrictions`) |
| Restriccions SMTP | Rebutja clients sense PTR, HELO invàlids, remitents de dominis inexistents |
| Llistes negres (DNSBL) | `reject_rbl_client zen.spamhaus.org` |
| **SPF** (TXT) | Publica quins servidors poden enviar correu del domini: `v=spf1 mx -all` |
| **DKIM** | Signa els missatges amb una clau privada; la pública és al DNS (`selector._domainkey`). `opendkim` o `rspamd` |
| **DMARC** (TXT `_dmarc`) | Política si fallen SPF/DKIM: `v=DMARC1; p=quarantine; np=reject; rua=mailto:dmarc@asix2.lan`. `np` (RFC 9989, maig de 2026) val per als subdominis que no existeixen; `pct` ja no hi és |
| Antispam | **Rspamd** o SpamAssassin: puntuació per regles, bayesià, reputació |
| Antivirus | ClamAV integrat amb el filtre |
| Límits | Mida de missatge, destinataris per missatge, missatges per minut |

```ini title="/etc/postfix/main.cf (restriccions de recepció)"
smtpd_helo_required = yes
smtpd_recipient_restrictions =
    permit_mynetworks,
    permit_sasl_authenticated,
    reject_unauth_destination,
    reject_unknown_sender_domain,
    reject_invalid_helo_hostname,
    reject_rbl_client zen.spamhaus.org
```

!!! tip "Practica-ho: vuit missatges"
    Material opcional. Al [lab 1 de Correu segur](https://diegogonzalez48.github.io/Correu-Segur/labs/lab1/) avalues SPF, DKIM i DMARC de vuit missatges, sense enviar res. N'hi ha un de legítim que cau i una estafa que ho passa tot.

## 7. Correu segur: signatura i xifratge

TLS protegeix el missatge **en trànsit entre dos punts**, però als servidors es desa en clar. Per
protegir-lo **d'extrem a extrem** s'utilitza:

| | **S/MIME** | **OpenPGP** |
| --- | --- | --- |
| Confiança | Certificats X.509 emesos per una CA | Xarxa de confiança / verificació manual d'empremtes |
| Ús | Empreses, administració | Comunitats tècniques, periodisme |
| Thunderbird | Configuració del compte → Xifratge d'extrem a extrem → S/MIME | Integrat (sense extensions) |

- **Signatura digital**: el remitent signa amb la seva **clau privada**; el destinatari verifica
  amb la **clau pública** del remitent. Garanteix **autenticitat, integritat i no repudi**.
- **Xifratge**: el remitent xifra amb la **clau pública del destinatari**; només la seva clau
  privada el pot desxifrar. Garanteix **confidencialitat**.
- Per enviar un missatge xifrat cal tenir abans la clau pública o el certificat del destinatari
  (normalment, rebent-ne primer un missatge signat).

## 8. Servei segur

- Ports amb TLS: **993** (IMAPS), **995** (POP3S), **587** amb STARTTLS obligatori o **465**.
- `ssl = required` i `auth_allow_cleartext = no` a Dovecot: cap contrasenya sense xifrar.
- Certificats d'una CA de confiança (Let's Encrypt amb `certbot certonly`) i renovació automàtica.
- **MTA-STS** i **DANE** per forçar TLS entre servidors (avançat).
- **Fail2ban** per bloquejar IP amb molts intents fallits.
- Còpies de seguretat de les bústies (`/home/*/Maildir`).

## 9. Verificació i resolució de problemes

```bash
ss -tlpn | grep -E ':(25|587|993|995)'
sudo postqueue -p                    # cua de missatges (o mailq)
sudo postqueue -f                    # força l'enviament de la cua
sudo postsuper -d ALL deferred       # esborra els missatges ajornats
sudo postconf -n                     # configuració de Postfix no predeterminada
doveconf -n                          # configuració de Dovecot
sudo journalctl -u postfix -f        # (o /var/log/mail.log a Ubuntu, /var/log/maillog a AlmaLinux)
sudo doveadm user anna && sudo doveadm mailbox list -u anna

swaks --to pere@asix2.lan --from anna@asix2.lan --server us2.asix2.lan \
      --port 587 --tls --auth-user anna            # prova completa d'enviament autenticat
openssl s_client -connect us2.asix2.lan:993 -quiet # prova IMAPS
openssl s_client -starttls smtp -connect us2.asix2.lan:587
```

Les **capçaleres completes** d'un missatge (`Received:`, `Authentication-Results:`, `DKIM-Signature:`)
mostren per quins servidors ha passat i si ha superat SPF, DKIM i DMARC. A Thunderbird:
*Visualitza → Codi font del missatge*.

## 10. Zentyal 8.1

**Zentyal** és un servidor per a pimes basat en Ubuntu Server 24.04 que s'administra per web
(`https://servidor:8443`). Cada funció és un **mòdul** que configura programari lliure:

| Mòdul de Zentyal | Programari | Què hi fas a la pràctica |
| --- | --- | --- |
| Correu | Postfix (SMTP) i Dovecot (IMAP/POP3) | Domini virtual de correu, bústies, àlies, quotes |
| Webmail | SOGo | Correu, calendari i contactes al navegador |
| Filtre de correu | amavisd-new + SpamAssassin | Antispam, llistes grises, política d'adjunts |
| Antivirus | ClamAV | Anàlisi dels missatges |
| Controlador de domini | Samba | Usuaris i grups compartits per tots els serveis |
| Jabber | ejabberd | Missatgeria instantània amb els mateixos usuaris ([RA6](ra6-missatgeria.md)) |
| DNS, xarxa, tallafoc | BIND, iptables/nftables | Zona local i reexpedició al DNS del professorat |

Ordre de configuració recomanat: xarxa → DNS → controlador de domini → correu → filtre i antivirus
→ webmail → usuaris. Comprova cada pas abans de continuar: un error de DNS es nota després al correu.

**Alertes per correu.** Proxmox VE envia notificacions (còpies de seguretat, errors de disc) a un
destí **SMTP**: *Datacenter → Notifications → Add SMTP*, amb el servidor Zentyal, el port 587 i un
compte del grup. És un ús real del servei: la bústia del grup rep les alertes de la infraestructura.

## 11. Correu autoallotjat o gestionat

| | Zentyal (autoallotjat) | Microsoft 365 · Exchange Online (gestionat) |
| --- | --- | --- |
| On és | Servidor propi (o al núvol, administrat per tu) | Centres de dades de Microsoft (SaaS) |
| Cost | Maquinari i hores d'administració | Llicència per usuari i mes |
| Administració | Tu: actualitzacions, còpies, antispam, certificats | Microsoft; tu gestiones usuaris i polítiques |
| Registres DNS | `MX` cap al teu servidor, SPF, DKIM i DMARC propis | `MX` cap a `*.mail.protection.outlook.com`, SPF amb `include:spf.protection.outlook.com`, `CNAME` d'autodiscover i DKIM |
| Control de les dades | Total | Segons el contracte i la regió del tenant |

!!! warning "Microsoft 365: programes i impressores que envien amb usuari i contrasenya"
    A partir de finals de gener de 2027, Exchange Online desactiva per defecte l'autenticació bàsica a
    SMTP AUTH. Es podrà reactivar un temps, sense data final anunciada. Cal passar-los a OAuth o a un
    connector: fes-ne la llista abans.

Google Workspace i Zimbra són altres opcions habituals.

## Autoavaluació

??? question "Quina diferència hi ha entre POP3 i IMAP?"
    POP3 descarrega els missatges al client i normalment els esborra del servidor; IMAP els manté al servidor amb carpetes i estat, i els sincronitza entre dispositius.

??? question "Per què els usuaris envien pel port 587 i no pel 25?"
    El 587 (submission) exigeix autenticació i TLS i està pensat per als clients. El 25 és per a la transferència entre servidors i molts proveïdors el bloquegen de sortida per evitar spam.

??? question "Què és un open relay i com s'evita?"
    Un servidor que reexpedeix correu de qualsevol a qualsevol destinació. S'evita limitant `mynetworks` i exigint autenticació (`permit_sasl_authenticated`, `reject_unauth_destination`).

??? question "Amb quina clau signes un missatge i amb quina el xifres?"
    Signes amb la teva clau privada; xifres amb la clau pública del destinatari.

??? question "Què indiquen SPF, DKIM i DMARC?"
    SPF: quins servidors poden enviar correu del domini. DKIM: una signatura del missatge verificable al DNS. DMARC: què ha de fer el receptor si fallen i on enviar-ne informes.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 5.1 Descriu els diferents protocols que intervenen en l'enviament i recollida del correu electrònic. | 1 |
| 5.2* Instal·la i configura un servidor de correu electrònic (Zentyal 8.1 a la zona taronja d'IPFire). | 3, 4, 10 |
| 5.3* Crea comptes d'usuari i en verifica l'accés (bústies d'1 GB amb compte Jabber associat). | 2, 3, 9, 10 |
| 5.4* Estableix i aplica mètodes per impedir usos indeguts del servidor de correu electrònic (filtre de correu, antivirus, relay autenticat, SPF, DKIM i DMARC). | 6, 10 |
| 5.5 Instal·la serveis per permetre la recollida remota del correu existent en les bústies d'usuari. | 4 |
| 5.6 Usa clients de correu electrònic per enviar i rebre correu des dels comptes creats en el servidor. | 5 |
| 5.7 Utilitza la signatura digital i el correu xifrat. | 7 |
| 5.8 Configura el servidor de correu com a servei segur. | 4, 8 |
| 5.9 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'utilització del servei. | Informe de la pràctica (D) |
| 5.10* Interpreta documentació professional en llengua anglesa (criteri afegit). | Bibliografia; D |
