# 5. Instal·lació i administració del servei de correu electrònic

> **RA5.** Administra servidors de correu electrònic, aplicant criteris de configuració i garantint la seguretat del servei.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    La teoria és genèrica i val per a qualsevol plataforma (Postfix i Dovecot, Exchange, serveis al núvol).
    La pràctica amb Zentyal i els serveis gestionats és a la [guia del laboratori de l'RA5](../ra5-correu.md).

## 5.1 Protocols de transferència de missatges

### Components del sistema de correu

El correu electrònic és un sistema d'**emmagatzematge i reenviament**: el missatge passa per diversos servidors
fins a arribar a la bústia del destinatari, que el llegeix quan vol. Cada peça té un nom (criteri 5.1):

| Component | Funció | Exemples |
| --- | --- | --- |
| **MUA** (*Mail User Agent*) | Client amb què l'usuari escriu i llegeix | Thunderbird, Outlook, webmail, aplicació del mòbil |
| **MSA** (*Mail Submission Agent*) | Rep els missatges dels usuaris autenticats | Port 587 o 465 del servidor |
| **MTA** (*Mail Transfer Agent*) | Encamina i transfereix missatges entre servidors | Postfix, Exim, Exchange |
| **MDA** (*Mail Delivery Agent*) | Lliura el missatge a la bústia, aplicant filtres | Dovecot LDA/LMTP, procmail |
| **Magatzem de bústies** | Guarda els missatges | Format mbox o Maildir |
| **Servidor d'accés** | Permet al client llegir la bústia | Dovecot (IMAP, POP3) |

<figure markdown="span">
  [![Un correu d'Anna passa per Postfix, el DNS, el servidor de destí i Dovecot fins a arribar a Pere](../assets/images/correu-cami.svg){ width="800" loading=lazy }](../assets/images/correu-cami.svg)
  <figcaption>Cinc passos i tres ports: 587, 25 i 993.</figcaption>
</figure>

### SMTP

**SMTP** (*Simple Mail Transfer Protocol*, RFC 5321) és el protocol per **enviar** i **transferir** missatges.
És de text, amb ordres i codis de resposta. Una sessió entre servidors:

```text
S: 220 mx.example.net ESMTP
C: EHLO mail.example.com
S: 250-mx.example.net
S: 250-STARTTLS
S: 250 SIZE 52428800
C: STARTTLS
S: 220 2.0.0 Ready to start TLS      (es negocia TLS; a partir d'aquí tot va xifrat)
C: EHLO mail.example.com             ← cal tornar a saludar: l'estat anterior s'oblida
S: 250 mx.example.net …
C: MAIL FROM:<anna@example.com>       ← remitent del sobre
S: 250 OK
C: RCPT TO:<pau@example.net>          ← destinatari del sobre
S: 250 OK
C: DATA
S: 354 End data with <CR><LF>.<CR><LF>
C: From: Anna <anna@example.com>      ← capçaleres del missatge
C: To: Pau <pau@example.net>
C: Subject: Reunió
C:
C: Hola, Pau ...
C: .
S: 250 OK: queued as 4B2C1A
C: QUIT
```

Idees clau:

- **Sobre i contingut** són coses diferents: el servidor lliura segons el sobre (`MAIL FROM`, `RCPT TO`), no
  segons les capçaleres `From:` i `To:` que veu l'usuari. Per això un missatge pot mostrar un remitent fals: cal
  verificar-lo amb SPF, DKIM i DMARC (vegeu els complements).
- **Encaminament**: el MTA consulta el registre **MX** del domini del destinatari i hi connecta pel port 25,
  provant primer el de preferència més baixa.
- **Codis de resposta**: `2xx` correcte, `4xx` error temporal (el remitent reintentarà; la cua guarda el missatge
  i ho torna a provar durant dies), `5xx` error permanent (es retorna un avís de no lliurament, *bounce*).
- **Extensions ESMTP**: `STARTTLS` (xifrar la sessió), `AUTH` (autenticació), `SIZE`, `8BITMIME`, `SMTPUTF8`
  (adreces amb caràcters no ASCII).

| Port | Ús | Xifratge |
| --- | --- | --- |
| **25** | Transferència entre servidors (MTA a MTA) | Oportunista amb STARTTLS |
| **587** | Enviament des dels clients (*submission*), amb autenticació | STARTTLS obligatori |
| **465** | Enviament des dels clients amb TLS implícit (RFC 8314) | TLS des del principi |

Els proveïdors d'accés solen bloquejar el port 25 de sortida a les connexions domèstiques per evitar que equips
infectats enviïn correu brossa. Els clients han d'enviar pel 587 o el 465 del seu servidor.

### Format dels missatges i MIME

Un missatge (RFC 5322) té **capçaleres** i **cos**, separats per una línia buida. Capçaleres rellevants per a
l'administrador: `Received:` (una per cada servidor per on ha passat, de baix a dalt; permeten reconstruir el
camí), `Message-ID`, `Return-Path`, `Authentication-Results` (resultat de SPF, DKIM i DMARC) i les que afegeixen
els filtres (`X-Spam-Status`).

**MIME** permet enviar text amb qualsevol joc de caràcters, missatges en HTML i **fitxers adjunts**. El cos es
divideix en parts (`multipart/mixed`, `multipart/alternative`) amb el seu `Content-Type`, i els binaris es
codifiquen en Base64 (per això un adjunt ocupa aproximadament un 33 % més).

## 5.2 Clients de correu electrònic

Tipus de clients (criteri 5.6):

| Tipus | Exemples | Característiques |
| --- | --- | --- |
| Escriptori | Thunderbird, Outlook, Apple Mail | Diversos comptes, treball sense connexió, signatura i xifratge |
| Web (*webmail*) | SOGo, Roundcube, Outlook Web, Gmail | Sense instal·lació; l'accés és per HTTPS |
| Mòbil | Aplicacions natives, Outlook, K-9/Thunderbird per a Android | Notificacions, sincronització |
| Línia d'ordres | `mutt`/`neomutt`, `s-nail`, `swaks` (proves) | Útils per a scripts i diagnòstic |

Configurar un compte en un client vol dir indicar:

- **Correu d'entrada**: protocol (IMAP o POP3), servidor, port i xifratge (IMAP 993 amb TLS, per exemple).
- **Correu de sortida**: servidor SMTP, port 587 amb STARTTLS o 465 amb TLS, i **autenticació** obligatòria.
- **Usuari**: sovint l'adreça completa.

Molts clients ho poden detectar sols (**autoconfiguració**): per registres SRV (`_imaps._tcp`, `_submission._tcp`,
RFC 6186), per un fitxer XML publicat al domini (Thunderbird) o pel servei *Autodiscover* (Microsoft).

Funcions del client que interessen a l'administrador: **filtres** i regles; **resposta automàtica** (sovint
configurada al servidor amb **Sieve**, un llenguatge estàndard de filtres, RFC 5228); **carpetes compartides** i
**calendaris i contactes** (CalDAV i CardDAV, o protocols propis com ActiveSync o MAPI).

## 5.3 Comptes de correu, àlies i bústies d'usuari

### Comptes i dominis

- Un **domini local** és aquell per al qual el servidor accepta correu i el lliura a bústies pròpies.
- Els **comptes** poden ser usuaris del sistema, usuaris d'un directori (LDAP, Directori Actiu) o usuaris virtuals en
  una base de dades. En empreses, el més habitual és el directori, perquè el mateix usuari i contrasenya
  serveixen per a tot (criteri 5.3).
- Un servidor pot gestionar diversos dominis (**dominis virtuals**), cadascun amb els seus usuaris.

### Àlies, redireccions i grups

| Concepte | Exemple | Funció |
| --- | --- | --- |
| **Àlies** | `info@example.com` → `anna@example.com` | Una altra adreça per a la mateixa bústia |
| **Àlies de grup** | `suport@` → `anna@`, `pau@`, `marta@` | Una adreça que lliura a diverses bústies |
| **Redirecció** (*forward*) | `pau@example.com` → `pau@example.org` | Reenvia a una adreça d'un altre domini |
| **Bústia compartida** | `recepcio@` amb accés per a diverses persones | Una bústia real amb permisos per a un equip |
| **Comodí** (*catch-all*) | `*@example.com` → `admin@` | Recull qualsevol adreça inexistent; desaconsellat per la brossa |
| **Adreça amb subadreça** | `anna+factures@example.com` | Arriba a `anna@` i permet filtrar |

Hi ha àlies que el correu ha de tenir per conveni (RFC 2142): `postmaster@` (obligatori per a qualsevol domini
amb correu) i `abuse@`. També convé que els missatges al compte `root` del servidor es redirigeixin a una persona.

### Bústies: formats i límits

| Format | Organització | Avantatges i inconvenients |
| --- | --- | --- |
| **mbox** | Tots els missatges d'una carpeta en un sol fitxer | Simple; però un sol fitxer gran i bloqueig en escriure |
| **Maildir** | Un fitxer per missatge, en subcarpetes `new`, `cur` i `tmp` | Robust i sense bloquejos; molts fitxers |
| Formats propis | Bases de dades (Exchange), mdbox de Dovecot | Rendiment a gran escala |

Paràmetres de bústia que es gestionen: **quota** (mida màxima; en arribar-hi, el servidor rebutja missatges nous amb
un error temporal o permanent), **mida màxima de missatge**, **retenció** de la paperera i **còpies de seguretat**.

## 5.4 Correu segur: signatura digital i xifrat de missatges

Cal distingir dues proteccions (criteri 5.7):

- **Xifratge del transport** (TLS entre client i servidor i entre servidors): protegeix el missatge mentre viatja, però
  cada servidor el veu en clar.
- **Seguretat de punta a punta**: el missatge es **signa** i/o es **xifra** al client del remitent i només el
  destinatari el pot verificar o desxifrar. Els servidors el veuen xifrat.

### Fonaments criptogràfics

| Operació | Clau que s'usa | Garantia |
| --- | --- | --- |
| **Signar** | Clau **privada** del remitent | Autenticitat (qui l'envia) i integritat (no s'ha modificat); no repudi |
| **Verificar la signatura** | Clau **pública** del remitent | |
| **Xifrar** | Clau **pública** del destinatari | Confidencialitat: només ell el pot llegir |
| **Desxifrar** | Clau **privada** del destinatari | |

A la pràctica es fa servir **xifratge híbrid**: el missatge es xifra amb una clau simètrica aleatòria (ràpida), i
aquesta clau es xifra amb la clau pública de cada destinatari. La signatura es fa sobre un **resum** (*hash*) del missatge.

### Els dos estàndards

| Característica | **S/MIME** | **OpenPGP** |
| --- | --- | --- |
| Model de confiança | Jeràrquic: certificats X.509 emesos per una CA | Xarxa de confiança o verificació directa de claus |
| Obtenció de claus | Certificat de correu d'una CA (pública o de l'empresa) | El mateix usuari genera el parell de claus (GnuPG) |
| Distribució de la clau pública | S'envia dins del primer missatge signat | Servidors de claus, WKD (publicada al domini), intercanvi directe |
| Suport | Integrat a Outlook, Apple Mail, Thunderbird; habitual en empreses i administracions | Integrat a Thunderbird; extensions per a altres clients |

