# RA6 · Missatgeria instantània, notícies i llistes de distribució

> **RA6.** Administra serveis de missatgeria instantània, notícies i llistes de distribució, verificant i assegurant l'accés dels usuaris.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra6.md).

!!! abstract "A6 · Missatgeria instantània, notícies i llistes de distribució (6 h)"
    - **Pt6.1** Jabber de Zentyal (domini, SSL, sales MUC, llista de contactes compartida); xat del grup amb Gajim, Pidgin i Profanity.
    - **Pt6.2** Servidor de notícies INN2 o leafnode a Ubuntu amb grups locals; client slrn o Thunderbird.
    - **Pt6.3** Llistes de distribució: àlies de grup a Zentyal i Mailman 3 (llista d'anuncis i de discussió moderada; accés obert i tancat).
    - **Q3 i PP3** Qüestionari i prova pràctica del bloc RA5-RA6.

## 1. Descripció dels serveis

| Servei | Comunicació | Protocol obert | Exemple d'ús |
| --- | --- | --- | --- |
| **Missatgeria instantània** | Síncrona, temps real, presència | **XMPP**, Matrix, IRC | Xat intern d'empresa, suport |
| **Notícies (Usenet)** | Asíncrona, fòrums públics per grups temàtics | **NNTP** | Fòrums tècnics, arxius de discussions |
| **Llistes de distribució** | Asíncrona per correu: un missatge arriba a tots els subscriptors | SMTP + gestor de llistes | Butlletins, llistes de projecte, avisos |

## 2. Missatgeria instantània

### Característiques

- **Presència**: estat de l'usuari (connectat, absent, no molestar).
- **Llista de contactes** (*roster*) amb subscripció mútua.
- Missatges 1 a 1 i **sales** de grup (MUC, *Multi-User Chat*).
- Transferència de fitxers, historial al servidor, diversos dispositius.
- Xifratge d'extrem a extrem: **OMEMO** a XMPP, **Olm/Megolm** a Matrix.

### Protocols

| Protocol | Característiques | Programari |
| --- | --- | --- |
| **XMPP** (Jabber) | Estàndard IETF, basat en XML, **federat** com el correu: `anna@asix2.lan` parla amb `pere@altre.cat` | Prosody, ejabberd, Openfire |
| **Matrix** | Federat, historial replicat entre servidors, ponts cap a altres xarxes | Synapse, Element |
| **IRC** | Històric, canals `#nom`, sense estat al servidor | InspIRCd, Libera.Chat |
| Propietaris | Centralitzats, no federables | WhatsApp, Teams, Slack, Telegram |

<figure markdown="span">
  [![Dos servidors de xat de dominis diferents es connecten entre ells pel port 5269](assets/images/xmpp-federacio.svg){ width="800" loading=lazy }](assets/images/xmpp-federacio.svg)
  <figcaption>Cada empresa té el seu servidor i tothom es pot escriure.</figcaption>
</figure>

Ports XMPP: **5222** (client-servidor, *c2s*), **5269** (servidor-servidor, *s2s*), 5280/5281 (HTTP, BOSH, pujada de fitxers).
Registres DNS que localitzen el servei:

```dns
_xmpp-client._tcp.asix2.lan. IN SRV 0 5 5222 us2.asix2.lan.
_xmpp-server._tcp.asix2.lan. IN SRV 0 5 5269 us2.asix2.lan.
conference.asix2.lan.        IN CNAME us2.asix2.lan.
```

### Servidor de les pràctiques: Jabber de Zentyal

El mòdul **Jabber** de Zentyal configura **ejabberd** amb els usuaris del controlador de domini:

1. Activa el mòdul Jabber i defineix el **domini XMPP** (normalment el del grup).
2. Activa **SSL** (obligatori per als clients actuals) i les **sales de conferència** (MUC).
3. Activa la **llista de contactes compartida** perquè tots els usuaris es vegin entre ells.
4. A cada usuari, marca el **compte Jabber** (es fa a l'A5 en crear les bústies).
5. Obre els ports 5222 (i 5269 si cal federació) al tallafoc.

### Alternativa manual: Prosody

=== "Ubuntu 26.04"

    ```bash
    sudo apt install prosody
    sudo ufw allow 5222,5269/tcp
    ```

=== "AlmaLinux 10 (ampliació)"

    Prosody és a EPEL o es pot executar en un contenidor:

    ```bash
    sudo dnf install epel-release && sudo dnf install prosody    # si està disponible
    # alternativa: sudo podman run -d --name prosody -p 5222:5222 -p 5269:5269 \
    #   -v prosody-data:/var/lib/prosody prosodyim/prosody
    ```

```lua title="/etc/prosody/prosody.cfg.lua (fragment)"
admins = { "admin@asix2.lan" }

c2s_require_encryption = true
s2s_require_encryption = true
s2s_secure_auth = false            -- true en producció amb certificats vàlids
allow_registration = false         -- els comptes els crea l'administrador
authentication = "internal_hashed"

modules_enabled = {
    "roster"; "saslauth"; "tls"; "disco"; "carbons"; "pep";
    "mam";          -- historial al servidor
    "smacks";       -- gestió de connexions mòbils
    "ping"; "register"; "admin_shell";
}

VirtualHost "asix2.lan"
    ssl = {
        key = "/etc/prosody/certs/asix2.lan.key";
        certificate = "/etc/prosody/certs/asix2.lan.crt";
    }

Component "conference.asix2.lan" "muc"
    modules_enabled = { "muc_mam" }
    restrict_room_creation = "local"
```

```bash
sudo prosodyctl check config
sudo prosodyctl cert generate asix2.lan            # autosignat (o: prosodyctl --root cert import /etc/letsencrypt/live)
sudo prosodyctl adduser anna@asix2.lan
sudo prosodyctl adduser pere@asix2.lan
sudo systemctl restart prosody
sudo prosodyctl check connectivity                 # comprova DNS i ports
```

### Clients

| Tipus | Clients |
| --- | --- |
| Gràfics | **Gajim** (Linux/Windows), **Dino**, Pidgin, Conversations / Monocles (Android), Monal (iOS) |
| Text | **Profanity**, `mcabber`, `poezio` |
| Web | Converse.js, Movim |

```text
# Profanity
/connect anna@asix2.lan
/roster add pere@asix2.lan
/msg pere@asix2.lan Hola!
/join sala@conference.asix2.lan
/omemo gen                       # claus OMEMO per al xifratge d'extrem a extrem
```

## 3. Servei de notícies (Usenet)

### Característiques

- Els missatges (*articles*) s'organitzen en **grups jeràrquics**: `comp.os.linux.networking`,
  `es.comp.os.linux`, i els propis com `asix2.general`.
- Els servidors s'intercanvien els articles (**alimentació** o *feed*), com una mena de difusió entre servidors.
- Cada article té **capçaleres** semblants al correu (`From`, `Newsgroups`, `Subject`, `Message-ID`, `References`).
- Grups **moderats** (un moderador aprova els articles) o lliures.
- Els articles **caduquen** al servidor (*expire*).

**NNTP** fa servir el port **119** i **563** amb TLS (NNTPS). Ordres: `LIST`, `GROUP`,
`ARTICLE`, `POST`.

### Servidor INN2

=== "Ubuntu 26.04"

    ```bash
    sudo apt install inn2
    sudo ufw allow 119,563/tcp
    ```

=== "AlmaLinux 10 (ampliació)"

    INN no és als repositoris base: es fa servir un contenidor o es compila.

| Fitxer (`/etc/news/`) | Funció |
| --- | --- |
| `inn.conf` | Configuració general (`domain`, `pathhost`, `organization`) |
| `readers.conf` | Qui pot llegir i publicar (autenticació i accés) |
| `incoming.conf` / `newsfeeds` | Intercanvi amb altres servidors |
| `expire.ctl` | Temps de caducitat dels articles |

```text title="/etc/news/readers.conf (accés de lectura i publicació per a la xarxa local)"
auth "lan" {
    hosts: "192.168.150.0/24, localhost"
    default: "<lan>"
}
access "lan" {
    users: "<lan>"
    newsgroups: "*"
    access: RP           # R = llegir, P = publicar (A permetria aprovar articles als grups moderats)
}
```

```bash
sudo ctlinnd newgroup asix2.general y admin            # grup lliure
sudo ctlinnd newgroup asix2.avisos m admin             # grup moderat
sudo ctlinnd checkfile && sudo systemctl restart inn2
```

Clients: **Thunderbird** (compte de grups de notícies), **slrn** i `tin` (text), Pan (gràfic).

**leafnode** és una alternativa molt més senzilla a INN per a pocs usuaris: un servidor NNTP local
que pot recollir grups d'un servidor extern i servir-ne de propis.

## 4. Llistes de distribució

### Conceptes

Un gestor de llistes rep el correu enviat a l'adreça de la llista i el reenvia a tots els
subscriptors, gestionant altes, baixes, moderació i arxiu.

<figure markdown="span">
  [![El gestor comprova, modera, afegeix capçaleres i reparteix una còpia a cada subscriptor](assets/images/llista-distribucio.svg){ width="800" loading=lazy }](assets/images/llista-distribucio.svg)
  <figcaption>Què fa el gestor entre el correu d'Anna i les quatre bústies.</figcaption>
</figure>

**Tipus de llista:**

| Tipus | Qui pot enviar | Exemple |
| --- | --- | --- |
| **Anunci** (*announce-only*) | Només els propietaris o moderadors | Butlletí del centre |
| **Discussió** | Tots els membres | Llista de l'equip docent |
| **Moderada** | Tothom, però un moderador aprova cada missatge | Llista pública amb control |
| Oberta | Qualsevol, sigui membre o no | Llista de suport |

**Modes d'accés i subscripció:**

- **Oberta**: qualsevol es pot subscriure (amb confirmació per correu, per evitar subscripcions falses).
- **Amb aprovació**: el propietari accepta cada sol·licitud.
- **Tancada**: només l'administrador afegeix membres.
- **Per invitació**: el propietari envia una invitació i la persona l'accepta.
- **Arxiu** públic, privat (només membres) o desactivat.
- Opcions per membre: rebre cada missatge o un **resum** (*digest*), pausar la recepció.

### Mailman 3

Mailman 3 té tres parts: **Core** (gestiona les llistes), **Postorius** (interfície web
d'administració i subscripció) i **HyperKitty** (arxiu web).

=== "Ubuntu 26.04"

    ```bash
    sudo apt install mailman3-full     # inclou Postorius i HyperKitty
    ```

=== "AlmaLinux 10 (ampliació)"

    Es recomana el contenidor oficial `docker-mailman` amb Podman.

Integració amb Postfix (el gestor genera els mapes de transport):

```ini title="/etc/postfix/main.cf (afegir)"
transport_maps    = hash:/var/lib/mailman3/data/postfix_lmtp
local_recipient_maps = proxy:unix:passwd.byname $alias_maps hash:/var/lib/mailman3/data/postfix_lmtp
relay_domains     = hash:/var/lib/mailman3/data/postfix_domains
```

```bash
sudo -u list mailman create equip@asix2.lan --owner admin@asix2.lan
sudo -u list mailman members -a nous_membres.txt equip@asix2.lan   # un correu per línia
sudo -u list mailman lists
```

La resta (tipus de llista, moderació, polítiques de subscripció) es configura a Postorius,
normalment a `https://servidor/mailman3/`.

!!! tip "Alternativa senzilla"
    Per a una llista interna petita n'hi ha prou amb un **àlies de grup** a `/etc/aliases`
    (`equip: anna, pere, joan`), però no té subscripció, moderació ni arxiu.

## 5. Comptes d'usuari i verificació de l'accés

| Servei | Creació del compte | Verificació |
| --- | --- | --- |
| XMPP | `prosodyctl adduser` (o LDAP) | Connexió amb Gajim i Profanity, missatge entre dos usuaris, entrada a una sala |
| Notícies | Accés per IP o usuari a `readers.conf` | Llistar grups i publicar un article des de Thunderbird i `slrn` |
| Llistes | Subscripció per web o correu | Enviar a la llista i comprovar que arriba a tots; provar un missatge d'un no membre a una llista moderada |

```bash
ss -tlpn | grep -E ':(5222|5269|119|563)'
sudo journalctl -u prosody -f
sudo tail -f /var/log/news/news.notice
sudo tail -f /var/log/mailman3/mailman.log
```

## Autoavaluació

??? question "Què vol dir que XMPP és federat?"
    Que servidors diferents s'interconnecten (port 5269), de manera que usuaris de dominis diferents es poden comunicar, com passa amb el correu.

??? question "Quina diferència hi ha entre una llista d'anunci i una de discussió?"
    A la d'anunci només poden enviar els propietaris o moderadors; a la de discussió hi pot escriure qualsevol membre.

??? question "Per què una llista oberta demana confirmació de la subscripció?"
    Per evitar que algú subscrigui adreces d'altres persones sense el seu consentiment.

??? question "En què es diferencien les notícies (NNTP) d'una llista de correu?"
    Les notícies es desen en servidors i l'usuari les consulta quan vol; la llista envia una còpia de cada missatge a la bústia de cada subscriptor.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 6.1 Descriu els serveis de missatgeria instantània, notícies i llistes de distribució. | 1, 2, 3, 4 |
| 6.2* Instal·la i configura el servei de missatgeria instantània (mòdul Jabber/XMPP de Zentyal). | 2 |
| 6.3 Utilitza clients gràfics i de text de missatgeria instantània. | 2 |
| 6.4 Instal·la i configura el servei de notícies. | 3 |
| 6.5 Instal·la i configura el servei de llistes de distribució. | 4 |
| 6.6 Determina el tipus de llista i els modes d'accés permesos. | 4 |
| 6.7 Crea comptes d'usuari verificant-ne l'accés als serveis de missatgeria instantània, notícies i llistes de distribució. | 5 |
| 6.8 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús dels serveis de missatgeria instantània, notícies i llistes de distribució. | Informe de la pràctica (D) |
