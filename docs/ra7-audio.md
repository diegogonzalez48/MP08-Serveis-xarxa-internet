# RA7 · Serveis d'àudio

> **RA7.** Administra serveis d'àudio identificant les necessitats de distribució i adaptant els formats.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra7.md).

!!! abstract "A7 · Serveis d'àudio i telefonia IP (7 h)"
    - **Pt7.1** FreePBX 17 (Debian 12) a la zona taronja amb un mínim de 2 extensions: softphone, telèfon Cisco (amb obertura de ports o VPN) i bústia de veu.
    - **Pt7.2** Captura d'una trucada amb Wireshark i reproducció del flux RTP.
    - **Pt7.3** Emissora amb Icecast i Liquidsoap; clients VLC i mpv i reproductor HTML5; conversió de formats amb ffmpeg.
    - **Pt7.4** Podcast RSS 2.0 al lloc virtual, validació W3C i subscripció amb AntennaPod.
    - **Opcional** FreePBX a casa amb una troncal real.

## 1. Àudio digital

Per digitalitzar el so (una ona contínua) es fan dues operacions:

- **Mostreig**: prendre mostres a una freqüència fixa. Segons el **teorema de Nyquist**, cal mostrejar
  com a mínim al doble de la freqüència més alta que es vol conservar. L'oïda arriba a uns 20 kHz →
  44,1 kHz (CD) o 48 kHz (vídeo). La veu telefònica (fins a 3,4 kHz) es mostreja a 8 kHz.
- **Quantificació**: cada mostra es desa amb un nombre de bits (**profunditat**): 16 bits (CD),
  24 bits (estudi). Més bits = més rang dinàmic.

**Taxa de bits** sense comprimir = freqüència × bits × canals.
CD: 44.100 × 16 × 2 = **1.411 kbit/s** (~10 MB per minut). Per això cal comprimir.

## 2. Formats i còdecs

Cal distingir el **còdec** (algorisme que comprimeix) del **contenidor** (fitxer que guarda el
flux i les metadades).

| Còdec | Compressió | Ús típic | Contenidor / extensió |
| --- | --- | --- | --- |
| **PCM** | Cap | Edició, estudi | WAV, AIFF |
| **FLAC** | Sense pèrdua (~50–60 %) | Arxiu, música d'alta qualitat | `.flac` |
| ALAC | Sense pèrdua | Ecosistema Apple | `.m4a` |
| **MP3** | Amb pèrdua (model psicoacústic) | Compatibilitat universal, podcasts | `.mp3` |
| **AAC** | Amb pèrdua, millor que MP3 al mateix bitrate | Streaming, YouTube, Apple | `.m4a`, MP4, ADTS |
| **Opus** | Amb pèrdua, molt eficient de 6 a 510 kbit/s | VoIP, WebRTC, streaming, Discord | `.opus` (Ogg), WebM |
| Vorbis | Amb pèrdua | Jocs, streaming lliure | `.ogg` |
| **G.711** (µ-law/A-law) | Mínima, 64 kbit/s | Telefonia IP | RTP |
| G.722 | 64 kbit/s, banda ampla (HD voice) | Telefonia IP | RTP |
| G.729 | 8 kbit/s | Telefonia amb poc ample de banda | RTP |

**Amb pèrdua** vs **sense pèrdua**: els còdecs amb pèrdua eliminen la informació que l'oïda
percep menys i no es pot recuperar. Convertir d'un format amb pèrdua a un altre amb pèrdua
(transcodificació) degrada la qualitat; sempre que es pugui, parteix de l'original sense pèrdua.

**CBR** (taxa constant) és previsible per a streaming en directe; **VBR** (variable) dona millor
qualitat per a la mateixa mida en fitxers.

### Conversió amb FFmpeg

```bash
ffprobe entrevista.wav                                     # informació: còdec, freqüència, canals
ffmpeg -i entrevista.wav -c:a libmp3lame -b:a 128k entrevista.mp3
ffmpeg -i entrevista.wav -c:a libopus -b:a 64k entrevista.opus     # veu: 32–64k és suficient
ffmpeg -i concert.wav -c:a flac concert.flac
ffmpeg -i entrevista.wav -ar 8000 -ac 1 -c:a pcm_mulaw avis.wav    # per a centraleta (G.711)
ffmpeg -i entrada.mp3 -af loudnorm=I=-16:TP=-1.5 sortida.mp3       # normalitza el volum (podcast)
```