Procediment típic: per enviar un missatge xifrat a algú, primer cal tenir **la seva clau pública** o el seu
certificat; la manera més habitual és que ell enviï abans un missatge **signat**. Quan es revisa un missatge signat,
el client mostra si la signatura és vàlida i si confia en el certificat.

Limitacions: les **capçaleres** (assumpte inclòs, en molts clients) no es xifren; el webmail sovint no ho admet;
si es perd la clau privada, els missatges xifrats es perden. Per això les organitzacions guarden còpia de les
claus de xifratge (*key escrow*) però mai de les de signatura.

## 5.5 Protocols i serveis de descàrrega de correu

Per llegir la bústia, el client fa servir un protocol d'accés (criteri 5.5):

| Característica | **POP3** (RFC 1939) | **IMAP** (RFC 9051) |
| --- | --- | --- |
| Model | Descarregar i (normalment) esborrar del servidor | Els missatges viuen al servidor; el client en té una còpia |
| Carpetes | Només la safata d'entrada | Carpetes al servidor, compartides entre dispositius |
| Diversos dispositius | Problemàtic | Sincronitzat (llegit, marcat, carpetes) |
| Cerca | Al client | També al servidor |
| Ús d'espai al servidor | Baix | Alt (cal quota) |
| Ports | 110 (STARTTLS) i **995** (TLS) | 143 (STARTTLS) i **993** (TLS) |

