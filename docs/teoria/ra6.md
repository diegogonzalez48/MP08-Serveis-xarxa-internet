# 6. Instal·lació i administració de serveis de missatgeria instantània, notícies i llistes de distribució

> **RA6.** Administra serveis de missatgeria instantània, notícies i llistes de distribució, verificant i assegurant l'accés dels usuaris.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    Els continguts orientatius no inclouen el **servei de notícies**, però l'RA i el criteri 6.4 sí: es tracta als
    complements. La pràctica amb XMPP, INN/leafnode i Mailman és a la
    [guia del laboratori de l'RA6](../ra6-missatgeria.md).

## Visió general: comunicació síncrona i asíncrona

Els tres serveis d'aquest RA serveixen perquè grups de persones es comuniquin, però de manera diferent
(criteri 6.1):

| Servei | Tipus | Model | Protocol estàndard | Exemples actuals |
| --- | --- | --- | --- | --- |
| **Missatgeria instantània** | Síncrona (temps real), amb historial | Client-servidor, presència | XMPP, Matrix, IRC | Slack, Teams, WhatsApp, Signal, Element |
| **Notícies** (Usenet) | Asíncrona, pública | Servidors que s'intercanvien articles per grups temàtics | NNTP | Usenet, grups locals; avui substituïts per fòrums |
| **Llistes de distribució** | Asíncrona, per correu | Un servidor reenvia cada missatge a tots els subscriptors | SMTP | Mailman, Sympa, Google Groups |

## 6.1 Característiques del servei de missatgeria instantània. Protocols

### Funcions d'un servei de missatgeria instantània

- **Missatges en temps real** entre dues persones o en **sales** (grups, canals).
- **Presència**: saber si un contacte està disponible, absent o ocupat, i l'estat d'escriptura.
- **Llista de contactes** (*roster*) amb subscripció: cal que l'altre accepti abans de veure'n la presència.
- **Historial** al servidor, sincronitzat entre els dispositius de l'usuari.
- **Fitxers, imatges, notes de veu**, reaccions i edició de missatges.
- **Notificacions** al mòbil quan l'aplicació no està oberta.
- Sovint, **trucades de veu i vídeo** (amb protocols com WebRTC; vegeu els RA7 i RA8).

### Arquitectures

| Arquitectura | Descripció | Exemples |
| --- | --- | --- |
| **Centralitzada** | Un únic proveïdor gestiona tots els servidors i comptes | WhatsApp, Telegram, Slack, Teams |
| **Federada** | Cada organització té el seu servidor i els servidors es comuniquen entre ells, com el correu | XMPP, Matrix |
| **Entre iguals** (P2P) | Sense servidor central | Briar, Jami |

En una arquitectura **federada**, l'usuari `anna@example.com` pot parlar amb `pau@example.org`: el servidor
d'`example.com` troba el d'`example.org` pel DNS i hi connecta. L'organització controla les seves dades i no depèn
d'un proveïdor, però ha de mantenir el servidor.

### XMPP

**XMPP** (*Extensible Messaging and Presence Protocol*, RFC 6120, 6121 i 7622), conegut originalment com a **Jabber**, és el
protocol estàndard obert de missatgeria:

- Les adreces (**JID**) tenen forma de correu, amb un **recurs** opcional que identifica el dispositiu:
  `anna@example.com/portatil`.
- Els missatges són fragments **XML** (*stanzas*) de tres tipus: `<message>`, `<presence>` i `<iq>` (consulta i resposta).
- **Ports**: 5222 (client-servidor) i 5269 (servidor-servidor), amb STARTTLS; 5223 per a TLS directe.
- Els servidors es localitzen amb registres **SRV**: `_xmpp-client._tcp.example.com` i `_xmpp-server._tcp.example.com`.
- És **extensible**: la funcionalitat moderna es defineix en extensions (**XEP**). Les més importants:

| XEP | Funció |
| --- | --- |
| XEP-0045 | Sales multiusuari (MUC) |
| XEP-0313 | Arxiu de missatges al servidor (MAM) |
| XEP-0280 | Còpies de missatges a tots els dispositius de l'usuari (*carbons*) |
| XEP-0198 | Gestió del flux, per no perdre missatges amb connexions mòbils inestables |
| XEP-0363 | Pujada de fitxers per HTTP |
| XEP-0384 | Xifratge de punta a punta OMEMO |

Servidors XMPP: **ejabberd** (Erlang, molt escalable; és el que inclou Zentyal), **Prosody** (Lua, lleuger),
**Openfire** (Java, amb consola web).

### Altres protocols

- **IRC** (*Internet Relay Chat*, RFC 1459, 2812): el clàssic de canals de text (port 6667, 6697 amb TLS). Encara es
  fa servir en comunitats de programari lliure. No guarda historial ni té presència al servidor.
- **Matrix**: protocol obert federat basat en HTTP i JSON. Les sales es repliquen entre els servidors dels participants.
  Servidors: Synapse, Conduit; client: Element. L'han adoptat diverses administracions públiques europees.
- **Protocols propietaris**: el de WhatsApp, Signal o Teams, que no permeten servidors propis federats.
  El protocol **Signal** de xifratge de punta a punta s'ha convertit en la referència i l'usen molts serveis.
- **SIMPLE** (SIP per a missatgeria) es fa servir en alguns sistemes de telefonia.

### Seguretat

- **Xifratge del transport** (TLS) entre client i servidor i entre servidors: el servidor veu els missatges.
- **Xifratge de punta a punta** (OMEMO a XMPP, Megolm a Matrix, protocol Signal): només els participants els poden llegir.
- **Autenticació** contra el directori de l'organització (LDAP, Directori Actiu).
- **Control de la federació**: decidir amb quins servidors externs es permet parlar.
- **Retenció**: quant de temps es guarden els historials, cosa que té implicacions legals i de protecció de dades.

## 6.2 Clients gràfics de missatgeria instantània

Criteri 6.3, part gràfica:

| Client | Protocol | Plataformes | Observacions |
| --- | --- | --- | --- |
| **Gajim** | XMPP | Linux, Windows | Complet, amb OMEMO |
| **Dino** | XMPP | Linux | Senzill i modern |
| **Conversations**, **Monocles** | XMPP | Android | Molt eficients amb la bateria |
| **Monal**, **Siskin** | XMPP | iOS, macOS | |
| **Pidgin** | Multiprotocol (XMPP, IRC i extensions) | Linux, Windows | Clàssic |
| **Clients web** | XMPP (Converse.js), Matrix (Element web) | Navegador | Integrables en una intranet |
| **Element** | Matrix | Totes | |
| **HexChat** | IRC | Linux, Windows | Projecte aturat des de 2024; alternatives: Halloy, Konversation |

Per configurar un compte en un client cal: el **JID** (o usuari i servidor), la **contrasenya** i, si el DNS no té
registres SRV, el servidor i el port. Després, comprovar que el client negocia **TLS** i que el certificat és vàlid.

## 6.3 Clients en mode text de missatgeria instantània

Els clients de text són útils en servidors sense entorn gràfic, per a l'administració i per a proves (criteri 6.3):

| Client | Protocols | Ús |
| --- | --- | --- |
| **Profanity** | XMPP | Client complet per al terminal, amb OMEMO |
| **mcabber** | XMPP | Lleuger |
| **Poezio** | XMPP | Orientat a sales |
| **irssi**, **WeeChat** | IRC (WeeChat també XMPP i Matrix amb extensions) | Molt usats amb `screen` o `tmux` |
| **gomuks**, **iamb** | Matrix | |
| Eines de línia d'ordres | `sendxmpp`, `go-sendxmpp` | Enviar alertes des de scripts o del monitoratge |

Exemple d'ús per a l'administrador: un script de monitoratge envia una alerta a una sala de l'equip de sistemes amb
`go-sendxmpp`, de manera que l'avís arriba a tots els dispositius dels tècnics.

## 6.4 Característiques del servei de llistes de distribució. Protocols

Una **llista de distribució** (o de correu) és una adreça de correu especial: tot el que s'hi envia, el servidor ho
**reenvia a tots els subscriptors** (criteri 6.1). Es fa servir per a butlletins, avisos a un col·lectiu, grups de
treball i comunitats de projectes.

### Funcionament

<figure markdown="span">
  [![El gestor comprova, modera, afegeix capçaleres i reparteix una còpia a cada subscriptor](../assets/images/llista-distribucio.svg){ width="800" loading=lazy }](../assets/images/llista-distribucio.svg)
  <figcaption>Què fa el gestor entre el correu d'Anna i les quatre bústies.</figcaption>
</figure>

- **Protocols**: només es fa servir **SMTP** per rebre i lliurar, i **HTTP** per a la interfície web d'administració,
  de subscripció i dels arxius.
- Cada llista té **adreces auxiliars**: per publicar (`llista@`), per a ordres (`llista-request@`, `llista-join@`,
  `llista-leave@`), per als responsables (`llista-owner@`) i per als retorns (`llista-bounces@`).
- El gestor de llistes processa els **retorns** (*bounces*): si una adreça falla repetidament, la desactiva.

### Capçaleres de llista

Els gestors afegeixen capçaleres estàndard (RFC 2369 i 2919) que els clients fan servir per mostrar botons de
«cancel·lar la subscripció» o filtrar: `List-Id`, `List-Post`, `List-Unsubscribe`, `List-Archive`. Els grans
proveïdors exigeixen `List-Unsubscribe` amb cancel·lació d'un sol clic (RFC 8058) als enviaments massius.

### Interacció amb SPF, DKIM i DMARC

Quan una llista reenvia un missatge amb el `From:` original i hi afegeix un peu o canvia l'assumpte, la signatura DKIM
deixa de ser vàlida i l'SPF no coincideix. Si el domini del remitent té una política DMARC estricta, els destinataris
el rebutjarien. Per això els gestors moderns **reescriuen el `From:`** («Anna via llista») o no modifiquen el missatge.
El mecanisme **ARC** (RFC 8617, de caràcter experimental) permet que la llista certifiqui els resultats originals.

### Programari

| Gestor | Característiques |
| --- | --- |
| **GNU Mailman 3** | El més estès al programari lliure: nucli, interfície d'administració (Postorius) i arxius (HyperKitty) |
| **Sympa** | Molt utilitzat a universitats; gestió delegada de moltes llistes |
| **mlmmj**, **Majordomo** | Lleugers, configurats per fitxers i ordres per correu |
| Grups de plataformes | Google Groups, grups de Microsoft 365, Groups.io |

## 6.5 Tipus d'accés a la llista de distribució

El tipus d'accés defineix **qui pot fer què** (criteri 6.6):

| Aspecte | Opcions |
| --- | --- |
| **Subscripció** | Oberta (qualsevol, amb confirmació per correu); amb aprovació del moderador; tancada (només l'administrador afegeix) |
| **Publicació** | Només subscriptors; qualsevol; només moderadors o propietaris; els no subscriptors van a moderació |
| **Moderació** | Cap; els missatges de nous subscriptors; tots els missatges |
| **Consulta de la llista de membres** | Pública, només subscriptors, només administradors |
| **Arxius** | Públics, només per a subscriptors, privats o sense arxiu |

La subscripció oberta ha de fer servir **doble confirmació** (*double opt-in*): el gestor envia un missatge amb un
enllaç o una adreça de confirmació, per evitar que algú subscrigui adreces d'altres persones. Això també és
necessari per complir el RGPD, que exigeix consentiment demostrable.

Rols en una llista:

- **Propietari**: configura la llista i gestiona els moderadors.
- **Moderador**: aprova o rebutja missatges i subscripcions.
- **Subscriptor**: rep i, si la llista ho permet, publica. Pot triar rebre els missatges un a un o en **recopilació**
  diària (*digest*), i gestionar la seva subscripció.

## 6.6 Tipus de llistes de distribució

Segons la finalitat (criteri 6.6):

| Tipus | Qui publica | Exemple | Configuració típica |
| --- | --- | --- | --- |
| **D'anuncis** (unidireccional) | Només els responsables | Butlletí de l'empresa, avisos de seguretat d'un producte | Publicació per a moderadors; subscripció oberta; les respostes no van a la llista |
| **De debat** (bidireccional) | Tots els subscriptors | Grup de treball, comunitat d'un projecte | Publicació per a subscriptors; respostes a la llista; arxiu |
| **Moderada** | Tots, amb aprovació | Llista pública amb molt trànsit | Moderació de tots els missatges o dels nous membres |
| **Tancada o interna** | Membres d'un grup | Departament, professorat | Subscripció tancada, arxius privats |
| **Àlies de grup** (llista simple) | Qualsevol | `suport@empresa` | Sense gestor; una redirecció del servidor de correu |

Altres classificacions: llistes **públiques o privades** segons si apareixen a l'índex del servidor; i llistes
**estàtiques** (membres afegits a mà) o **dinàmiques** (membres calculats des d'un directori, per exemple tots els
usuaris d'un grup LDAP).

## Complements (criteris sense contingut orientatiu específic)

### Servei de notícies (NNTP)

El criteri 6.4 demana instal·lar i configurar el servei de notícies. **Usenet** (1980) és un sistema de fòrums
distribuït: els missatges (**articles**) es publiquen en **grups de notícies** organitzats jeràrquicament
(`comp.os.linux.networking`, `es.comp.redes`) i els servidors se'ls intercanvien.

- **Protocol NNTP** (RFC 3977), port **119** (563 amb TLS). Ordres de text: `LIST`, `GROUP`, `ARTICLE`, `POST`.
- Els articles tenen el mateix format que el correu (RFC 5536), amb capçaleres com `Newsgroups:` i `Message-ID`.
- Els servidors es passen els articles entre ells (**alimentació** o *feed*), i cada article es guarda en molts servidors.
- Els articles **caduquen** (`expire`) per no omplir el disc.
- Accés: en lectura i en publicació, amb o sense autenticació, segons l'adreça o l'usuari.

| Programari | Característiques |
| --- | --- |
| **INN** (*InterNetNews*) | Servidor complet, per a servidors amb alimentació i molts grups |
| **leafnode** | Servidor petit per a xarxes locals: descarrega només els grups que es llegeixen |
| Clients | Thunderbird, Pan, slrn, tin |

Avui Usenet té un ús residual (sobretot per a distribució de fitxers i algunes comunitats tècniques); les seves
funcions les fan els **fòrums web** (Discourse), les llistes amb arxiu web i les plataformes de comunitat. Els
conceptes que introdueix (grups jeràrquics, moderació, retenció, replicació entre servidors) són els mateixos.

### Comptes d'usuari i verificació de l'accés

El criteri 6.7 demana crear comptes i verificar l'accés als tres serveis. En una organització, l'ideal és que els tres
facin servir el **mateix directori** (LDAP o Directori Actiu), de manera que l'usuari tingui una sola identitat:

| Servei | Com es crea l'accés | Com es verifica |
| --- | --- | --- |
| Missatgeria | Compte al servidor XMPP o al directori; registre des del client només si es permet | Iniciar sessió amb dos clients, afegir-se mútuament, enviar missatges i entrar en una sala |
| Notícies | Usuaris i permisos per adreça o per usuari al servidor NNTP | Llegir un grup i publicar-hi des d'un client |
| Llistes | Subscripció (pel subscriptor o per l'administrador) i comptes a la interfície web | Rebre la confirmació, publicar, comprovar l'arxiu i la moderació |

En tots els casos, cal comprovar també que **el que no s'ha de poder fer, no es pot fer** (registre lliure tancat,
publicar en una llista d'anuncis sense ser moderador, llegir un grup restringit sense autenticació).

### Documentació i recomanacions d'ús

El criteri 6.8 demana documentar els tres serveis: servidors, dominis i registres SRV; ports i certificats; política
de federació i retenció; llistes existents amb el seu tipus i responsables; grups de notícies i normes de publicació;
i, per als usuaris, guies de configuració dels clients i normes d'ús (netiqueta, privadesa, què no s'ha d'enviar).

## Aprofundiment

### XMPP per dins

XMPP és una connexió TCP llarga per on viatgen fragments d'XML, les **estrofes** (*stanzas*). N'hi ha tres:

```xml
<!-- message: enviar i oblidar -->
<message from="anna@example.com/portatil" to="pau@example.net" type="chat" id="m1">
  <body>Hola, Pau</body>
</message>

<!-- presence: estat, es distribueix a qui hi està subscrit -->
<presence from="anna@example.com/portatil"><show>away</show><status>A classe</status></presence>

<!-- iq: pregunta i resposta, aparellades per l'id -->
<iq type="get" id="r1"><query xmlns="jabber:iq:roster"/></iq>
<iq type="result" id="r1"><query xmlns="jabber:iq:roster">
  <item jid="pau@example.net" name="Pau" subscription="both"/></query></iq>
```

El **JID** complet és `usuari@domini/recurs`. El recurs identifica el dispositiu: la mateixa Anna pot estar connectada alhora amb `/portatil` i `/mobil`.

Seqüència de connexió: consulta DNS del registre SRV → TCP al 5222 → `STARTTLS` → autenticació SASL (SCRAM-SHA-256) → lligar el recurs → demanar la llista
de contactes → enviar la presència.

### Registres SRV

```text
_xmpp-client._tcp.example.com. 3600 IN SRV 0 5 5222 xmpp.example.com.
_xmpp-server._tcp.example.com. 3600 IN SRV 0 5 5269 xmpp.example.com.
```

Els quatre valors són **prioritat, pes, port i destinació**. Permeten que els usuaris siguin `anna@example.com` encara que el servidor es digui
`xmpp.example.com`. El certificat, però, ha de ser vàlid per a **`example.com`**, el domini del JID: és l'errada més habitual en posar en marxa la federació.

### Federació: dos servidors que parlen

<figure markdown="span">
  [![Dos servidors de xat de dominis diferents es connecten entre ells pel port 5269](../assets/images/xmpp-federacio.svg){ width="800" loading=lazy }](../assets/images/xmpp-federacio.svg)
  <figcaption>Cada empresa té el seu servidor i tothom es pot escriure.</figcaption>
</figure>

Perquè `anna@example.com` parli amb `pau@example.net`:

1. El servidor d'`example.com` busca `_xmpp-server._tcp.example.net`.
2. Connecta al 5269, negocia TLS i comprova que el certificat és d'`example.net`.
3. El servidor d'`example.net` lliura el missatge a tots els recursos connectats de Pau, o el guarda si no n'hi ha cap.

Una empresa pot **tancar la federació** (només usuaris interns) o permetre-la amb una llista de dominis. Tancada, redueix brossa i fuites; oberta, permet
parlar amb clients i proveïdors sense crear-los comptes.

### Xifratge d'extrem a extrem i obligacions de l'empresa

Amb **OMEMO** (XMPP) o el xifratge de Matrix, el servidor només veu dades xifrades. És bo per a la confidencialitat, però:

- l'arxiu del servidor no es pot consultar ni aportar com a prova;
- si l'usuari perd els dispositius, perd l'historial;
- l'antivirus del servidor no pot analitzar els fitxers.

És una decisió de l'organització, i ha de constar a la normativa d'ús.

### Vida d'un missatge a una llista

```text
anna@example.com ──▶ docents@llistes.example.com
                       │ 1. És membre? Pot publicar? Mida?   → accepta, retén o rebutja
                       │ 2. Moderació                        → en espera
                       │ 3. Afegeix List-Id, List-Unsubscribe; reescriu el From si cal
                       │ 4. Arxiva
                       ▼
             una còpia per subscriptor, amb remitent del sobre
             docents-bounces+pau=example.net@llistes.example.com
```

L'adreça estranya del punt final és **VERP**: porta el destinatari codificat, i així, quan un missatge torna, el gestor sap **exactament** quina adreça ha
fallat.

### Llista, grup, canal o fòrum?

| Necessitat | Solució | Per què |
| --- | --- | --- |
| Avisar 2 000 famílies | Llista només d'anuncis | Arriba al correu i ningú no hi respon a tothom |
| Resoldre una incidència ara | Sala de missatgeria | Immediatesa |
| Decisions d'un departament | Llista privada amb arxiu | Es pot consultar anys després |
| Preguntes freqüents tècniques | Fòrum web | Es cerca i es classifica |
| Cinc persones durant un projecte | Àlies o sala | Una llista és massa administració |

Un **àlies** de correu només reenvia: no té subscripcions, ni moderació, ni arxiu, ni gestió de retorns.

### NNTP des de la consola

```text
200 news.example.com InterNetNews NNRP server INN 2.7.4 ready (posting ok)
GROUP local.asix
211 42 1 42 local.asix          ← 42 articles, del número 1 al 42
HEAD 42
221 42 <abc@news.example.com>   ← capçaleres de l'article 42
QUIT
205 Bye!
```

`200` vol dir que es pot publicar; `201`, només llegir.

### Taula de diagnòstic

| Símptoma | Prova | Causa probable |
| --- | --- | --- |
| El client no troba el servidor | `dig SRV _xmpp-client._tcp.example.com` | Falta el SRV i el domini no apunta al servidor |
| Avís de certificat | `openssl s_client -starttls xmpp -xmpphost example.com -connect xmpp.example.com:5222` | Certificat emès per al nom de la màquina i no per al domini |
| Entre usuaris propis funciona, amb externs no | Port 5269 des de fora, registre `_xmpp-server` | Federació tancada o port filtrat |
| Els missatges no arriben al mòbil | Extensions del servidor | Falta la sincronització entre dispositius (*carbons*, arxiu MAM) |
| La llista no reparteix | Cua de moderació, registre del MTA | Missatge retingut o connexió amb el MTA mal feta |
| Alguns subscriptors no en reben | Informe de retorns | Adreça desactivada per errors repetits, o DMARC |

## Exercicis resolts

??? example "1. Quants missatges surten?"
    Una llista té 1 800 subscriptors, 300 dels quals en mode resum diari. En un dia s'hi publiquen 12 missatges de 40 KB. Quin volum surt?

    Individuals: 1 500 × 12 = 18 000 missatges. Resums: 300. Total: **18 300 missatges**. Volum: 18 000 × 40 KB = 720 MB, més 300 × 480 KB = 144 MB:
    **864 MB**. Un proveïdor que limiti a 10 000 missatges diaris no serveix.

??? example "2. Configurar els permisos d'una llista"
    `direccio-anuncis` ha de permetre que només la direcció hi publiqui, que la gent no vegi qui hi està subscrit i que ningú no s'hi apunti sol.

    Subscripció tancada (només l'administrador), llista de membres visible només per als propietaris, moderació per defecte de tots els membres i excepció per
    a les adreces de direcció. Les respostes, dirigides al remitent i no a la llista.

??? example "3. Per què la contrasenya no viatja?"
    Amb SCRAM el client demostra que coneix la contrasenya sense enviar-la. Què guarda el servidor i què hi guanya?

    Guarda un valor derivat amb sal i moltes iteracions. Qui robi la base de dades no obté les contrasenyes directament, i qui espiï la connexió no pot
    reutilitzar el que ha vist, perquè cada sessió fa servir valors aleatoris nous. TLS continua sent necessari per protegir els missatges.

## Glossari

| Terme | Definició breu |
| --- | --- |
| JID | Identificador d'un usuari XMPP (`usuari@domini/recurs`) |
| Presència | Estat de disponibilitat d'un contacte |
| Federació | Comunicació entre servidors de diferents organitzacions |
| XEP | Extensió del protocol XMPP |
| MUC | Sala multiusuari d'XMPP |
| Moderació | Aprovació prèvia de missatges o subscripcions |
| Recopilació (*digest*) | Enviament agrupat dels missatges d'una llista |
| NNTP | Protocol de transferència de notícies |
| Grup de notícies | Fòrum temàtic d'Usenet |

## Autoavaluació

??? question "1. Quin avantatge té un servei de missatgeria federat respecte d'un de centralitzat per a una empresa?"
    L'empresa té el seu propi servidor i controla les dades, i alhora pot comunicar-se amb usuaris d'altres servidors.

??? question "2. Quins registres DNS permeten trobar el servidor XMPP d'un domini?"
    Els SRV `_xmpp-client._tcp` (clients) i `_xmpp-server._tcp` (altres servidors).

??? question "3. Quina configuració faríeu per a una llista de butlletí d'una empresa?"
    Llista d'anuncis: publicació només per als moderadors, subscripció oberta amb doble confirmació, enllaç de
    cancel·lació a cada missatge i les respostes dirigides al remitent, no a la llista.

??? question "4. Per què una llista pot provocar que els missatges d'un remitent amb DMARC estricte siguin rebutjats?"
    Perquè en modificar el missatge (assumpte, peu) trenca la signatura DKIM, i en reenviar-lo des del seu servidor l'SPF
    no coincideix amb el domini del `From:`.

??? question "5. Per a què serveix la doble confirmació en la subscripció a una llista?"
    Per comprovar que la persona controla l'adreça i ha donat el consentiment, i evitar subscripcions d'adreces d'altres.

??? question "6. Quina diferència hi ha entre INN i leafnode?"
    INN és un servidor complet pensat per intercanviar molts grups amb altres servidors; leafnode és un servidor petit
    per a una xarxa local que només descarrega els grups que es llegeixen.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 6.1 Descriu els serveis de missatgeria instantània, notícies i llistes de distribució | Visió general, 6.1, 6.4 i complements (notícies) |
| 6.2 Instal·la i configura el servei de missatgeria instantània | 6.1 (teoria); laboratori |
| 6.3 Utilitza clients gràfics i de text de missatgeria instantània | 6.2 i 6.3 |
| 6.4 Instal·la i configura el servei de notícies | Complements |
| 6.5 Instal·la i configura el servei de llistes de distribució | 6.4 (teoria); laboratori |
| 6.6 Determina el tipus de llista i els modes d'accés permesos | 6.5 i 6.6 |
| 6.7 Crea comptes d'usuari i verifica l'accés als serveis de missatgeria instantània, notícies i llistes de distribució | Complements |
| 6.8 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús dels serveis | Complements |

## Per saber-ne més

- RFC 6120, 6121 i 7622 (XMPP), RFC 3977 (NNTP), RFC 2369 i 2919 (capçaleres de llista), RFC 8058 (cancel·lació d'un clic).
- [Llista d'extensions XMPP (XSF)](https://xmpp.org/extensions/) i [llista de clients i servidors XMPP](https://xmpp.org/software/).
- [Documentació de Mailman 3](https://docs.mailman3.org/) i [especificació de Matrix](https://spec.matrix.org/).
