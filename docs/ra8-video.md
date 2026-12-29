# RA8 · Serveis de vídeo

> **RA8.** Administra serveis de vídeo identificant les necessitats de distribució i adaptant els formats.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra8.md).

!!! abstract "A8 · Serveis de vídeo i videoconferència (5 h)"
    - **Pt8.1** El mateix vídeo en diversos formats amb ffmpeg, pàgina HTML5 amb `<video>`, captura del trànsit i vodcast RSS.
    - **Pt8.2** MediaMTX rep l'emissió d'OBS Studio (RTMP) i la serveix per HLS i WebRTC.
    - **Pt8.3** Jitsi Meet amb el certificat del domini; proves amb navegador i app, i comparativa amb Teams.
    - **Q4 i PP4** Qüestionari i prova pràctica del bloc RA7-RA8.

## 1. Formats d'imatge

| Tipus | Descripció | Formats |
| --- | --- | --- |
| **Mapa de bits** (ràster) | Matriu de píxels; perd qualitat en ampliar | JPEG, PNG, GIF, WebP, AVIF, HEIC, TIFF |
| **Vectorial** | Formes geomètriques; s'escala sense pèrdua | SVG, EPS, PDF |

| Format | Compressió | Transparència | Ús |
| --- | --- | --- | --- |
| **JPEG** | Amb pèrdua | No | Fotografies |
| **PNG** | Sense pèrdua | Sí | Captures, logotips, gràfics |
| GIF | Sense pèrdua, 256 colors | Sí (1 bit) | Animacions senzilles (llegat) |
| **WebP** | Amb o sense pèrdua | Sí | Web (més petit que JPEG/PNG) |
| **AVIF** | Amb pèrdua (basat en AV1) | Sí | Web, la millor compressió actual |
| **SVG** | Vectorial (XML) | Sí | Icones, diagrames, logotips |

Conceptes: **resolució** (píxels: 1920×1080), **profunditat de color** (8 bits per canal = 16,7 M
colors; 10 bits per a HDR), **espai de color** (sRGB, Rec. 709, Rec. 2020).

```bash
ffmpeg -i foto.png -q:v 3 foto.jpg
ffmpeg -i foto.png -c:v libwebp -quality 80 foto.webp
convert foto.jpg -resize 800x foto_web.jpg        # ImageMagick (magick a la versió 7)
```

## 2. Formats de vídeo

Un vídeo és una seqüència d'imatges (**fotogrames**) més una o més pistes d'àudio i, si cal, subtítols.

| Paràmetre | Valors habituals |
| --- | --- |
| **Resolució** | 720p (1280×720), 1080p (1920×1080), 4K UHD (3840×2160) |
| **Fotogrames per segon** | 24 (cine), 25 (PAL), 30, 50/60 (esports, jocs) |
| **Relació d'aspecte** | 16:9, 4:3, 9:16 (vertical mòbil) |
| **Escombrat** | Progressiu (`p`) o entrellaçat (`i`, llegat de TV) |
| **Taxa de bits** | 1080p30 H.264: ~4–8 Mbit/s per a streaming |

Sense comprimir, 1080p a 30 fps i 24 bits ocupa ~1,5 Gbit/s: la compressió és imprescindible.

### Compressió de vídeo

- **Intrafotograma**: com un JPEG dins de cada fotograma.
- **Interfotograma**: només desa les diferències respecte a altres fotogrames.
    - **I** (*intra*): imatge completa, punt de partida.
    - **P** (*predicted*): diferències respecte a l'anterior.
    - **B** (*bidirectional*): diferències respecte a l'anterior i el següent.
- El **GOP** (*Group of Pictures*) és la distància entre fotogrames I. Un GOP curt facilita saltar
  dins del vídeo i és necessari per a streaming en directe (fragments de 2–6 s).

### Còdecs i contenidors

| Còdec | Característiques | Ús |
| --- | --- | --- |
| **H.264 / AVC** | Compatibilitat universal | Web, videoconferència, streaming |
| **H.265 / HEVC** | ~50 % menys bitrate que H.264; patents | 4K, televisió, Apple |
| **VP9** | Lliure de royalties (Google) | YouTube, WebM |
| **AV1** | Lliure (AOMedia), la més eficient; més cost de codificació | YouTube, Netflix, navegadors moderns |
| MPEG-2 | Antic | DVD, TDT |

