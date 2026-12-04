# MP08 · Serveis de xarxa i internet

Apunts de teoria del mòdul **MP08 (0375) Serveis de xarxa i internet** del CFGS
**Administració de Sistemes Informàtics en Xarxa (ASIX)**, 2n curs. Curs 2026-27.

| Camp | Valor |
| --- | --- |
| Durada | 66 h (3 h/setmana) |
| Plataforma principal | Ubuntu Server 26.04 LTS |
| Segona plataforma | AlmaLinux 10 (família Red Hat) |
| Referència | RD 1629/2009 (títol ASIX) i currículum de Catalunya |

## Resultats d'aprenentatge

| RA | Enunciat | Hores |
| --- | --- | --- |
| [RA1](ra1-dns.md) | Administra serveis de resolució de noms, analitzant-los i garantint la seguretat del servei. | 12 |
| [RA2](ra2-dhcp.md) | Administra serveis de configuració automàtica, identificant-los i verificant la correcta assignació dels paràmetres. | 6 |
| [RA3](ra3-web.md) | Administra servidors web aplicant criteris de configuració i assegurant el funcionament del servei. | 12 |
| [RA4](ra4-transferencia.md) | Administra serveis de transferència de fitxers assegurant i limitant l'accés a la informació. | 6 |
| [RA5](ra5-correu.md) | Administra servidors de correu electrònic, aplicant criteris de configuració i garantint la seguretat del servei. | 12 |
| [RA6](ra6-missatgeria.md) | Administra serveis de missatgeria instantània, notícies i llistes de distribució, verificant i assegurant l'accés dels usuaris. | 6 |
| [RA7](ra7-audio.md) | Administra serveis d'àudio identificant les necessitats de distribució i adaptant els formats. | 6 |
| [RA8](ra8-video.md) | Administra serveis de vídeo identificant les necessitats de distribució i adaptant els formats. | 6 |

## Com fer servir aquests apunts

Cada pàgina segueix la mateixa estructura:

1. **Conceptes**: la teoria, ordenada segons els continguts del currículum.
2. **Instal·lació i configuració**: amb pestanyes per a Ubuntu 26.04 i AlmaLinux 10.
3. **Verificació i resolució de problemes**: comandes per comprovar que el servei funciona.
4. **Seguretat**: com protegir el servei.
5. **Autoavaluació**: preguntes per repassar.
6. **Criteris d'avaluació**: quins criteris del currículum treballa la pàgina.

!!! tip "Convencions"
    - Les comandes que comencen amb `$` s'executen com a usuari normal; les que necessiten privilegis porten `sudo`.
    - El domini del laboratori és `asix2.lan` i la xarxa interna és `192.168.80.0/24` (vegeu [Laboratori](laboratori.md)).
    - Substitueix les adreces i els noms pels del teu entorn.