Avui **IMAP** és la norma; POP3 es manté per a casos concrets (un sol dispositiu, arxivar localment).
Altres maneres d'accedir a la bústia: **webmail** per HTTPS; **ActiveSync** i **MAPI sobre HTTP** a l'ecosistema
Microsoft; **JMAP** (RFC 8620), un protocol modern basat en JSON i HTTP.

Aspectes del servidor d'accés:

- **Autenticació**: contra el mateix directori que el servidor SMTP, perquè l'usuari tingui una sola contrasenya.
  Cal desactivar l'autenticació en clar si la connexió no és xifrada.
- **Notificacions immediates**: l'extensió IDLE d'IMAP avisa el client quan arriba un missatge.
- **Lliurament local**: el MTA passa els missatges al servidor d'accés per **LMTP**, que aplica filtres Sieve i quotes.

## Complements (criteris sense contingut orientatiu específic)

### Impedir usos indeguts del servidor

El criteri 5.4 demana mètodes per evitar usos indeguts. El més greu és ser un **relé obert**: un servidor que
accepta correu de qualsevol per a qualsevol destinació. S'usa per enviar brossa i el servidor acaba a les llistes negres.
Mesures:

| Àmbit | Mesura |
| --- | --- |
| Relé | Acceptar per reenviar només dels clients **autenticats** o de les xarxes internes; per al port 25, només per als dominis propis |
| Enviament | Autenticació obligatòria als ports 587/465; límit de missatges per usuari i hora |
| Recepció | Rebutjar destinataris inexistents en la mateixa sessió; comprovar el nom de l'`EHLO` i el PTR del client |
| Reputació | Consultar llistes de bloqueig (DNSBL); *greylisting* (rebutjar temporalment la primera vegada) |
| Contingut | Filtre de brossa amb puntuació (SpamAssassin, Rspamd) i antivirus (ClamAV) |
| Autenticació del domini | SPF, DKIM i DMARC |