| Contenidor | Còdecs habituals | Notes |
| --- | --- | --- |
| **MP4** | H.264/H.265/AV1 + AAC | El més compatible |
| **MKV** (Matroska) | Qualsevol | Diverses pistes d'àudio i subtítols |
| **WebM** | VP9/AV1 + Opus/Vorbis | Pensat per al web |
| MPEG-TS (`.ts`) | H.264 + AAC | Difusió i fragments d'HLS |
| MOV | Diversos | Apple, edició |

**Reproductors**: VLC, mpv, `ffplay`, el navegador (etiqueta HTML5 `<video>`).

### Conversió amb FFmpeg

```bash
ffprobe -hide_banner classe.mov
# H.264 + AAC en MP4, compatible amb tot (CRF: 18 = molta qualitat, 28 = petit)
ffmpeg -i classe.mov -c:v libx264 -preset veryfast -crf 23 -c:a aac -b:a 128k \
       -movflags +faststart classe.mp4          # faststart: es pot reproduir mentre es baixa
ffmpeg -i classe.mp4 -vf scale=-2:720 classe_720p.mp4             # canvia la resolució
ffmpeg -i classe.mp4 -c:v libsvtav1 -crf 35 -c:a libopus classe.webm   # AV1 + Opus
ffmpeg -i classe.mp4 -ss 00:01:00 -frames:v 1 miniatura.jpg       # extreu una imatge
ffmpeg -i classe.mp4 -c copy -ss 00:05:00 -to 00:10:00 tall.mp4   # retalla sense recodificar
```

Eines gràfiques: **HandBrake** (conversió), **Shotcut** / **Kdenlive** (edició), **OBS Studio** (captura i emissió).

## 3. Necessitats de distribució

| Modalitat | Descripció | Tecnologia |
| --- | --- | --- |
| **Vídeo sota demanda (VOD)** | L'usuari tria què veure i quan | Fitxers MP4 per HTTP, HLS/DASH |
| **Directe** (*live*) | Emissió en temps real a molts espectadors | RTMP/SRT d'entrada → HLS/WebRTC de sortida |
| **Videoconferència** | Bidireccional, molts participants, latència molt baixa | WebRTC, SIP |
| **Videovigilància** | Moltes càmeres cap a un enregistrador | RTSP, ONVIF |

| Protocol | Latència | Ús |
| --- | --- | --- |
| **RTMP** | 2–5 s | Entrada (ingesta) des d'OBS cap al servidor |
| **SRT** | < 1 s | Ingesta fiable per xarxes amb pèrdues |
| **RTSP** | < 1 s | Càmeres IP |
| **HLS** / **DASH** | 6–30 s (LL-HLS: 2–3 s) | Distribució massiva per HTTP, adaptativa, compatible amb CDN |
| **WebRTC** | < 0,5 s | Videoconferència i directe interactiu al navegador |

**Descàrrega progressiva.** És la manera més senzilla de servir vídeo: un fitxer MP4 o WebM
en un servidor web normal. El navegador comença a reproduir-lo mentre es descarrega i, per saltar
a un punt, demana només un tros amb la capçalera `Range: bytes=…`; el servidor respon
`206 Partial Content`. Amb Wireshark o les eines del navegador (`F12` → Xarxa) es veuen aquestes
peticions. No s'adapta a l'ample de banda: tothom rep la mateixa qualitat.

**Streaming adaptatiu (HLS).** El vídeo es codifica en diverses qualitats (*escala de bitrates*:
360p, 720p, 1080p) i es trosseja en fragments. Una llista mestra `.m3u8` indica les variants i el
reproductor canvia de qualitat segons l'ample de banda.

<figure markdown="span">
  [![OBS envia un flux a MediaMTX, que el reparteix per WebRTC o per HLS en diverses qualitats](assets/images/video-directe.svg){ width="800" loading=lazy }](assets/images/video-directe.svg)
  <figcaption>Menys retard o més públic: cada protocol tria una cosa.</figcaption>
</figure>