Altres eines: **Audacity** (edició gràfica), `sox`, `lame`, `opusenc`.

## 3. Distribució d'àudio: necessitats i tècniques

Preguntes per triar la solució: és **en directe** o **sota demanda**? Quants oients simultanis?
Quin ample de banda tenen? Cal interacció (bidireccional, com una trucada) o només difusió?

| Tècnica | Descripció | Exemple |
| --- | --- | --- |
| **Descàrrega** | El fitxer es baixa sencer i es reprodueix després | Podcast descarregat |
| **Descàrrega progressiva** | Es reprodueix mentre es baixa (HTTP) | MP3 enllaçat en un web |
| **Streaming en directe** | Flux continu; tots els oients escolten el mateix moment | Ràdio per internet (Icecast) |
| **Streaming adaptatiu** | Fragments a diverses qualitats; el client tria segons la xarxa | HLS, MPEG-DASH (Spotify, plataformes) |
| **Temps real bidireccional** | Latència mínima (< 150 ms) | VoIP, WebRTC |

| Protocol | Transport | Ús |
| --- | --- | --- |
| HTTP / ICY | TCP | Icecast, Shoutcast |
| **HLS** / DASH | HTTP | Streaming adaptatiu |
| **RTP** + RTCP | UDP | Veu i vídeo en temps real |
| RTSP | TCP | Control de fluxos (càmeres) |
| **SIP** | UDP/TCP 5060, TLS 5061 | Senyalització de trucades VoIP |