**SPF, DKIM i DMARC** permeten comprovar que un missatge que diu venir d'un domini ve realment d'allà. Es publiquen al DNS:

| Mecanisme | Què publica el domini | Què comprova el receptor |
| --- | --- | --- |
| **SPF** (RFC 7208) | Registre TXT amb els servidors autoritzats a enviar: `v=spf1 mx ip4:192.0.2.25 -all` | Que l'IP que envia és a la llista (domini del sobre) |
| **DKIM** (RFC 6376) | Clau pública a `selector._domainkey.example.com` | Que la signatura de les capçaleres i el cos és vàlida |
| **DMARC** (RFC 9989, que el 2026 va substituir la 7489) | Política a `_dmarc.example.com`: `v=DMARC1; p=quarantine; rua=mailto:dmarc@example.com` | Que SPF o DKIM passen **i** coincideixen amb el domini del `From:` visible; què fer si no (res, quarantena, rebuig) i on enviar informes |

Els grans proveïdors (Gmail, Outlook) exigeixen aquests tres registres als remitents i rebutgen o envien a brossa
el correu que no els compleix.

### Configurar el servidor de correu com a servei segur

El criteri 5.8 demana configurar el servei de manera segura:

- **TLS** a tots els serveis: SMTP (STARTTLS al 25; 587 o 465 per als clients), IMAPS 993, POP3S 995, webmail per HTTPS;
  certificat vàlid amb el nom que els clients fan servir.
- **No permetre autenticació sense xifratge** (a Dovecot, `auth_allow_cleartext = no` des de la versió 2.4 i `disable_plaintext_auth = yes` a les anteriors).
- **Xifratge obligatori entre servidors**: **MTA-STS** (RFC 8461) publica que el domini exigeix TLS amb certificat
  vàlid; **DANE** (RFC 7672) ho fa amb DNSSEC.
- **Protecció contra força bruta**: bloqueig d'adreces amb molts errors (fail2ban), contrasenyes robustes, doble factor
  al webmail.
- **Separació**: el servidor accessible des d'Internet pot ser una passarel·la (filtre) que reenvia cap a un servidor intern.
- **Actualitzacions** i **registres** (qui envia què i quan, sense guardar-ne el contingut).

El bastionat avançat del servei de correu es treballa a C037.

### Documentació i recomanacions d'ús

El criteri 5.9 demana documentar el servei. Per a l'administrador: dominis, servidors i rols, registres DNS (MX, SPF,
DKIM, DMARC, PTR), ports i certificats, filtres, quotes, còpies de seguretat i procediment per crear comptes i àlies.
Per als usuaris: paràmetres de configuració dels clients, ús del webmail, com reconèixer la pesca (*phishing*), com
signar i xifrar, i la política d'ús acceptable.

