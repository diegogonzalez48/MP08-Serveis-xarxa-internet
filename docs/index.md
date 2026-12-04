# MP08 · Serveis de xarxa i internet

Apunts de teoria del mòdul **MP08 (0375) Serveis de xarxa i internet** del CFGS
**Administració de Sistemes Informàtics en Xarxa (ASIX)**, perfil professional en ciberseguretat, 2n curs. Curs 2026-27.

| Camp | Valor |
| --- | --- |
| Durada | 66 h al centre (3 h/setmana, 22 setmanes) + 66 h d'estada a l'empresa |
| Plataforma principal | Ubuntu Server 26.04 LTS |
| Plataformes específiques | Zentyal 8.1 (correu i missatgeria), FreePBX 17 (telefonia IP), Windows Server 2025 (DNS i IIS) |
| Ampliació opcional | AlmaLinux 10 (família Red Hat): repetir pràctiques per conèixer les diferències |
| Referència | RD 1629/2009 (títol ASIX) i currículum de Catalunya |

## Resultats d'aprenentatge i activitats

Cada RA es treballa en una activitat (A1–A8) que forma part d'un projecte continu: la infraestructura
de serveis d'una empresa simulada amb un **domini propi** (per exemple `diego.academy`). Els serveis
de cada activitat es fan servir a les següents.

| RA | Enunciat | Activitat | Hores |
| --- | --- | --- | --- |
| [RA1](ra1-dns.md) | Administra serveis de resolució de noms, analitzant-los i garantint la seguretat del servei. | A1. Servei DNS amb domini propi | 12 |
| [RA2](ra2-dhcp.md) | Administra serveis de configuració automàtica, identificant-los i verificant la correcta assignació dels paràmetres. | A2. Configuració automàtica de xarxa i arrencada per xarxa | 7 |
| [RA3](ra3-web.md) | Administra servidors web aplicant criteris de configuració i assegurant el funcionament del servei. | A3. Servidors web, certificats i monitoratge | 12 |
| [RA4](ra4-transferencia.md) | Administra serveis de transferència de fitxers assegurant i limitant l'accés a la informació. | A4. Transferència segura de fitxers | 5 |
| [RA5](ra5-correu.md) | Administra servidors de correu electrònic, aplicant criteris de configuració i garantint la seguretat del servei. | A5. Servei de correu electrònic amb Zentyal | 12 |
| [RA6](ra6-missatgeria.md) | Administra serveis de missatgeria instantània, notícies i llistes de distribució, verificant i assegurant l'accés dels usuaris. | A6. Missatgeria instantània, notícies i llistes | 6 |
| [RA7](ra7-audio.md) | Administra serveis d'àudio identificant-ne les necessitats de distribució i adaptant-ne els formats. | A7. Serveis d'àudio i telefonia IP | 7 |
| [RA8](ra8-video.md) | Administra serveis de vídeo identificant-ne les necessitats de distribució i adaptant-ne els formats. | A8. Serveis de vídeo i videoconferència | 5 |

## Com s'avalua

Cada RA es qualifica de 0 a 10 i se supera amb un 5. Les activitats s'agrupen en quatre blocs que
es tanquen amb un qüestionari i una prova pràctica individual.

| Instrument | Pes dins del RA | Quan |
| --- | --- | --- |
| **Pt** · Pràctiques de laboratori amb rúbrica (servei funcionant i demostrat) | 50 % | A cada activitat |
| **PP** · Prova pràctica individual | 30 % | PP1 (RA1-RA2), PP2 (RA3-RA4), PP3 (RA5-RA6), PP4 (RA7-RA8) |
| **Q** · Qüestionari a Moodle | 10 % | Q1 a Q4, un per bloc |
| **D** · Documentació tècnica en Markdown en un repositori Git | 10 % | A cada pràctica |

La rúbrica de les pràctiques té tres nivells per ítem: malament (0), regular (1) i bé (2).
Les preguntes d'**autoavaluació** del final de cada pàgina serveixen per preparar els qüestionaris.

## Com fer servir aquests apunts

Cada pàgina segueix la mateixa estructura:

1. **Pràctiques de l'activitat**: què es fa al laboratori.
2. **Conceptes**: la teoria, ordenada segons els continguts del currículum.
3. **Instal·lació i configuració**: amb exemples per a Ubuntu 26.04 i, com a ampliació, AlmaLinux 10.
4. **Verificació i resolució de problemes**: comandes per comprovar que el servei funciona.
5. **Seguretat**: com protegir el servei.
6. **Autoavaluació**: preguntes per repassar.
7. **Criteris d'avaluació**: el text oficial de cada criteri i l'apartat on es treballa. Els criteris
   marcats amb un asterisc (*) estan contextualitzats o afegits a la programació del mòdul.

!!! tip "Convencions"
    - Les comandes que necessiten privilegis porten `sudo`.
    - Els exemples fan servir el domini de laboratori `asix2.lan` i la xarxa `192.168.80.0/24`.
      A les pràctiques, **substitueix-los pel teu domini propi** i per les adreces del teu esquema (vegeu [Laboratori](laboratori.md)).
    - L'ús d'IA generativa es permet per entendre errors, però cal justificar i verificar cada ordre i configuració a la documentació.