**Unidifusió** (un flux per oient: el consum d'ample de banda creix amb els oients) vs
**multidifusió** (un sol flux que la xarxa replica; només a xarxes que la suporten, com una LAN o IPTV).

Ample de banda necessari ≈ bitrate × oients simultanis. 100 oients a 128 kbit/s ≈ 12,8 Mbit/s de sortida.

## 4. Servidor de streaming: Icecast

Icecast rep un flux d'una **font** (*source client*) i el reparteix als **oients** per HTTP. Cada
flux es publica en un **punt de muntatge** (`/radio.ogg`).

```text
 Font (ffmpeg, Liquidsoap, BUTT, Mixxx) ──► Icecast :8000 /radio.ogg ──► oients (VLC, navegador, mpv)
```

=== "Ubuntu 26.04"

    ```bash
    sudo apt install icecast2        # l'assistent demana les contrasenyes
    sudo ufw allow 8000/tcp
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo dnf install epel-release && sudo dnf install icecast    # o contenidor amb Podman
    sudo systemctl enable --now icecast
    ```

```xml title="/etc/icecast2/icecast.xml (fragment)"
<limits>
    <clients>100</clients>
    <sources>2</sources>
</limits>
<authentication>
    <source-password>FontSecreta</source-password>
    <admin-user>admin</admin-user>
    <admin-password>AdminSecret</admin-password>
</authentication>
<hostname>radio.asix2.lan</hostname>
<listen-socket>
    <port>8000</port>
</listen-socket>
<mount>
    <mount-name>/radio.ogg</mount-name>
    <max-listeners>50</max-listeners>
    <public>0</public>
</mount>
```

Enviar una font:

```bash
# Un fitxer en bucle, en Opus
ffmpeg -re -stream_loop -1 -i musica.flac -c:a libopus -b:a 96k \
  -content_type audio/ogg -f ogg icecast://source:FontSecreta@radio.asix2.lan:8000/radio.ogg

# Micròfon en directe, en MP3
ffmpeg -f pulse -i default -c:a libmp3lame -b:a 128k \
  -content_type audio/mpeg -f mp3 icecast://source:FontSecreta@radio.asix2.lan:8000/directe.mp3
```

Per a una ràdio amb llista de reproducció, programació horària i *fallback* es fa servir
**Liquidsoap** o `ezstream`. Escoltar: `mpv http://radio.asix2.lan:8000/radio.ogg`, VLC
(*Mitjà → Obre un flux de xarxa*) o directament el navegador. Estat i estadístiques:
`http://radio.asix2.lan:8000/admin/`.

### Àudio al navegador (HTML5)

L'etiqueta `<audio>` reprodueix àudio en una pàgina web sense connectors. Serveix tant per a un
fitxer com per a un flux en directe d'Icecast:

```html
<!-- Episodi del podcast, amb format alternatiu -->
<audio controls preload="metadata">
  <source src="podcast/ep1.opus" type="audio/ogg; codecs=opus">
  <source src="podcast/ep1.mp3"  type="audio/mpeg">
  El teu navegador no admet l'element audio.
</audio>

<!-- Ràdio en directe des d'Icecast -->
<audio controls src="http://radio.asix2.lan:8000/radio.ogg"></audio>
```

| Atribut | Funció |
| --- | --- |
| `controls` | Mostra els botons de reproducció |
| `autoplay` | Reprodueix en carregar (els navegadors el bloquegen si no és `muted`) |
| `loop` | Repeteix |
| `preload` | `none`, `metadata` o `auto` |

El navegador fa servir el primer `<source>` que sap reproduir. Formats amb suport universal:
**MP3**, **AAC** i **Opus**; WAV també funciona però ocupa molt.

## 5. Sindicació i subscripció: podcasts

Un **podcast** és una sèrie d'episodis d'àudio publicada amb un canal **RSS 2.0**. L'usuari
s'hi **subscriu** amb una aplicació (AntennaPod, Apple Podcasts, gPodder…), que consulta el canal
periòdicament i descarrega els episodis nous. La clau és l'etiqueta `<enclosure>`.

```xml title="/var/www/intranet/podcast/feed.xml"
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>ASIX2 Ràdio</title>
    <link>https://intranet.asix2.lan/podcast/</link>
    <description>Podcast del grup ASIX2</description>
    <language>ca</language>
    <itunes:image href="https://intranet.asix2.lan/podcast/portada.jpg"/>
    <item>
      <title>Episodi 1: Què és el DNS?</title>
      <description>Explicació del funcionament del DNS.</description>
      <pubDate>Fri, 04 Dec 2026 10:00:00 +0100</pubDate>
      <guid isPermaLink="false">asix2-ep1</guid>
      <enclosure url="https://intranet.asix2.lan/podcast/ep1.mp3"
                 length="14680064" type="audio/mpeg"/>
      <itunes:duration>00:15:20</itunes:duration>
    </item>
  </channel>
</rss>
```

- `length` és la mida en bytes (`stat -c %s ep1.mp3`); `type` és el tipus MIME.
- El servidor web ha de servir el fitxer amb el tipus MIME correcte i admetre peticions de rang
  (`Accept-Ranges`) perquè el client pugui avançar dins de l'episodi.
- Valida el canal amb el [validador de canals del W3C](https://validator.w3.org/feed/) abans de publicar-lo.
- Prova la subscripció amb una aplicació de podcasts com **AntennaPod** (Android) o gPodder.

## 6. Veu sobre IP (VoIP)

Una trucada VoIP separa:

- **Senyalització** (establir, modificar i penjar la trucada): **SIP** (`INVITE`, `180 Ringing`,
  `200 OK`, `ACK`, `BYE`). El cos dels missatges SIP porta **SDP**, que negocia còdecs i ports.
- **Mitjà** (la veu): **RTP** sobre UDP, normalment en un rang de ports alts (10000–20000).

<figure markdown="span">
  [![SIP fa sonar i despenjar; la veu va a part per RTP](assets/images/voip-trucada.svg){ width="800" loading=lazy }](assets/images/voip-trucada.svg)
  <figcaption>Dos camins diferents: per això pot sonar i no sentir-se res.</figcaption>
</figure>

Una **centraleta IP** (PBX) com **Asterisk** (o FreePBX, que en dona una interfície web) registra
**extensions**, encamina trucades, i ofereix bústia de veu, cues i IVR.

```ini title="/etc/asterisk/pjsip.conf (dues extensions)"
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0:5060

[101]
type=endpoint
context=interns
disallow=all
allow=opus,g722,ulaw
auth=101-auth
aors=101
[101-auth]
type=auth
auth_type=userpass
username=101
password=Clau101Segura
[101]
type=aor
max_contacts=1
; ... el mateix per a la 102
```

```ini title="/etc/asterisk/extensions.conf"
[interns]
exten => _1XX,1,Dial(PJSIP/${EXTEN},20)
 same => n,VoiceMail(${EXTEN}@default)
 same => n,Hangup()
```

Per connectar la centraleta amb la xarxa telefònica pública es configura una **troncal SIP**
amb el proveïdor (un `endpoint`, un `registration` i un `identify` a `pjsip.conf` amb les dades
que dona l'operador).

Clients (*softphones*): Linphone, MicroSIP, Zoiper o telèfons IP físics. Verificació:
`asterisk -rvvv` → `pjsip show endpoints`, i Wireshark amb *Telephony → VoIP Calls* per veure el
flux SIP i reproduir l'RTP.

### FreePBX 17

**FreePBX** és una interfície web per administrar Asterisk sense editar fitxers a mà. La versió 17
s'instal·la sobre **Debian 12** amb l'script oficial de Sangoma, en una màquina virtual pròpia.

1. **Extensions**: *Applications → Extensions → Add Extension → PJSIP*. Número (101), nom i
   contrasenya (*secret*). Activa la **bústia de veu**. Prem **Apply Config**.
2. **Softphone** (Linphone o MicroSIP): servidor = IP de FreePBX, usuari = número d'extensió,
   contrasenya = *secret*. L'estat ha de passar a *registrat*.
3. **Telèfon IP Cisco**: necessita firmware SIP i la seva configuració per TFTP. El servidor TFTP
   s'anuncia per DHCP amb l'opció 150 ([RA2](ra2-dhcp.md#opcions-per-a-telefons-ip)).
4. **Tallafoc**: SIP (5060/UDP) i RTP (10000–20000/UDP). Entre zones d'IPFire o des de casa,
   obertura de ports o, millor, una **VPN**.
5. **Troncal** (opcional): connecta la centraleta amb un operador per trucar a la xarxa pública.

**Capturar una trucada.** Amb Wireshark a la interfície de FreePBX, fes una trucada entre dues
extensions. A *Telephony → VoIP Calls* apareix la trucada; *Flow Sequence* mostra els missatges
SIP i *Play Streams* reprodueix la veu del flux RTP: sense SRTP, la conversa es pot escoltar.

**Qualitat de servei (QoS).** La veu és sensible a la **latència** (< 150 ms), al **jitter**
(variació del retard) i a la **pèrdua de paquets** (< 1 %). Es fan servir VLAN de veu i
marcatge DSCP **EF** per prioritzar-la a la xarxa.

## 7. Seguretat

- Contrasenyes de font i d'administració d'Icecast fortes; panell d'administració limitat per IP o darrere d'HTTPS (proxy invers).
- Límit d'oients i de fonts per evitar l'esgotament de l'ample de banda.
- SIP: contrasenyes robustes (els escàners de SIP són constants a Internet), **Fail2ban**, no
  exposar el 5060 si no cal, **SIP sobre TLS** (5061) i **SRTP** per xifrar la veu.
- Respecte dels drets d'autor del contingut difós.

## Autoavaluació

??? question "Per què la telefonia mostreja a 8 kHz i la música a 44,1 o 48 kHz?"
    Per Nyquist: la veu telefònica arriba a uns 3,4 kHz (n'hi ha prou amb 8 kHz), mentre que la música cobreix fins a uns 20 kHz.

??? question "Quina diferència hi ha entre un còdec i un contenidor?"
    El còdec és l'algorisme de compressió (Opus, AAC); el contenidor és el format del fitxer que guarda el flux i les metadades (Ogg, MP4).

??? question "Quina etiqueta d'un RSS converteix un canal en un podcast?"
    `<enclosure>`, que enllaça el fitxer d'àudio amb la seva mida i tipus MIME.

??? question "Quina diferència hi ha entre SIP i RTP?"
    SIP fa la senyalització (establir i penjar la trucada); RTP transporta la veu.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 7.1* Descriu la funcionalitat del servei d'àudio (streaming i telefonia IP). | 1, 3, 6 |
| 7.2* Instal·la i configura un servidor de distribució d'àudio (Icecast i centraleta VoIP FreePBX). | 4, 6 |
| 7.3* Instal·la i configura el client per a l'accés al servidor d'àudio (reproductors, softphone i telèfon IP). | 4, 6 |
| 7.4* Reconeix i utilitza formats d'àudio digital (inclosos els còdecs de veu G.711, G.722 i Opus). | 1, 2 |
| 7.5 Utilitza eines de reproducció d'àudio en el client. | 2, 4 |
| 7.6 Utilitza serveis d'àudio a través del navegador. | 4, 5 |
| 7.7 Utilitza tècniques de sindicació i subscripció d'àudio. | 5 |
| 7.8 Elabora documentació relativa a la instal·lació i administració del servidor d'àudio. | Informe de la pràctica (D) |