## Aprofundiment

### El viatge d'un missatge

Anna (`example.com`) escriu a Pau (`example.net`):

1. El client d'Anna es connecta al **587**, xifra, s'autentica i lliura el missatge al seu servidor (MSA).
2. El servidor el signa amb DKIM i el posa a la **cua**.
3. El MTA pregunta al DNS el **MX** d'`example.net`, i després l'adreça d'aquest nom.
4. Es connecta al port **25** del MX. Si no respon, prova el següent MX; si no en respon cap, el missatge es queda a la cua i es reintenta durant dies.
5. El servidor de Pau comprova SPF, DKIM i DMARC, passa els filtres i accepta o rebutja **dins la sessió**.
6. L'agent de lliurament (MDA) el desa a la bústia, i Pau el llegeix per **IMAP** al 993.

Diagnosticar un correu perdut és trobar **en quin d'aquests sis passos s'ha aturat**.

### Una sessió real amb STARTTLS

Prova amb `swaks` contra un servidor Postfix (sortida real, retallada; `~>` indica trànsit xifrat):

```text
<-  220 mx.example.net ESMTP
 -> EHLO mail.example.com
<-  250-STARTTLS
 -> STARTTLS
<-  220 2.0.0 Ready to start TLS
=== TLS started with cipher TLSv1.3:TLS_AES_256_GCM_SHA384:256
 ~> EHLO mail.example.com
 ~> MAIL FROM:<anna@example.com>
<~  250 2.1.0 Ok
 ~> RCPT TO:<pau@example.net>
<~  250 2.1.5 Ok
 ~> DATA
<~  354 End data with <CR><LF>.<CR><LF>
```

El mateix servidor, quan algú de fora li demana reenviar a un tercer domini:

```text
 -> RCPT TO:<b@example.org>
<** 454 4.7.1 <b@example.org>: Relay access denied
```

Aquest **`Relay access denied` és la prova que no és un relé obert**. Postfix respon 454 (temporal) amb la configuració per defecte,
`defer_unauth_destination`, i 554 (definitiu) amb `reject_unauth_destination`. S'ha de fer des d'una adreça que no sigui a les xarxes de confiança (`mynetworks`); des del mateix
servidor el relé sol estar permès i la prova enganya.

| Codi | Tipus | Què fa el remitent |
| --- | --- | --- |
| 2xx | Acceptat | El receptor passa a ser el responsable del missatge |
| 4xx | Error **temporal** (*greylisting*, bústia plena, servidor ocupat) | El deixa a la cua i ho reintenta |
| 5xx | Error **permanent** (no existeix, política, relé) | Torna un avís de no lliurament (*bounce*) |

### Llegir les capçaleres

Les capçaleres `Received:` es llegeixen **de baix a dalt**: cada servidor afegeix la seva al damunt.

```text
Authentication-Results: mx.example.net;
    spf=pass smtp.mailfrom=example.com; dkim=pass header.d=example.com; dmarc=pass header.from=example.com
Received: from mail.example.com (mail.example.com [192.0.2.25]) by mx.example.net with ESMTPS; Mon, 14 Dec 2026 10:02:14 +0100
Received: from [192.168.10.20] by mail.example.com with ESMTPSA; Mon, 14 Dec 2026 10:02:12 +0100
```

- `ESMTPSA` vol dir amb TLS (`S`) i autenticat (`A`): és l'enviament del client.
- La diferència d'hores entre salts mostra **on s'ha entretingut**.
- Només són fiables les línies afegides **pels servidors propis**. Les anteriors les pot haver inventat el remitent.

### DMARC: l'alineament, amb casos

