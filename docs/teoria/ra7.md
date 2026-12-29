# 7. Instal·lació i administració del servei d'àudio

> **RA7.** Administra serveis d'àudio identificant-ne les necessitats de distribució i adaptant els formats.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    La telefonia IP no apareix als continguts orientatius, però és el servei d'àudio més present a les empreses: es
    tracta als complements. La pràctica amb Icecast, Liquidsoap i FreePBX és a la
    [guia del laboratori de l'RA7](../ra7-audio.md).

## Introducció: funcionalitat del servei d'àudio

Un servei d'àudio permet **distribuir so per la xarxa** a un o molts oients (criteri 7.1). Segons la necessitat de
distribució, es distingeixen:

| Necessitat | Descripció | Exemples | Requisits |
| --- | --- | --- | --- |
| **Descàrrega** | L'usuari descarrega el fitxer i l'escolta després | Pòdcast, música comprada | Servidor web o de fitxers |
| **Descàrrega progressiva** | Es comença a reproduir mentre es descarrega | Àudio incrustat en una pàgina | Servidor web amb peticions per rangs |
| **Transmissió a la carta** (VoD) | Es reprodueix sense guardar-lo; es pot avançar i retrocedir | Plataformes de música | Servidor de *streaming* o HTTP adaptatiu |
| **Transmissió en directe** | Tots els oients escolten el mateix moment | Ràdio per Internet, retransmissió d'un acte | Servidor de *streaming* i una font en directe |
| **Comunicació bidireccional** | Conversa en temps real | Telefonia IP, videoconferència | Latència molt baixa (< 150 ms) |

Cada cas té requisits diferents de **latència**, **amplada de banda** i **qualitat**. Una ràdio pot tenir uns segons
de retard sense problemes; una trucada, no.

## 7.1 Formats d'àudio

### Digitalització del so

El so és una ona contínua; per guardar-lo cal **digitalitzar-lo** (criteri 7.4):

- **Freqüència de mostratge**: quantes mostres per segon. Pel teorema de Nyquist, ha de ser com a mínim el doble de la
  freqüència més alta que es vol reproduir. L'oïda humana arriba a uns 20 kHz; per això el CD fa servir **44,1 kHz**,
  i el vídeo i el so professional, **48 kHz**. La telefonia clàssica només transmet fins a 3,4 kHz i fa servir **8 kHz**.
- **Profunditat de bits**: precisió de cada mostra (16 bits al CD, 24 bits en producció). Més bits, més marge dinàmic.
- **Canals**: mono (1), estèreo (2), envolvent (5.1, 7.1) i formats d'objectes (Dolby Atmos).

El **flux de bits** (*bitrate*) sense comprimir és: mostratge × bits × canals. Per a un CD:
44 100 × 16 × 2 = **1 411 kbit/s**, uns 10 MB per minut. Per distribuir-lo per la xarxa, cal comprimir.

### Còdecs i contenidors

Un **còdec** (codificador-descodificador) és l'algorisme que comprimeix l'àudio. Un **contenidor** és el format del
fitxer que el guarda, amb metadades (títol, autor, caràtula). Són coses diferents: un fitxer `.ogg` pot portar Vorbis o
Opus; un `.m4a` porta AAC o ALAC.

| Tipus | Còdecs | Característiques |
| --- | --- | --- |
| **Sense comprimir** | PCM (contenidors WAV, AIFF) | Màxima qualitat, molt d'espai; edició |
| **Sense pèrdua** | FLAC, ALAC | Redueix un 40–60 % i permet recuperar l'original exacte; arxiu i música d'alta qualitat |
| **Amb pèrdua** | MP3, AAC, Vorbis, **Opus** | Elimina el que l'oïda no percep (model psicoacústic); 10–20 vegades més petits |

| Còdec | Flux típic | Ús | Observacions |
| --- | --- | --- | --- |
| **MP3** (MPEG-1 Layer III) | 128–320 kbit/s | Universal | Patents caducades el 2017; compatible amb tot |
| **AAC** (i HE-AAC) | 64–256 kbit/s | Streaming, mòbils, vídeo | Millor que MP3 al mateix flux; estàndard d'Apple i de la TV |
| **Vorbis** | 96–320 kbit/s | Jocs, ràdios lliures | Lliure; superat per Opus |
| **Opus** (RFC 6716) | 6–510 kbit/s | Veu i música, temps real, web | Lliure, latència molt baixa; el còdec de WebRTC i de moltes aplicacions de veu |
| **FLAC** | 700–1 100 kbit/s (CD) | Arxiu, alta fidelitat | Lliure, sense pèrdua |
| **G.711** (llei µ i llei A) | 64 kbit/s | Telefonia | Sense compressió real; màxima compatibilitat |
| **G.722** | 64 kbit/s | Telefonia de banda ampla (*HD voice*) | Fins a 7 kHz |
| **G.729** | 8 kbit/s | Telefonia amb poca amplada de banda | Abans amb patents |

Paràmetres de codificació:

- **CBR** (flux constant): mida i amplada de banda previsibles; adequat per a *streaming* en directe.
- **VBR** (flux variable): dona més bits als passatges complexos; millor qualitat per a la mateixa mida mitjana.

### Metadades i conversió

Els fitxers porten **etiquetes**: ID3 (MP3), Vorbis comments (Ogg, FLAC), àtoms MP4 (AAC). Inclouen títol, artista,
àlbum, caràtula i, als pòdcasts, capítols.

L'eina de referència per convertir formats és **FFmpeg**:

```bash
# Informació d'un fitxer: còdec, mostratge, canals, flux
ffprobe -hide_banner entrevista.wav

# WAV → MP3 de qualitat variable alta
ffmpeg -i entrevista.wav -c:a libmp3lame -q:a 2 entrevista.mp3

# WAV → Opus a 64 kbit/s per a veu (contenidor Ogg)
ffmpeg -i entrevista.wav -c:a libopus -b:a 64k entrevista.opus

# Normalitzar el volum percebut (EBU R128) abans de publicar
ffmpeg -i entrevista.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 entrevista_norm.wav
```

**Sonoritat**: les plataformes normalitzen el volum percebut, mesurat en **LUFS**. Per a pòdcasts es recomana
al voltant de −16 LUFS (estèreo) i −19 LUFS (mono); per a la ràdio europea, −23 LUFS (EBU R128).

## 7.2 Servidors de streaming

### Conceptes

Un servidor de *streaming* rep el so d'una **font** i el distribueix a molts **oients** en temps real (criteri 7.2):

```text
 Font (programa de directe o            Servidor de streaming            Oients
 automatitzador de llistes)             (punts de muntatge)
  ┌───────────────┐  envia flux         ┌──────────────────┐    HTTP     ┌──────────────┐
  │ Liquidsoap,   │────────────────────▶│ /radio.mp3       │────────────▶│ Navegador    │
  │ BUTT, Mixxx   │  (usuari i contr.)  │ /radio.opus      │────────────▶│ VLC, mòbil   │
  └───────────────┘                     └──────────────────┘────────────▶│ Altaveu IP   │
                                                                         └──────────────┘
```

- **Font** (*source client*): codifica l'àudio i l'envia al servidor autenticant-se. Pot ser un programa de
  directe (BUTT, Mixxx, OBS) o un **automatitzador** que reprodueix llistes i fa transicions (Liquidsoap, AzuraCast).
- **Punt de muntatge** (*mount point*): cada flux té el seu camí, amb el seu format i qualitat. Es poden oferir
  diversos punts amb qualitats diferents (128 kbit/s i 48 kbit/s per a mòbils).
- **Oients**: es connecten per HTTP; el servidor els envia el flux de manera contínua.
- **Relés**: un servidor pot replicar el flux d'un altre per repartir la càrrega.
- **Punt de reserva** (*fallback*): si la font principal cau, els oients passen automàticament a un altre punt
  (música enllaunada) sense desconnectar-se.

### Protocols de streaming

| Protocol | Transport | Ús | Latència |
| --- | --- | --- | --- |
| **HTTP progressiu** (Icecast/Shoutcast) | TCP, HTTP | Ràdio per Internet | 2–10 s |
| **HLS** (Apple, RFC 8216) | HTTP, segments de pocs segons i una llista `.m3u8` | Àudio i vídeo a gran escala, CDN | 6–30 s (LL-HLS: ~2 s) |
| **MPEG-DASH** | HTTP, segments i manifest `.mpd` | Equivalent estàndard d'HLS | Similar |
| **RTSP/RTP** | RTP sobre UDP | Càmeres, sistemes professionals | Baixa |
| **WebRTC** | SRTP sobre UDP | Comunicació en temps real al navegador | < 0,5 s |
| **SRT** | UDP amb correcció d'errors | Contribució professional entre estudis | Baixa i fiable |

Els protocols basats en **HTTP amb segments** (HLS, DASH) s'han imposat perquè travessen tallafocs i aprofiten
les CDN i les memòries cau web. Permeten **transmissió adaptativa**: el reproductor canvia de qualitat segons la
connexió.

### Programari

| Servidor | Característiques |
| --- | --- |
| **Icecast** | Lliure (Xiph.org), HTTP, MP3/AAC/Ogg/Opus, punts de muntatge, relés, estadístiques |
| **Shoutcast** | Propietari, compatible amb el mateix model de font |
| **AzuraCast** | Plataforma completa sobre Icecast i Liquidsoap amb interfície web |
| **MediaMTX**, **Nginx RTMP** | Servidors multiprotocol (RTSP, RTMP, HLS, WebRTC, SRT) |

Configuració típica d'un servidor Icecast: límits (oients màxims, fonts), contrasenyes separades per a fonts,
relés i administració, punts de muntatge amb metadades, i accés a les estadístiques per a l'administrador.

### Dimensionament

L'amplada de banda de sortida creix amb els oients:

> Amplada de banda = flux × oients simultanis.
> Exemple: 128 kbit/s × 200 oients = 25,6 Mbit/s, més un 10–15 % de capçaleres.

Per arribar a milers d'oients es reparteix la càrrega amb **relés** o es passa a HLS servit per una CDN.

## 7.3 Sindicació i subscripció d'àudio. *Podcast*

### Sindicació de continguts

La **sindicació** consisteix a publicar un **fil** (*feed*) amb la llista de continguts d'un lloc, en un format que
els programes poden llegir (criteri 7.7). L'usuari **se subscriu** al fil i el seu programa comprova periòdicament si
hi ha novetats.

| Format | Estàndard | Observacions |
| --- | --- | --- |
| **RSS 2.0** | Harvard (2003) | El format dels pòdcasts |
| **Atom** | RFC 4287 | Més rigorós; habitual en blogs i repositoris |
| **JSON Feed** | Especificació oberta | Alternativa en JSON |

### El pòdcast

Un **pòdcast** és una sèrie d'episodis d'àudio (o vídeo) distribuïda amb un fil **RSS** on cada element porta un
**adjunt** (`<enclosure>`) amb l'URL del fitxer. Les aplicacions de pòdcast descarreguen automàticament els episodis nous.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:podcast="https://podcastindex.org/namespace/1.0">
  <channel>
    <title>Serveis de xarxa en 10 minuts</title>
    <link>https://www.example.com/podcast/</link>
    <description>Càpsules sobre serveis de xarxa.</description>
    <language>ca</language>
    <itunes:image href="https://www.example.com/podcast/portada.jpg"/>
    <itunes:category text="Technology"/>
    <item>
      <title>Episodi 1: el DNS</title>
      <guid isPermaLink="false">serveis-xarxa-ep1</guid>
      <pubDate>Mon, 14 Dec 2026 08:00:00 +0100</pubDate>
      <enclosure url="https://www.example.com/podcast/ep1.mp3" length="9437184" type="audio/mpeg"/>
      <itunes:duration>612</itunes:duration>
      <podcast:transcript url="https://www.example.com/podcast/ep1.vtt" type="text/vtt"/>
    </item>
  </channel>
</rss>
```

Elements imprescindibles: títol i descripció del canal, imatge, idioma, i per a cada episodi un `guid` **únic i
estable** (si canvia, les aplicacions el tornen a descarregar), la data i l'`enclosure` amb URL, mida en octets i tipus
MIME. Les extensions `itunes:` les fan servir la majoria de directoris, i l'espai de noms `podcast:` afegeix
transcripcions, capítols i finançament.

Publicació:

1. Codificar l'episodi (MP3 per compatibilitat o AAC), normalitzar-ne el volum i omplir les metadades.
2. Pujar el fitxer i actualitzar el fil RSS al servidor web (servits per **HTTPS** i amb suport de peticions per
   rangs perquè es pugui avançar).
3. **Validar** el fil amb un validador.
4. Donar d'alta el fil als directoris (Apple Podcasts, Spotify, Podcast Index); només cal una vegada.

Per **subscriure's**, l'usuari afegeix l'URL del fil a una aplicació de pòdcasts o a un lector de fils, o ho fa des
del directori. Els navegadors no mostren els fils RSS directament: cal un lector o una aplicació.

## Complements (criteris sense contingut orientatiu específic)

### Client i reproducció

Els criteris 7.3 i 7.5 demanen configurar el client i utilitzar eines de reproducció:

| Eina | Tipus | Ús |
| --- | --- | --- |
| **VLC** | Gràfic, multiplataforma | Reprodueix gairebé qualsevol format i flux (Obrir ubicació de xarxa) |
| `mpv`, `ffplay` | Línia d'ordres | Proves ràpides d'un flux: `mpv https://radio.example.com/radio.mp3` |
| `mpg123`, `ogg123` | Línia d'ordres | Reproductors lleugers per a servidors |
| Llistes `.m3u` / `.pls` | Fitxers de text amb l'URL del flux | Obrir la ràdio amb un doble clic |
| Aplicacions de pòdcast | AntennaPod, Pocket Casts, Apple Podcasts | Subscripció i descàrrega automàtica |

Configurar el client vol dir conèixer l'URL del punt de muntatge, comprovar que el reproductor admet el còdec,
gestionar la memòria intermèdia (*buffer*) i, a la xarxa de l'empresa, el proxy.

### Àudio al navegador

El criteri 7.6 demana usar serveis d'àudio a través del navegador. HTML5 inclou l'element `<audio>`:

```html
<audio controls preload="none">
  <source src="https://radio.example.com/radio.opus" type="audio/ogg; codecs=opus">
  <source src="https://radio.example.com/radio.mp3" type="audio/mpeg">
  El vostre navegador no admet l'element audio.
</audio>
```

El navegador tria la primera font que pot reproduir. Per a HLS, els navegadors que no l'admeten de manera nativa
fan servir una biblioteca JavaScript (hls.js). Altres serveis per navegador: plataformes de pòdcasts i música, i
**WebRTC** per a comunicacions de veu sense instal·lar res. Cal tenir en compte que els navegadors **bloquegen la
reproducció automàtica** amb so fins que l'usuari interactua amb la pàgina.

### Telefonia IP (VoIP)

La veu sobre IP és el servei d'àudio bidireccional per excel·lència:

- **SIP** (RFC 3261, ports 5060 UDP/TCP i 5061 TLS) **estableix, modifica i tanca** les trucades. Els terminals
  (telèfons IP, aplicacions *softphone*) es **registren** a una centraleta amb usuari (extensió) i contrasenya.
- **SDP** descriu la sessió: quins còdecs, adreces i ports es faran servir.
- **RTP** (RFC 3550) transporta la **veu** per UDP, en ports alts (sovint 10000–20000), i **RTCP** n'informa de la
  qualitat. **SRTP** la xifra.
- La **centraleta IP** (Asterisk, i la interfície FreePBX que la gestiona) fa d'agent de registre, encamina les trucades
  amb un **pla de marcatge**, ofereix bústies de veu, cues, IVR (menús de veu) i connecta amb la xarxa telefònica
  mitjançant **troncals SIP** d'un operador.

Qualitat del servei: la veu és sensible a la **latència** (recomanat < 150 ms en un sentit), la **fluctuació**
(*jitter*) i la **pèrdua de paquets**. Es prioritza amb **QoS** (marcatge DSCP EF) i sovint en una **VLAN de veu**.
El **NAT** és el problema típic (veu en un sol sentit), que se soluciona amb STUN, configuració de l'adreça externa
a la centraleta o un SBC. La seguretat (fraus de trucades, força bruta contra extensions) es treballa a C037.

### Documentació del servei

El criteri 7.8 demana documentar la instal·lació i administració del servidor d'àudio: fluxos i punts de muntatge
(format, qualitat, URL), fonts i credencials (sense escriure-les al document), límits i dimensionament, URL del fil
del pòdcast i procediment de publicació d'episodis, reproductors recomanats i, si n'hi ha, extensions, troncals i
pla de marcatge de la telefonia.

## Aprofundiment

### El mateix àudio en cinc formats

Seixanta segons en estèreo a 48 kHz (tons sintètics amb una mica de soroll), codificats amb FFmpeg 8 (mides reals):

| Format | Tipus | Mida | Flux mitjà | Respecte del WAV |
| --- | --- | --- | --- | --- |
| WAV (PCM 16 bits) | Sense compressió | 11 520 078 B | 1 536 kbit/s | 100 % |
| FLAC | Sense pèrdua | 4 399 673 B | 587 kbit/s | 38 % |
| MP3 | Amb pèrdua | 1 441 196 B | 192 kbit/s | 12,5 % |
| AAC | Amb pèrdua | 973 934 B | 130 kbit/s | 8,5 % |
| Opus | Amb pèrdua | 502 705 B | 67 kbit/s | 4,4 % |

El WAV es calcula sense ordinador: 48 000 × 16 bits × 2 canals × 60 s = 92,16 Mbit = 11 520 000 B; els 78 bytes de més són la capçalera. A Opus se li
havien demanat 64 kbit/s i n'ha gastat 67: és de **flux variable** i s'adapta a la dificultat del so. La reducció de FLAC també depèn del contingut.

!!! warning "Mai de pèrdua a pèrdua"
    Convertir un MP3 a AAC suma els defectes de tots dos. S'arxiva l'original en FLAC o WAV i **cada** versió es genera des d'aquest original. Convertir un MP3 a
    FLAC ocupa més i no recupera res.

### El volum percebut

Dos fitxers amb el mateix pic poden sonar molt diferent. Per això es mesura la **sonoritat integrada** en LUFS (EBU R 128), en dues passades:

```bash
ffmpeg -i episodi.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=summary -f null -
```

```text
Input Integrated:    -27.6 LUFS
Input True Peak:     -22.8 dBTP
```

Aquest àudio està 11,6 dB per sota dels −16 LUFS habituals als pòdcasts (la radiodifusió europea fa servir −23). La segona passada aplica la correcció amb els
valors mesurats.

### Icecast pas a pas

```text
 font (micròfon, llista)  ──▶  Icecast  ──▶  oients
   butt, Liquidsoap, ffmpeg      /radio.opus      navegador, VLC
```

```bash
ffmpeg -re -i musica.flac -c:a libopus -b:a 96k -content_type audio/ogg \
       -f ogg icecast://source:********@radio.example.com:8000/radio.opus
curl -s -m 3 -D - -o /dev/null http://radio.example.com:8000/radio.opus     # Content-Type: audio/ogg
```

- `curl -I` no serveix per comprovar-ho: Icecast 2.5 respon `405` a les peticions `HEAD`. Per això es demana el flux tres segons.
- `-re` llegeix a velocitat real. Sense aquesta opció, FFmpeg enviaria tota la cançó en segons.
- La contrasenya de **font** només permet emetre; la d'**administració** és una altra i no s'ha de compartir amb els locutors.
- El **punt de muntatge de reserva** (*fallback mount*) passa els oients a una altra font si la principal cau, i els retorna quan torna.

### HTTP continu o HLS?

| | Icecast (HTTP continu) | HLS |
| --- | --- | --- |
| Retard | De segons a desenes de segons | Del mateix ordre o més: uns quants segments |
| Canvi de xarxa del mòbil | Es talla | El reproductor continua demanant segments |
| CDN | Calen relés | Fitxers corrents: qualsevol CDN |
| Metadades (títol) | Dins del flux | Possible, amb més feina |
| Oients al moment | El servidor ho sap | S'ha de deduir dels registres |

### Veu sobre IP: quant ocupa una trucada

Una trucada G.711 genera 64 kbit/s, però viatja en 50 paquets per segon amb capçaleres. Per cada paquet: 160 bytes de veu + 40 (IP, UDP i RTP) + 18
d'Ethernet = 218 bytes.

> 218 × 8 × 50 = **87,2 kbit/s** en cada sentit.

| Còdec | Càrrega per paquet | A Ethernet | Qualitat |
| --- | --- | --- | --- |
| G.711 | 160 B | 87,2 kbit/s | Telefònica |
| Opus a 24 kbit/s | 60 B | 47,2 kbit/s | Banda ampla |
| G.729 | 20 B | 31,2 kbit/s | Telefònica, comprimida |

Amb G.729 la veu s'ha comprimit vuit vegades, però el trànsit només es redueix a un terç: **les capçaleres pesen més que la veu**.

### Una trucada SIP, pas a pas

<figure markdown="span">
  [![SIP fa sonar i despenjar; la veu va a part per RTP](../assets/images/voip-trucada.svg){ width="800" loading=lazy }](../assets/images/voip-trucada.svg)
  <figcaption>Dos camins diferents: per això pot sonar i no sentir-se res.</figcaption>
</figure>

```text
 Anna (101)            Centraleta             Pau (102)
   │ INVITE + SDP ───────▶ │                      │
   │ ◀──────── 100 Trying  │ INVITE + SDP ──────▶ │
   │ ◀─────── 180 Ringing  │ ◀─────── 180 Ringing │  (sona)
   │ ◀────── 200 OK + SDP  │ ◀────── 200 OK + SDP │  (despenja)
   │ ACK ────────────────▶ │ ACK ───────────────▶ │
   │ ◀═════════════════ veu: RTP / SRTP ════════▶ │
   │ BYE ────────────────▶ │ BYE ───────────────▶ │
```

La senyalització (SIP) i la veu (RTP) van per camins i ports diferents. Per això una trucada pot **establir-se i no sentir-se**: SIP passa i RTP no.
L'adreça on s'espera la veu és dins de l'SDP (`c=IN IP4 …`). Si hi surt una adreça privada, l'altre extrem hi envia la veu i es perd.

### Taula de diagnòstic

| Símptoma | Prova | Causa probable |
| --- | --- | --- |
| La ràdio es talla cada pocs segons | Flux × oients contra la línia | Amplada de banda insuficient o CPU de la font |
| 404 al punt de muntatge | Pàgina d'estat d'Icecast | La font no està connectada |
| El navegador no reprodueix i VLC sí | Consola del navegador | Contingut HTTP dins d'una pàgina HTTPS, còdec o tipus MIME |
| El pòdcast no s'actualitza | Validador del fil, `guid`, data | `guid` repetit, XML mal format o data futura |
| Telèfon sense registrar (`401` o `403`) | Registre de la centraleta | Un primer `401` és normal (repte); si es repeteix, credencials |
| Veu en un sol sentit | SDP i captura de RTP | NAT o ports RTP filtrats |
| Veu entretallada | Fluctuació i pèrdua a RTCP | Falta de QoS o Wi-Fi saturada |

## Exercicis resolts

??? example "1. Dimensionar una ràdio"
    Una emissora ofereix 96 i 192 kbit/s. Preveu 400 oients: 70 % a la qualitat baixa. Quina línia necessita?

    280 × 96 = 26,88 Mbit/s; 120 × 192 = 23,04 Mbit/s; total 49,92 Mbit/s. Amb un 15 % de capçaleres, **57,4 Mbit/s** de pujada. En un mes emetent
    contínuament amb la meitat d'oients de mitjana: 24,96 Mbit/s × 2 592 000 s / 8 ≈ **8,1 TB** de trànsit.

??? example "2. Espai d'un pòdcast"
    40 episodis l'any de 45 minuts. Original en WAV estèreo a 48 kHz i 24 bits; publicació en MP3 a 128 kbit/s.

    Original: 48 000 × 24 × 2 = 2,304 Mbit/s → 777,6 MB per episodi, 31,1 GB l'any. Publicat: 43,2 MB per episodi, 1,73 GB l'any. Si cada episodi es descarrega
    2 000 vegades: 43,2 MB × 2 000 = 86,4 GB per episodi.

??? example "3. Troncal per a 20 trucades"
    Quina capacitat cal reservar per a 20 trucades G.711 simultànies?

    20 × 87,2 = **1,74 Mbit/s en cada sentit**. Es reserva a la QoS amb un petit marge (uns 2 Mbit/s) i es limita el nombre de trucades de la troncal:
    la trucada número 21 no ha de degradar les altres vint.

## Glossari

| Terme | Definició breu |
| --- | --- |
| Freqüència de mostratge | Mostres per segon en digitalitzar el so |
| Còdec | Algorisme de compressió i descompressió |
| Contenidor | Format de fitxer que guarda els fluxos i les metadades |
| CBR / VBR | Flux de bits constant / variable |
| Punt de muntatge | Camí d'un flux en un servidor de *streaming* |
| HLS / DASH | Transmissió per HTTP en segments |
| Fil (*feed*) | Llista de continguts en format RSS o Atom |
| Enclosure | Element del fil que enllaça el fitxer de l'episodi |
| SIP / RTP | Senyalització / transport de la veu en telefonia IP |
| LUFS | Unitat de sonoritat percebuda |

## Autoavaluació

??? question "1. Quin flux de bits té un àudio sense comprimir a 48 kHz, 24 bits i estèreo?"
    48 000 × 24 × 2 = 2 304 000 bit/s, és a dir, uns 2,3 Mbit/s.

??? question "2. Quin còdec triaríeu per a una aplicació de veu en temps real al navegador i per què?"
    Opus: és lliure, té una latència molt baixa, funciona bé amb pocs kbit/s i és el còdec obligatori de WebRTC.

??? question "3. Una ràdio té 300 oients a 96 kbit/s. Quina amplada de banda de sortida necessita aproximadament?"
    96 × 300 = 28 800 kbit/s, uns 29 Mbit/s, més un marge per a les capçaleres (uns 32–33 Mbit/s).

??? question "4. Per què és important que el `guid` d'un episodi no canviï?"
    Perquè les aplicacions identifiquen els episodis pel `guid`; si canvia, el consideren nou i el tornen a descarregar.

??? question "5. Quina diferència hi ha entre un còdec sense pèrdua i un amb pèrdua?"
    El sense pèrdua (FLAC) permet recuperar exactament l'original; el que té pèrdua (MP3, AAC, Opus) elimina
    informació que l'oïda percep poc i no es pot recuperar.

??? question "6. En una trucada IP se sent l'altra persona però ella no ens sent. Quina és la causa més habitual?"
    Un problema de NAT o de tallafoc amb el flux RTP: la senyalització SIP funciona, però la veu d'un dels dos
    sentits no arriba.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 7.1 Descriu la funcionalitat del servei d'àudio | Introducció i 7.2 |
| 7.2 Instal·la i configura un servidor de distribució d'àudio | 7.2 (teoria); laboratori |
| 7.3 Instal·la i configura el client per a l'accés al servidor d'àudio | Complements |
| 7.4 Reconeix i utilitza formats d'àudio digital | 7.1 |
| 7.5 Utilitza eines de reproducció d'àudio al client | Complements |
| 7.6 Utilitza serveis d'àudio a través del navegador | Complements |
| 7.7 Utilitza tècniques de sindicació i subscripció d'àudio | 7.3 |
| 7.8 Elabora documentació relativa a la instal·lació i administració del servidor d'àudio | Complements |

## Per saber-ne més

- RFC 6716 (Opus), RFC 8216 (HLS), RFC 3261 (SIP), RFC 3550 (RTP), RFC 4287 (Atom).
- [Documentació d'Icecast](https://icecast.org/docs/) i [documentació d'FFmpeg](https://ffmpeg.org/documentation.html).
- [Especificació RSS 2.0](https://www.rssboard.org/rss-specification) i [espai de noms Podcasting 2.0](https://podcastindex.org/namespace/1.0).
