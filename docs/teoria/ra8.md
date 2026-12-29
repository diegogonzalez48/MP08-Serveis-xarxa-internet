# 8. Instal·lació i administració del servei de vídeo

> **RA8.** Administra serveis de vídeo identificant-ne les necessitats de distribució i adaptant els formats.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    La **videoconferència** no apareix als continguts orientatius, però sí als criteris 8.6–8.8: es tracta als
    complements. La pràctica amb FFmpeg, MediaMTX, OBS i Jitsi Meet és a la
    [guia del laboratori de l'RA8](../ra8-video.md).

## Introducció: funcionalitat del servidor de vídeo

Un servidor de vídeo **emmagatzema, processa i distribueix** imatge en moviment (criteri 8.1). Les necessitats de
distribució són les mateixes que a l'àudio (vegeu l'[RA7](ra7.md)), però amb volums de dades molt més grans:

| Necessitat | Exemples | Tecnologia habitual |
| --- | --- | --- |
| Vídeo a la carta (VoD) | Plataformes de vídeo, formació en línia, vídeos corporatius | Fitxers MP4 o HLS/DASH per HTTP, CDN |
| Directe (*live*) | Retransmissió d'un acte, classes, esdeveniments esportius | Ingesta RTMP/SRT/WHIP, distribució HLS o WebRTC |
| Vigilància | Càmeres IP | RTSP, enregistradors (NVR) |
| Comunicació en temps real | Videoconferència | WebRTC, SIP |

