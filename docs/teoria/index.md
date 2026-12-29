# Teoria per continguts oficials

Aquesta secció desenvolupa la teoria del mòdul seguint **literalment els títols dels continguts orientatius** del
currículum de Catalunya (mòdul 0375, perfil ciberseguretat, 2024). És **genèrica**: no depèn del maquinari ni del
programari del laboratori, i els exemples fan servir noms i adreces reservats per a documentació
(`example.com`, `192.0.2.0/24`, `2001:db8::/32`).

La secció **Guia del laboratori** del menú és complementària: explica com es posa en pràctica cada RA amb les eines
triades per al curs (Ubuntu Server, BIND, Kea, Apache, Nginx, Zentyal, FreePBX, Jitsi…).

| RA | Contingut oficial | Teoria | Guia del laboratori |
| --- | --- | --- | --- |
| RA1 | 1. Instal·lació i administració de serveis de noms de dominis | [Teoria](ra1.md) | [Laboratori](../ra1-dns.md) |
| RA2 | 2. Instal·lació i administració de serveis de configuració automàtica de xarxa | [Teoria](ra2.md) | [Laboratori](../ra2-dhcp.md) |
| RA3 | 3. Instal·lació i administració de servidors web | [Teoria](ra3.md) | [Laboratori](../ra3-web.md) |
| RA4 | 4. Instal·lació i administració de serveis de transferència de fitxers | [Teoria](ra4.md) | [Laboratori](../ra4-transferencia.md) |
| RA5 | 5. Instal·lació i administració del servei de correu electrònic | [Teoria](ra5.md) | [Laboratori](../ra5-correu.md) |
| RA6 | 6. Instal·lació i administració de serveis de missatgeria instantània, notícies i llistes de distribució | [Teoria](ra6.md) | [Laboratori](../ra6-missatgeria.md) |
| RA7 | 7. Instal·lació i administració del servei d'àudio | [Teoria](ra7.md) | [Laboratori](../ra7-audio.md) |
| RA8 | 8. Instal·lació i administració del servei de vídeo | [Teoria](ra8.md) | [Laboratori](../ra8-video.md) |

## Estructura de cada pàgina

1. **Apartats oficials** (1.1, 1.2…), amb el títol literal del currículum.
2. **Complements**: criteris d'avaluació que no tenen un contingut orientatiu propi (per exemple, el servei de
   notícies, la videoconferència, el monitoratge web o la documentació del servei). Estan marcats perquè es vegi
   que no formen part de la llista oficial de continguts, però sí dels criteris que s'avaluen.
3. **Aprofundiment**, amb sortides reals, casos i taules de diagnòstic, i **exercicis resolts**. Les sortides es comproven cada mes a Ubuntu 26.04.
4. **Glossari** i **autoavaluació** amb les respostes desplegables.
5. **Relació amb els criteris d'avaluació**: cada criteri oficial amb l'apartat on es treballa.
6. **Per saber-ne més**: RFC i documentació de referència.