<figure markdown="span">
  [![SPF i DKIM es comproven i s'alineen amb el From; DMARC decideix](../assets/images/correu-autenticacio.svg){ width="800" loading=lazy }](../assets/images/correu-autenticacio.svg)
  <figcaption>Passar SPF no és suficient: ha de ser per al mateix domini que es veu.</figcaption>
</figure>

DMARC passa si **SPF o DKIM** passa **i** el domini validat coincideix amb el del `From:` visible.

| Cas | SPF | DKIM | DMARC |
| --- | --- | --- | --- |
| Correu normal des del servidor propi | Passa, `example.com` | Passa, `example.com` | **Passa** |
| Butlletí d'un proveïdor amb el seu domini al sobre, sense DKIM propi | Passa, `mailer.example` | No n'hi ha | **Falla**: SPF passa però no està alineat |
| El mateix butlletí amb DKIM d'`example.com` | Passa, no alineat | Passa, `example.com` | **Passa** |
| Reenviament automàtic a un altre compte | Falla: l'IP és la del reenviador | Passa si no s'ha modificat | **Passa** gràcies a DKIM |
| Suplantació | Falla o no alineat | No n'hi ha | **Falla** |

Desplegament prudent: `p=none` durant unes setmanes llegint els informes `rua`, corregir els enviaments legítims que fallen (factures, butlletins,
impressores), `p=quarantine` i, al final, `p=reject`. Començar per `reject` fa perdre correu legítim.

La versió de 2026 de l'estàndard (RFC 9989) troba el domini de l'organització **recorrent l'arbre del DNS** i ja no depèn d'una llista externa de sufixos. Els
registres existents, amb `v=DMARC1`, continuen sent vàlids.

!!! warning "Límits de SPF"
    Un registre SPF admet com a màxim **10 consultes DNS** (`include`, `a`, `mx`…); si es passa, el resultat és un error permanent. I només hi pot haver **un**
    registre SPF per domini: afegir un proveïdor vol dir ampliar el que ja hi ha, no crear-ne un altre.

### La cua de sortida

| Ordre (Postfix) | Ús |
| --- | --- |
| `mailq` o `postqueue -p` | Llistar la cua i el motiu de cada espera |
| `postqueue -f` | Tornar-ho a provar ara |
| `postsuper -d ID` | Esborrar un missatge |
| `postcat -q ID` | Veure'n el contingut |

Una cua que creix de cop, amb milers de missatges d'un mateix usuari, vol dir gairebé sempre un **compte compromès**. Primer es bloqueja el compte i es canvia
la contrasenya; després es neteja la cua. Al revés, es torna a omplir.

### Signar i xifrar, a la pràctica

```bash
gpg --quick-generate-key "Anna <anna@example.com>" ed25519 sign 1y
gpg --armor --detach-sign informe.pdf         # signatura separada
gpg --verify informe.pdf.asc informe.pdf      # «Good signature» o «BAD signature»
openssl x509 -in anna.crt -noout -email -dates  # S/MIME: el certificat ha de portar l'adreça
```

Un missatge xifrat **no amaga** el remitent, el destinatari, la data ni, normalment, l'assumpte. Si es perd la clau privada, els missatges xifrats no es
poden recuperar: l'organització ha de decidir abans com es custodien les claus.

### Taula de diagnòstic

| Símptoma | Prova | Causa probable |
| --- | --- | --- |
| Surt però no arriba | Registre: `status=` i codi del receptor | `deferred` (temporal) o `bounced` (permanent) |
| Va a la brossa | `Authentication-Results` del missatge rebut | SPF, DKIM o PTR incorrectes, o mala reputació de l'IP |
| No es rep res de fora | `dig MX`, port 25 obert des de fora | MX, tallafoc o proveïdor que bloqueja el 25 |
| El client no pot enviar | `openssl s_client -starttls smtp -connect mail.example.com:587` | Port, certificat o autenticació |
| L'usuari no veu els correus en un altre equip | Configuració del compte | POP3 en lloc d'IMAP |

## Exercicis resolts

??? example "1. Els registres DNS d'un domini nou"
    `example.com` envia només des de `192.0.2.25` i rep a `mail.example.com`. Quins registres calen?

    ```text
    example.com.                      IN MX   10 mail.example.com.
    mail.example.com.                 IN A    192.0.2.25
    example.com.                      IN TXT  "v=spf1 mx -all"
    s2026._domainkey.example.com.     IN TXT  "v=DKIM1; k=rsa; p=MIIBIjANBg…"
    _dmarc.example.com.               IN TXT  "v=DMARC1; p=none; rua=mailto:dmarc@example.com"
    25.2.0.192.in-addr.arpa.          IN PTR  mail.example.com.
    ```

    El PTR el posa qui gestiona l'adreça (el proveïdor), i ha de coincidir amb el nom de l'`EHLO`.

??? example "2. Un domini que no envia correu"
    Com s'evita que suplantin `exemple-aparcat.example`?

    `v=spf1 -all`, `v=DMARC1; p=reject` i un MX nul (`MX 0 .`, RFC 7505), que diu que tampoc no en rep.

??? example "3. Dimensionar les bústies"
    80 usuaris, 60 missatges rebuts i 20 d'enviats al dia, 120 KB de mitjana, 220 dies feiners, 3 anys de conservació.

    80 × 80 × 120 KB × 220 = 168,96 GB l'any; en 3 anys, uns **507 GB**. Amb un 25 % de marge, 634 GB, més les còpies. Una quota de 8 GB per usuari ho
    cobreix (80 × 8 = 640 GB).

## Glossari

| Terme | Definició breu |
| --- | --- |
| MTA / MDA / MUA | Agent de transferència / de lliurament / d'usuari |
| MX | Registre DNS que indica el servidor de correu d'un domini |
| Sobre | Remitent i destinataris del diàleg SMTP |
| Relé obert | Servidor que reenvia correu de qualsevol |
| Maildir | Format de bústia amb un fitxer per missatge |
| S/MIME, OpenPGP | Estàndards de signatura i xifratge de missatges |
| SPF / DKIM / DMARC | Mecanismes d'autenticació del domini remitent |
| Sieve | Llenguatge estàndard de filtres al servidor |

## Autoavaluació

??? question "1. Per què el port 25 no és adequat perquè els clients enviïn correu?"
    Perquè és el port de transferència entre servidors: no exigeix autenticació i molts proveïdors el bloquegen.
    Els clients han de fer servir el 587 o el 465 amb autenticació.

??? question "2. Quina clau es fa servir per xifrar un missatge per a la Marta i quina per signar-lo?"
    Per xifrar, la clau pública de la Marta; per signar, la clau privada del remitent.

??? question "3. Un usuari llegeix el correu des del mòbil i des de l'ordinador i diu que no veu els mateixos missatges. Quin protocol fa servir probablement i què li recomanaríeu?"
    POP3, que descarrega i esborra del servidor. Li recomanaria IMAP.

??? question "4. Un missatge passa SPF, però el destinatari el marca com a falsificat per DMARC. Com pot ser?"
    Perquè l'SPF s'ha validat per al domini del sobre, que no coincideix amb el domini del `From:` visible
    (no hi ha alineament), i la signatura DKIM no hi és o no és vàlida.

??? question "5. Quina diferència hi ha entre un error 4xx i un 5xx en SMTP?"
    El 4xx és temporal i el remitent tornarà a provar més tard; el 5xx és permanent i es retorna el missatge.

??? question "6. Què és un relé obert i per què és greu?"
    Un servidor que reenvia correu de qualsevol remitent a qualsevol destinació. S'usa per enviar brossa i fa que
    el servidor entri a llistes negres i deixi de poder lliurar el correu legítim.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 5.1 Descriu els diferents protocols que intervenen en l'enviament i recollida del correu electrònic | 5.1 i 5.5 |
| 5.2 Instal·la i configura un servidor de correu electrònic | 5.1 i 5.3 (teoria); laboratori |
| 5.3 Crea comptes d'usuari i en verifica l'accés | 5.3 |
| 5.4 Estableix i aplica mètodes per impedir usos indeguts del servidor de correu electrònic | Complements |
| 5.5 Instal·la serveis per permetre la recollida remota del correu existent a les bústies d'usuari | 5.5 |
| 5.6 Usa clients de correu electrònic per enviar i rebre correu des dels comptes creats al servidor | 5.2 |
| 5.7 Utilitza la signatura digital i el correu xifrat | 5.4 |
| 5.8 Configura el servidor de correu com a servei segur | Complements |
| 5.9 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús del servei | Complements |

## Per saber-ne més

- RFC 5321 (SMTP), RFC 5322 (format), RFC 9051 (IMAP4rev2), RFC 8314 (TLS per a l'accés al correu).
- RFC 7208 (SPF), RFC 6376 (DKIM), RFC 9989 (DMARC; 9990 i 9991, els informes), RFC 8461 (MTA-STS), RFC 8551 (S/MIME 4.0), RFC 9580 (OpenPGP).
- [Documentació de Postfix](https://www.postfix.org/documentation.html) i [documentació de Dovecot](https://doc.dovecot.org/).