```bash
# Genera un HLS de VOD (una sola qualitat) servible per qualsevol servidor web
ffmpeg -i classe.mp4 -c:v libx264 -preset veryfast -crf 23 -g 48 -c:a aac \
  -hls_time 4 -hls_playlist_type vod -hls_segment_filename 'seg_%03d.ts' classe.m3u8
```

Ample de banda de sortida ≈ bitrate × espectadors. 200 espectadors a 3 Mbit/s = 600 Mbit/s: per
això en producció es fan servir **CDN**.

## 4. Servidor de vídeo en directe: MediaMTX

**MediaMTX** és un servidor lleuger (un sol binari) que rep i reparteix fluxos per RTSP, RTMP,
SRT, HLS i WebRTC, i converteix entre ells automàticament.

```bash
# Ubuntu 26.04 i AlmaLinux 10: descarrega el binari de la pàgina de llançaments del projecte
tar xzf mediamtx_*_linux_amd64.tar.gz
sudo mv mediamtx /usr/local/bin/ && sudo mv mediamtx.yml /usr/local/etc/
mediamtx /usr/local/etc/mediamtx.yml           # o crea'n un servei systemd
```

| Port | Protocol |
| --- | --- |
| 8554 | RTSP |
| 1935 | RTMP |
| 8888 | HLS (HTTP) |
| 8889 | WebRTC (HTTP) |
| 8890/udp | SRT |

```yaml title="/usr/local/etc/mediamtx.yml (fragment)"
authInternalUsers:
  - user: emissor
    pass: EmissorSecret
    permissions:
      - action: publish
  - user: any
    pass:
    permissions:
      - action: read
paths:
  classe:
    record: yes                          # desa l'emissió en disc
    recordPath: ./recordings/%path/%Y-%m-%d_%H-%M-%S
```

**Emetre des d'OBS Studio**: *Configuració → Emissió → Personalitzat*, servidor
`rtmp://us1.asix2.lan:1935`, clau `classe?user=emissor&pass=EmissorSecret`. Codificador
x264, CBR 3000 kbit/s, interval de fotogrames clau 2 s.

```bash
# O emetre un fitxer amb ffmpeg
ffmpeg -re -i classe.mp4 -c copy -f flv "rtmp://us1.asix2.lan:1935/classe?user=emissor&pass=EmissorSecret"
```

**Veure-ho**: navegador a `http://us1.asix2.lan:8888/classe` (HLS) o
`http://us1.asix2.lan:8889/classe` (WebRTC); VLC amb `rtsp://us1.asix2.lan:8554/classe`.

Alternatives: **Owncast** (plataforma de directes amb xat), Nginx amb el mòdul RTMP, **PeerTube**
(plataforma federada de vídeo sota demanda i directe), Jellyfin (biblioteca multimèdia).

## 5. Videoconferència

La videoconferència al navegador fa servir **WebRTC**:

- **Senyalització**: el servidor de l'aplicació posa d'acord els participants (no és part de l'estàndard).
- **STUN**: el client descobreix la seva IP pública darrere del NAT.
- **TURN**: si no hi ha connexió directa, un servidor fa de relleu del trànsit (`coturn`).
- **SFU** (*Selective Forwarding Unit*): cada participant envia un sol flux al servidor i aquest el
  reenvia als altres. Escala molt millor que la malla (tots amb tots).

**Jitsi Meet** és una solució lliure completa (web, Prosody per a la senyalització, Jicofo i
Jitsi Videobridge com a SFU):

```bash
# Ubuntu 26.04 amb el repositori oficial de Jitsi (vegeu la guia d'instal·lació del projecte)
sudo apt install jitsi-meet
# Ports: 443/tcp (web), 10000/udp (mitjà)
sudo ufw allow 443/tcp && sudo ufw allow 10000/udp
```

També hi ha videoconferència sobre **SIP** amb Asterisk i telèfons o softphones amb vídeo (vegeu
[RA7 §6](ra7-audio.md#6-veu-sobre-ip-voip)).

**Jitsi Meet o Microsoft Teams?**

| | Jitsi Meet | Microsoft Teams |
| --- | --- | --- |
| Model | Programari lliure, autoallotjat o servei públic | Servei gestionat amb llicència de Microsoft 365 |
| Accés | Navegador (WebRTC) o app, sense compte si es permet | App o navegador, amb compte de l'organització |
| Integració | Autenticació opcional (LDAP, JWT) | Correu, calendari, fitxers i xat de Microsoft 365 |
| Dades | Al teu servidor | Als centres de dades de Microsoft |

## 6. Sindicació i subscripció de vídeo

- **Videopodcast** (*vodcast*): igual que un podcast d'àudio ([RA7 §5](ra7-audio.md#5-sindicacio-i-subscripcio-podcasts)),
  però l'`<enclosure>` apunta a un `.mp4` amb `type="video/mp4"`.
- Les plataformes (YouTube, PeerTube, Vimeo) ofereixen canals **RSS/Atom** per canal o llista
  de reproducció; PeerTube també es pot seguir des del Fediverse (ActivityPub).
- Inserció en un web amb l'etiqueta HTML5:

```html
<video controls width="720" poster="miniatura.jpg">
  <source src="classe.webm" type="video/webm">
  <source src="classe.mp4" type="video/mp4">
  <track src="classe.ca.vtt" kind="subtitles" srclang="ca" label="Català" default>
</video>
```

Els subtítols en format **WebVTT** milloren l'accessibilitat.

## 7. Seguretat

- Autenticació per publicar (només emissors autoritzats) i, si cal, per veure.
- HTTPS per a HLS i el web, i WebRTC (que sempre va xifrat amb DTLS-SRTP).
- Videoconferència: sales amb contrasenya o sala d'espera, moderadors, autenticació per a la
  creació de sales (Jitsi *secure domain*), servidor TURN amb credencials.
- Límits de connexions i d'ample de banda; protecció contra l'enllaç directe (*hotlinking*) amb
  URL signades o tokens.
- Protecció de dades: consentiment per enregistrar, conservació limitada dels enregistraments.

## 8. Verificació

```bash
ss -tulpn | grep -E ':(1935|8554|8888|8889|8890|10000)'
ffprobe rtsp://us1.asix2.lan:8554/classe                 # el flux existeix i quins còdecs té
ffplay http://us1.asix2.lan:8888/classe/index.m3u8
curl -s http://us1.asix2.lan:8888/classe/index.m3u8      # la llista HLS
sudo journalctl -u mediamtx -f
```

Mesura: latència (cronòmetre en pantalla emès i rebut), qualitat (pèrdua de fotogrames a OBS) i
consum d'ample de banda (`iftop`, `nload`) amb diversos espectadors.

## Autoavaluació

??? question "Quina diferència hi ha entre un fotograma I, P i B?"
    I és una imatge completa; P desa diferències respecte a un fotograma anterior; B respecte a un anterior i un posterior.

??? question "Per què s'utilitza RTMP o SRT per enviar al servidor i HLS per distribuir?"
    RTMP/SRT tenen poca latència i són bons per a un sol flux d'entrada; HLS funciona per HTTP, és adaptatiu i escala a molts espectadors amb servidors web i CDN.

??? question "Per què una videoconferència necessita un servidor TURN?"
    Perquè quan els participants són darrere de NAT o tallafocs restrictius no es poden connectar directament, i el TURN fa de relleu del trànsit.

??? question "Què fa l'opció `-movflags +faststart`?"
    Mou l'índex del fitxer MP4 (moov) al principi perquè el navegador pugui començar a reproduir-lo abans de descarregar-lo sencer.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 8.1 Descriu la funcionalitat del servei de vídeo. | 3 |
| 8.2* Instal·la i configura un servidor de vídeo (MediaMTX). | 4 |
| 8.3 Configura el client per a l'accés al servidor de vídeo. | 4, 6, 8 |
| 8.4 Reconeix i utilitza formats de compressió de vídeo digital. | 1, 2 |
| 8.5 Utilitza tècniques de sindicació i subscripció de vídeo. | 6 |
| 8.6 Descriu les característiques i els protocols utilitzats en el servei de videoconferència. | 5 |
| 8.7* Instal·la i configura eines gràfiques per fer videoconferències (Jitsi Meet). | 5 |
| 8.8 Utilitza eines gràfiques i navegadors per fer videoconferències. | 5 |
| 8.9 Elabora documentació relativa a la instal·lació i administració del servidor de vídeo i del servei de videoconferència. | Informe de la pràctica (D) |