Funcions d'un servei de vídeo complet: **ingesta** (rebre el vídeo), **transcodificació** (generar diverses qualitats),
**empaquetament** (segments HLS/DASH), **emmagatzematge**, **distribució** (servidor d'origen i CDN), **reproducció**
i, sovint, **control d'accés** i **protecció de continguts** (DRM).

## 8.1 Formats d'imatge

El vídeo és una seqüència d'imatges, per això cal conèixer primer com es representa una imatge digital.

### Conceptes bàsics

- **Resolució**: nombre de píxels (amplada × alçada). Formats de vídeo habituals:

| Nom | Resolució | Relació d'aspecte |
| --- | --- | --- |
| SD (PAL) | 720 × 576 | 4:3 o 16:9 |
| HD / 720p | 1280 × 720 | 16:9 |
| Full HD / 1080p | 1920 × 1080 | 16:9 |
| 4K UHD / 2160p | 3840 × 2160 | 16:9 |
| Vertical (mòbil) | 1080 × 1920 | 9:16 |

- **Profunditat de color**: bits per canal (8 bits = 256 nivells; 10 bits per a HDR).
- **Models de color**: **RGB** (pantalles) i **YCbCr** (vídeo): separa la **lluminositat** (Y) del **color** (Cb, Cr).
- **Submostratge de croma**: l'ull és més sensible a la llum que al color, i per això el vídeo guarda menys
  informació de color. **4:2:0** (el més habitual en distribució) guarda el color a un quart de resolució; 4:2:2 i
  4:4:4 s'usen en producció.
- **Rang dinàmic**: SDR o **HDR** (HDR10, HLG, Dolby Vision), amb més marge de llums i ombres.

### Formats de fitxer d'imatge

| Format | Compressió | Transparència | Ús |
| --- | --- | --- | --- |
| **JPEG** | Amb pèrdua | No | Fotografies |
| **PNG** | Sense pèrdua | Sí | Gràfics, captures, logotips |
| **GIF** | Sense pèrdua, 256 colors | Sí (binària) | Animacions curtes; superat |
| **WebP** | Amb o sense pèrdua | Sí | Web; més petit que JPEG i PNG |
| **AVIF** | Amb o sense pèrdua (basat en AV1) | Sí | Web; la millor compressió actual, HDR |
| **HEIF/HEIC** | Amb pèrdua (basat en HEVC) | Sí | Fotografies de mòbils |
| **SVG** | Vectorial | Sí | Icones i il·lustracions escalables |

Les imatges també apareixen en un servei de vídeo com a **miniatures** i **portades**, **fotogrames de previsualització**
i **subtítols en imatge**. Per generar una miniatura d'un vídeo amb FFmpeg:
`ffmpeg -ss 00:00:30 -i video.mp4 -frames:v 1 -vf scale=640:-2 miniatura.jpg`.

## 8.2 Servidors de vídeo

### Arquitectura d'una plataforma de vídeo

```text
 Producció                Ingesta i processament                       Distribució              Visualització
┌──────────┐ RTMP/SRT/  ┌──────────────┐   ┌────────────────────┐    ┌──────────────┐  HTTPS  ┌─────────────┐
│ Càmera,  │──WHIP─────▶│ Servidor de  │──▶│ Transcodificació    │───▶│ Origen HTTP  │───────▶│ Navegador,  │
│ OBS,     │            │ vídeo        │   │ 1080p/720p/480p     │    │ + CDN        │        │ mòbil, TV   │
│ fitxers  │──pujada───▶│ (ingesta)    │   │ Empaquetament HLS/  │    │ (memòria cau)│        │ (reproductor│
└──────────┘            └──────────────┘   │ DASH, miniatures    │    └──────────────┘        │  adaptatiu) │
                                           └────────────────────┘                             └─────────────┘
```

### Protocols

| Protocol | Fase | Característiques |
| --- | --- | --- |
| **RTMP** | Ingesta | Herència de Flash; encara el més acceptat per les plataformes per rebre directes (port 1935) |
| **SRT** | Ingesta i contribució | Sobre UDP, amb correcció d'errors i xifratge; per a xarxes poc fiables |
| **WHIP / WHEP** | Ingesta / reproducció | WebRTC estandarditzat per HTTP; latència per sota del segon |
| **RTSP / RTP** | Càmeres IP, vigilància | Control tipus reproductor (PLAY, PAUSE) i transport RTP |
| **HLS** | Distribució | Segments i llista `.m3u8`; universal a mòbils i navegadors |
| **MPEG-DASH** | Distribució | Estàndard ISO; manifest `.mpd` |
| **CMAF** | Empaquetament | Segments fMP4 comuns per a HLS i DASH; evita duplicar l'emmagatzematge |
| **Descàrrega progressiva** | VoD simple | Un fitxer MP4 servit per HTTP amb peticions per rangs |

### Transmissió adaptativa

<figure markdown="span">
  [![OBS envia un flux a MediaMTX, que el reparteix per WebRTC o per HLS en diverses qualitats](../assets/images/video-directe.svg){ width="800" loading=lazy }](../assets/images/video-directe.svg)
  <figcaption>Menys retard o més públic: cada protocol tria una cosa.</figcaption>
</figure>

En lloc d'una sola qualitat, el servidor ofereix una **escala de qualitats** (*bitrate ladder*) i el reproductor tria
segons l'amplada de banda i la pantalla, i canvia durant la reproducció:

| Qualitat | Resolució | Flux orientatiu (H.264) |
| --- | --- | --- |
| Alta | 1920 × 1080 | 4,5–6 Mbit/s |
| Mitjana | 1280 × 720 | 2,5–3 Mbit/s |
| Baixa | 854 × 480 | 1–1,2 Mbit/s |
| Mínima | 640 × 360 | 0,6–0,8 Mbit/s |

Exemple d'una llista mestra HLS:

```text
#EXTM3U
#EXT-X-STREAM-INF:BANDWIDTH=5000000,RESOLUTION=1920x1080,CODECS="avc1.640028,mp4a.40.2"
1080p/index.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=2800000,RESOLUTION=1280x720,CODECS="avc1.64001f,mp4a.40.2"
720p/index.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=1100000,RESOLUTION=854x480,CODECS="avc1.64001e,mp4a.40.2"
480p/index.m3u8
```

### Programari i serveis

| Tipus | Exemples |
| --- | --- |
| Servidors multiprotocol | MediaMTX, Nginx amb mòdul RTMP, SRS, Wowza (propietari) |
| Plataformes de vídeo autoallotjades | PeerTube (federada), Owncast (directes), MediaCMS |
| Enregistradors per a càmeres | Frigate, ZoneMinder, Shinobi |
| Serveis al núvol | YouTube, Vimeo, serveis de vídeo dels proveïdors de núvol |
| Processament | FFmpeg (transcodificació i empaquetament), GStreamer |

### Dimensionament i rendiment

- **Amplada de banda**: igual que l'àudio, flux × espectadors; amb vídeo HD són milers de Mbit/s per a pocs milers
  d'espectadors. Per això la distribució a gran escala es fa amb **CDN**.
- **Transcodificació**: és la tasca més costosa en CPU. Es pot accelerar amb **GPU** (NVENC, Quick Sync, VA-API) o
  evitar enviant ja diverses qualitats des de l'origen.
- **Emmagatzematge**: una hora de vídeo 1080p a 5 Mbit/s ocupa uns 2,25 GB per qualitat.
- **Latència**: HLS estàndard té 15–30 s de retard; LL-HLS i DASH de baixa latència, 2–5 s; WebRTC, menys d'un segon.

## 8.3 Formats de vídeo. Còdecs i reproductors

### Compressió de vídeo

Sense comprimir, un vídeo 1080p de 25 fotogrames per segon necessita uns 600 Mbit/s amb 4:2:0. Els còdecs redueixen
aquest volum 100 vegades o més (criteri 8.4) amb dues tècniques:

- **Compressió intraquadre** (espacial): cada imatge es comprimeix com un JPEG.
- **Compressió entre quadres** (temporal): només es guarden les diferències respecte d'altres imatges, amb
  **compensació de moviment**.

Els fotogrames s'organitzen en **grups d'imatges** (GOP):

| Tipus | Contingut | Mida |
| --- | --- | --- |
| **I** (*intra*, clau) | Imatge completa | Gran |
| **P** (predit) | Diferències respecte d'un fotograma anterior | Mitjana |
| **B** (bidireccional) | Diferències respecte d'anteriors i posteriors | Petita |

Els fotogrames **I** són els punts on es pot començar a reproduir o saltar. En *streaming* s'insereix un fotograma clau
cada 2 segons, alineat amb els segments.

### Còdecs

| Còdec | Any | Eficiència relativa | Llicència | Ús |
| --- | --- | --- | --- | --- |
| **H.264 / AVC** | 2003 | Referència | Patents | Universal: tots els dispositius i navegadors |
| **H.265 / HEVC** | 2013 | ~50 % menys flux que H.264 | Patents (complexes) | 4K, TV, mòbils d'Apple |
| **VP9** | 2013 | Similar a HEVC | Lliure (Google) | YouTube, WebRTC |
| **AV1** | 2018 | ~30 % millor que HEVC/VP9 | Lliure (Alliance for Open Media) | Streaming modern, navegadors, mòbils recents |
| **H.266 / VVC** | 2020 | ~50 % millor que HEVC | Patents | Incipient |

Paràmetres de codificació: **perfil i nivell** (quines eines del còdec es poden fer servir, per compatibilitat),
**mode de control del flux** (CBR per a directes, CRF o qualitat constant per a VoD), **preset** (velocitat contra eficiència)
i **fotogrames per segon** (25 o 50 a Europa; 30 o 60 en continguts web).

### Contenidors

| Contenidor | Extensió | Còdecs habituals | Ús |
| --- | --- | --- | --- |
| **MP4** (ISO BMFF) | `.mp4`, `.m4v` | H.264, HEVC, AV1; AAC | El més compatible; base de CMAF |
| **Matroska / WebM** | `.mkv`, `.webm` | Qualsevol / VP9, AV1; Opus, Vorbis | MKV per arxiu; WebM per al web |
| **MPEG-TS** | `.ts` | H.264, HEVC; AAC | Televisió digital i HLS clàssic |
| **MOV** | `.mov` | ProRes, H.264 | Producció (Apple) |

Un contenidor pot portar diversos fluxos: vídeo, una o més pistes d'àudio (idiomes), **subtítols** (WebVTT, SRT) i
capítols.

Ordres habituals amb FFmpeg:

```bash
# Inspeccionar còdecs, resolució i flux
ffprobe -hide_banner classe.mov

# Convertir a MP4 H.264 + AAC compatible amb tot i preparat per a web
ffmpeg -i classe.mov -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p \
       -c:a aac -b:a 128k -movflags +faststart classe.mp4

# Generar una qualitat HLS de 720p amb segments de 4 s i fotograma clau cada 2 s (50 fps)
ffmpeg -i classe.mp4 -vf scale=-2:720 -c:v libx264 -b:v 2800k -g 100 -keyint_min 100 \
       -c:a aac -b:a 128k -f hls -hls_time 4 -hls_playlist_type vod 720p/index.m3u8
```

L'opció `+faststart` mou les metadades al principi del fitxer perquè el navegador pugui començar a reproduir abans
de descarregar-lo sencer.

### Reproductors

| Tipus | Exemples | Observacions |
| --- | --- | --- |
| Escriptori | VLC, mpv | Reprodueixen gairebé qualsevol format, fitxer o flux de xarxa |
| Navegador | Element `<video>` d'HTML5 | Natiu per a MP4/H.264, WebM/VP9, AV1; l'HLS natiu hi és a Safari i, en els altres navegadors, depèn de la versió |
| Biblioteques web | hls.js, dash.js, Shaka Player, Video.js | Afegeixen HLS/DASH i transmissió adaptativa al navegador |
| Mòbils i TV | Reproductors natius, aplicacions | Acceleració per maquinari dels còdecs |

```html
<video controls width="1280" poster="portada.jpg" preload="metadata">
  <source src="classe.webm" type="video/webm">
  <source src="classe.mp4" type="video/mp4">
  <track kind="subtitles" src="classe.ca.vtt" srclang="ca" label="Català" default>
</video>
```

La compatibilitat depèn de la combinació de contenidor i còdec i del maquinari del dispositiu: un fitxer MP4 amb
HEVC no es reprodueix a tots els navegadors. La combinació **MP4 + H.264 + AAC** continua sent la més segura.

## 8.4 Sindicació i subscripció de vídeo

La sindicació de vídeo funciona com la d'àudio (vegeu l'[apartat 7.3 de l'RA7](ra7.md))
(criteri 8.5):

- **Videopòdcast**: fil **RSS** on els `enclosure` apunten a fitxers de vídeo (`type="video/mp4"`). El subscriuen les
  mateixes aplicacions de pòdcast.
- **Fils de les plataformes**: moltes plataformes publiquen un fil RSS o Atom de cada canal (YouTube, PeerTube),
  que es pot seguir amb un lector de fils sense compte a la plataforma.
- **Federació**: **PeerTube** fa servir **ActivityPub**, el protocol del *fedivers*. Els usuaris de Mastodon i d'altres
  instàncies poden seguir un canal, comentar i rebre els vídeos nous.
- **Subscripció a la plataforma**: botó de subscripció amb notificacions al mòbil o per correu.

Al fil, a més de l'`enclosure`, convé incloure la **miniatura** (`itunes:image` o `media:thumbnail` de Media RSS),
la durada i, per accessibilitat, els **subtítols** o la transcripció.

## Complements (criteris sense contingut orientatiu específic)

### Configuració del client

El criteri 8.3 demana configurar el client. Cal: conèixer l'URL del flux o del fil; comprovar que el reproductor o
el navegador admeten el còdec (o que hi ha acceleració per maquinari); ajustar la memòria intermèdia per a directes; en
xarxes d'empresa, revisar el proxy i el tallafoc (ports de RTSP, SRT o WebRTC); i provar des de dispositius diferents
(ordinador, mòbil, TV).

### Videoconferència

Els criteris 8.6, 8.7 i 8.8 demanen descriure, instal·lar i utilitzar eines de videoconferència.

Característiques del servei: comunicació **bidireccional i multipunt** en temps real, amb àudio, vídeo, compartició de
pantalla, xat, sales d'espera, moderació, enregistrament i, sovint, subtítols automàtics. La **latència** ha de ser
molt baixa (< 300 ms extrem a extrem) i la qualitat s'ha d'adaptar contínuament a la xarxa de cada participant.

| Protocol | Funció |
| --- | --- |
| **WebRTC** | Conjunt d'estàndards (W3C i IETF) per a àudio, vídeo i dades en temps real al navegador, sense extensions |
| **SDP** | Descripció de la sessió (còdecs, adreces) que s'intercanvien els participants |
| **ICE, STUN, TURN** | Travessar NAT i tallafocs: STUN descobreix l'adreça pública; TURN retransmet el trànsit quan no hi ha connexió directa |
| **DTLS-SRTP** | Xifratge obligatori dels fluxos multimèdia a WebRTC |
| **SIP i H.323** | Sistemes de sala clàssics i passarel·les amb la telefonia |

Arquitectures per a reunions de diverses persones:

| Arquitectura | Funcionament | Avantatges i límits |
| --- | --- | --- |
| **Malla** (P2P) | Cada participant envia el seu vídeo a tots els altres | Sense servidor de mitjans; només per a 3–4 persones |
| **SFU** (*Selective Forwarding Unit*) | Cada participant envia un flux al servidor, que el reenvia als altres; amb **simulcast** envia diverses qualitats | L'arquitectura dominant: escalable i amb poca CPU al servidor |
| **MCU** (*Multipoint Control Unit*) | El servidor descodifica i barreja tots els fluxos en un de sol | Poc consum al client; molta CPU al servidor |

Productes: **Jitsi Meet** (lliure, autoallotjable, SFU Jitsi Videobridge, accessible des del navegador), **BigBlueButton**
(orientat a l'educació), **Nextcloud Talk**, **Matrix/Element Call**, i serveis comercials (Teams, Zoom, Google Meet).

Requisits d'una instal·lació pròpia: nom de domini i **certificat vàlid** (el navegador no permet càmera ni micròfon sense
HTTPS); ports oberts (443 TCP i, per als mitjans, un port UDP, com el 10000 de Jitsi); servidor **TURN** per als usuaris
darrere de tallafocs restrictius; i **autenticació** per crear sales, per evitar l'ús per part de desconeguts.

Ús (criteri 8.8): des del **navegador** (sense instal·lar res) o amb aplicacions d'escriptori i mòbil; cal comprovar
càmera, micròfon i altaveus, compartir pantalla, gestionar els permisos del navegador i, com a moderador, silenciar,
expulsar i protegir la sala amb contrasenya o sala d'espera.

### Documentació del servei

El criteri 8.9 demana documentar el servidor de vídeo i el servei de videoconferència: protocols i ports, punts
d'ingesta i URL de reproducció, escala de qualitats, emmagatzematge i retenció, certificats, servidor TURN,
autenticació i permisos de les sales, requisits per als usuaris (navegadors i dispositius compatibles, amplada de banda
recomanada), i la política d'enregistrament i protecció de dades (cal informar i, si escau, demanar consentiment abans
d'enregistrar).

## Aprofundiment

### Què hi ha dins d'un fitxer de vídeo

`ffprobe` sobre un fitxer 1080p (sortida real, resumida):

```text
codec_name=h264   profile=High   level=40   pix_fmt=yuv420p
width=1920  height=1080  r_frame_rate=25/1
```

- **yuv420p**: el color es desa amb un quart de la resolució de la lluminositat. És el format que admeten tots els reproductors; amb `yuv444p` molts navegadors no
  mostren res.
- **Level 4.0**: límit de resolució i flux que el descodificador ha d'aguantar.

L'ordre dels fotogrames d'aquest fitxer comença així:

```text
I B B B P B B P B B P B B P B P P B B P …
```

El **I** es descodifica sol; els **P** necessiten l'anterior, i els **B**, un d'anterior i un de posterior. La distància entre dos I és el **GOP** (aquí, 50
fotogrames = 2 s). Saltar a un punt del vídeo o canviar de qualitat només es pot fer en un fotograma clau.

### Generar HLS i entendre el resultat

```bash
ffmpeg -i original.mp4 -c:v libx264 -crf 22 -g 50 -keyint_min 50 -sc_threshold 0 -c:a aac -b:a 128k \
       -hls_time 4 -hls_playlist_type vod -hls_segment_filename 'seg%03d.ts' index.m3u8
```

```text
#EXTM3U
#EXT-X-VERSION:3
#EXT-X-TARGETDURATION:4
#EXT-X-MEDIA-SEQUENCE:0
#EXT-X-PLAYLIST-TYPE:VOD
#EXTINF:4.000000,
seg000.ts
#EXTINF:4.000000,
seg001.ts
#EXTINF:4.000000,
seg002.ts
#EXT-X-ENDLIST
```

- La durada del segment ha de ser **múltiple del GOP**: 4 s = 2 GOP de 2 s. Si no quadra, els segments surten desiguals.
- `ENDLIST` indica que s'ha acabat. En un **directe** no hi és: el reproductor torna a demanar la llista cada pocs segons i hi troba segments nous.
- `-sc_threshold 0` evita fotogrames clau extra en els canvis d'escena. En una escala de qualitats, **totes** han de tallar al mateix lloc.

El servidor web ha d'enviar `application/vnd.apple.mpegurl` per a `.m3u8` i `video/mp2t` per a `.ts`. En directe, la llista no s'ha de guardar a la memòria
cau i els segments, sí.

### D'on surt el retard

| Etapa | HLS amb segments de 6 s | HLS amb segments de 2 s |
| --- | --- | --- |
| Captura i codificació | 1–2 s | 1–2 s |
| Completar el segment | 6 s | 2 s |
| CDN | 0,5–1 s | 0,5–1 s |
| Memòria del reproductor (3 segments) | 18 s | 6 s |
| **Total aproximat** | **26–27 s** | **10–11 s** |

Escurçar els segments redueix el retard, però multiplica les peticions, i un GOP més curt comprimeix pitjor. Per a una classe amb preguntes, 25 segons són
massa i cal WebRTC; per a un concert, no importa.

### Escollir com es controla el flux

| Mètode | Què fixa | Quan |
| --- | --- | --- |
| **CRF** (qualitat constant) | La qualitat; la mida varia | Arxiu i vídeo a la carta |
| **CBR** (flux constant) | El flux | Directes per línies justes |
| **CRF amb màxim** (`-maxrate`, `-bufsize`) | Qualitat, amb sostre | Escales de qualitat per a HLS |
| **Dues passades** | La mida final | Quan el fitxer ha de cabre en un espai |

A x264, 18 és gairebé indistingible de l'original i 23 és el valor per defecte; sumar-hi 6 redueix el flux aproximadament a la meitat.

### La reunió, en números

Vídeo de 1,5 Mbit/s per participant:

| Participants | Malla: pujada de cadascú | SFU: pujada de cadascú | SFU: baixada de cadascú | SFU: sortida del servidor |
| --- | --- | --- | --- | --- |
| 4 | 4,5 Mbit/s | 1,5 Mbit/s | 4,5 Mbit/s | 18 Mbit/s |
| 10 | 13,5 Mbit/s | 1,5 Mbit/s | 13,5 Mbit/s | 135 Mbit/s |
| 25 | 36 Mbit/s | 1,5 Mbit/s | 36 Mbit/s | 900 Mbit/s |

La malla la limita la **pujada de cada casa**; l'SFU, la **sortida del servidor**, que creix amb *n × (n − 1)*. Amb simulcast, qui no parla es rep en miniatura
(uns 0,15 Mbit/s) i els 900 Mbit/s baixen molt.

### Com es troben dos navegadors (ICE)

1. Cada navegador recull **candidats**: la seva adreça local, la pública que li diu **STUN** i la d'un servidor **TURN**.
2. S'intercanvien els candidats pel canal de senyalització (el servidor web de l'aplicació).
3. Proven totes les parelles i trien la millor que funciona.

Si no hi ha TURN i un dels dos és darrere d'un tallafoc que bloqueja UDP, la reunió **es connecta però no hi ha imatge ni so**. TURN pel port 443 amb TLS sol
resoldre-ho.

### Taula de diagnòstic

| Símptoma | Prova | Causa probable |
| --- | --- | --- |
| El navegador només reprodueix el so | `ffprobe` | Còdec (HEVC) o `yuv444p`/10 bits no admesos |
| MP4 que no comença fins que es baixa tot | Posició del `moov` | Falta `-movflags +faststart` |
| HLS: error CORS a la consola | Capçalera `Access-Control-Allow-Origin` | El vídeo és en un altre domini |
| Salts en canviar de qualitat | Llistes de cada qualitat | Fotogrames clau no alineats |
| El directe s'endarrereix cada cop més | CPU del codificador, `speed=` de FFmpeg | `speed` per sota d'1x: el maquinari no dona l'abast |
| Videoconferència: no demana la càmera | URL | Pàgina sense HTTPS |

## Exercicis resolts

??? example "1. Emmagatzematge d'una càmera de seguretat"
    Sis càmeres a 4 Mbit/s, 24 hores, conservació de 30 dies. Quin disc cal?

    6 × 4 = 24 Mbit/s = 3 MB/s. En un dia, 259,2 GB; en 30 dies, **7,78 TB**. Amb un 20 % de marge, 9,3 TB útils. Si es grava només amb moviment i això és un 25 % del temps,
    1,94 TB. A Espanya, amb caràcter general, les imatges de videovigilància no es poden conservar més d'un mes (LOPDGDD, article 22).

??? example "2. Línia per a un directe"
    300 espectadors: 50 % a 5 Mbit/s, 30 % a 2,8 i 20 % a 1,1. L'institut té 600 Mbit/s de pujada. Hi cap?

    150 × 5 + 90 × 2,8 + 60 × 1,1 = 750 + 252 + 66 = **1 068 Mbit/s**. No hi cap. Opcions: una CDN (des de l'institut només surt un flux de cada qualitat, 8,9 Mbit/s) o
    limitar a 720p.

??? example "3. Encabir un vídeo en un espai"
    Un vídeo de 50 minuts ha d'ocupar com a màxim 700 MB, amb àudio a 128 kbit/s. Quin flux de vídeo?

    700 × 8 000 kbit / 3 000 s = 1 867 kbit/s en total; menys 128, **1 739 kbit/s** de vídeo. Es posa 1 700 per deixar marge per al contenidor, en dues passades.

## Glossari

| Terme | Definició breu |
| --- | --- |
| Resolució | Nombre de píxels d'una imatge |
| Submostratge de croma | Reducció de la informació de color (4:2:0) |
| GOP | Grup d'imatges entre dos fotogrames clau |
| Fotograma I/P/B | Imatge completa / predita / bidireccional |
| Transcodificació | Convertir un vídeo a un altre còdec, flux o resolució |
| Escala de qualitats | Conjunt de versions d'un vídeo per a transmissió adaptativa |
| CDN | Xarxa de distribució de continguts amb servidors propers als usuaris |
| SFU | Servidor que reenvia fluxos en una videoconferència |
| TURN | Servidor que retransmet els mitjans quan no hi ha connexió directa |

## Autoavaluació

??? question "1. Per què el vídeo fa servir 4:2:0 en lloc de guardar tot el color?"
    Perquè l'ull és molt més sensible a la lluminositat que al color; reduint el color es guarda molta menys informació
    sense que es noti.

??? question "2. Un vídeo no comença a reproduir-se al navegador fins que no s'ha descarregat sencer. Què li falta?"
    Tenir les metadades al principi del fitxer MP4 (opció `-movflags +faststart` d'FFmpeg).

??? question "3. Quina combinació de contenidor i còdecs triaríeu perquè un vídeo es vegi a qualsevol dispositiu?"
    MP4 amb vídeo H.264 i àudio AAC.

??? question "4. Per què la transmissió adaptativa necessita fotogrames clau a intervals regulars?"
    Perquè el reproductor només pot canviar de qualitat a l'inici d'un segment, i cada segment ha de començar amb un
    fotograma I.

??? question "5. Una reunió funciona bé a l'escola però a casa d'un participant només es veu la pantalla en negre. Què revisaríeu al servidor?"
    Que el port UDP dels mitjans sigui accessible i que hi hagi un servidor TURN que permeti retransmetre el trànsit
    a través del port 443 si el tallafoc del participant bloqueja l'UDP.

??? question "6. Quina diferència hi ha entre una SFU i una MCU?"
    La SFU reenvia els fluxos sense descodificar-los (poca CPU al servidor); la MCU els descodifica i barreja en un de
    sol (molta CPU al servidor, poca al client).

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 8.1 Descriu la funcionalitat dels servidors de vídeo | Introducció i 8.2 |
| 8.2 Instal·la i configura un servidor de vídeo | 8.2 (teoria); laboratori |
| 8.3 Configura el client per a l'accés al servidor de vídeo | 8.3 (reproductors) i complements |
| 8.4 Reconeix i utilitza formats de compressió de vídeo digital | 8.1 i 8.3 |
| 8.5 Utilitza tècniques de sindicació i subscripció de vídeo | 8.4 |
| 8.6 Descriu les característiques i els protocols utilitzats en el servei de videoconferència | Complements |
| 8.7 Instal·la i configura eines gràfiques per fer videoconferències | Complements (teoria); laboratori |
| 8.8 Utilitza eines gràfiques i navegadors per fer videoconferències | Complements |
| 8.9 Elabora documentació relativa a la instal·lació i administració dels servidors de vídeo i del servei de videoconferència | Complements |

## Per saber-ne més

- RFC 8216 (HLS), RFC 8825 (visió general de WebRTC), RFC 9725 (WHIP), RFC 8656 (TURN).
- [MDN: còdecs de vídeo per al web](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Formats/Video_codecs).
- [Documentació d'FFmpeg](https://ffmpeg.org/documentation.html), [documentació de Jitsi Meet](https://jitsi.github.io/handbook/) i [documentació de PeerTube](https://docs.joinpeertube.org/).
