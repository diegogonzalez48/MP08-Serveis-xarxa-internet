# Bibliografia i recursos

La documentació oficial dels serveis és en anglès: llegir-la i aplicar-la és part de l'avaluació
(criteris 3.11* i 5.10*).

## Materials de teoria

- IOC – [ASIX M08 Serveis de xarxa i internet](https://ioc.xtec.cat/materials/FP/Recursos/fp_asx_m08_/web/fp_asx_m08_htmlindex/material_pdf.html)
- IOC – [ASIX M0375 Serveis de xarxa i internet](https://ioc.xtec.cat/materials/FP/Recursos/fp_asx_m0375_/web/fp_asx_m0375_htmlindex/material_pdf.html)
- IOC – [SMX M0227](https://ioc.xtec.cat/materials/FP/Recursos/fp_smx_m0227_/web/fp_smx_m0227_htmlindex/material_pdf.html) (referència de grau mitjà)
- LPI Learning – [101-500](https://learning.lpi.org/en/learning-materials/101-500/), [102-500](https://learning.lpi.org/en/learning-materials/102-500/), [client DNS 109.4](https://learning.lpi.org/en/learning-materials/102-500/109/109.4/), [MTA 108.3](https://learning.lpi.org/en/learning-materials/102-500/108/108.3/) i [tots els materials](https://learning.lpi.org/en/learning-materials/all-materials/)
- [LPIC-2 book (202)](https://github.com/lpic2book/src/): correu [211.0](https://lpic2book.github.io/src/lpic2.211.0/), [211.1](https://lpic2book.github.io/src/lpic2.211.1/), [211.2](https://lpic2book.github.io/src/lpic2.211.2/) i [211.3](https://lpic2book.github.io/src/lpic2.211.3/)
- Llibres de Garceta: [ISBN 978-84-1622-832-4](https://www.garceta.es/catalogo/libro.php?ISBN=978-84-1622-832-4&idd=12) i [ISBN 978-84-1622-861-4](https://www.garceta.es/catalogo/libro.php?ISBN=978-84-1622-861-4&idd=12)

## Guies oficials per RA

| RA | Ubuntu Server 26.04 | Altres plataformes |
| --- | --- | --- |
| RA1 | [Instal·lar DNS (BIND 9)](https://ubuntu.com/server/docs/how-to/networking/install-dns/) · [DNSSEC](https://ubuntu.com/server/docs/how-to/networking/install-dnssec/) | [RHEL 10: Managing networking infrastructure services](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html-single/managing_networking_infrastructure_services/index) |
| RA2 | [Sobre DHCP](https://ubuntu.com/server/docs/explanation/networking/about-dhcp/) · [ISC Kea](https://ubuntu.com/server/docs/how-to/networking/install-isc-kea/) · [Netboot amd64](https://ubuntu.com/server/docs/how-to/installation/how-to-netboot-the-server-installer-on-amd64/) | [RHEL 10: Providing DHCP services](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/managing_networking_infrastructure_services/providing-dhcp-services) · [iPXE](https://ipxe.org/howto/dhcpd) |
| RA3 | [Introducció als servidors web](https://ubuntu.com/server/docs/explanation/intro-to/web-servers/) · [Instal·lar Apache2](https://ubuntu.com/server/docs/how-to/web-services/install-apache2/) · [Mòduls d'Apache2](https://ubuntu.com/server/docs/how-to/web-services/use-apache2-modules/) · [Certificats TLS](https://ubuntu.com/server/docs/how-to/security/obtain-tls-certificates/) | [RHEL 10: Deploying web servers and reverse proxies](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/deploying_web_servers_and_reverse_proxies/index) · Microsoft Learn (IIS) |
| RA4 | [Servidor OpenSSH](https://ubuntu.com/server/docs/how-to/security/openssh-server/) · [FTP](https://ubuntu.com/server/docs/how-to/networking/ftp/) | [RHEL 10: Securing networks](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html-single/securing_networks/index) |
| RA5 | [Postfix](https://ubuntu.com/server/docs/how-to/mail-services/install-postfix/) · [Dovecot](https://ubuntu.com/server/docs/how-to/mail-services/install-dovecot/) | [Zentyal – Correu](https://academy.zentyal.com/en/mail.html) |
| RA6 | — | [Zentyal – Jabber](https://academy.zentyal.com/en/jabber.html) · [Servidors](https://xmpp.org/software/servers/) i [clients](https://xmpp.org/software/clients/) XMPP |
| RA7 | — | FreePBX 17 (Sangoma) · [Icecast](https://icecast.org/docs/) |
| RA8 | — | [MediaMTX](https://github.com/bluenviron/mediamtx) · [Jitsi Meet](https://jitsi.github.io/handbook/) |

Altres: [notes de la versió Ubuntu 26.04 LTS](https://documentation.ubuntu.com/release-notes/26.04/) ·
[canvis RHEL 9 → 10](https://docs.redhat.com/en/documentation/Red_Hat_Enterprise_Linux/10/html/considerations_in_adopting_rhel_10/infrastructure-services) ·
[paquets retirats a RHEL 10](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/plan-removed_packages).

## Per serveis

- Certificats: [Let's Encrypt](https://letsencrypt.org/ca/), [Certbot](https://certbot.eff.org/) i [connectors DNS de Certbot](https://eff-certbot.readthedocs.io/en/stable/using.html#dns-plugins)
- FTP davant de SFTP: [RedesZone – FTPS, FTPES i SFTP](https://www.redeszone.net/tutoriales/servidores/ftps-ftpes-sftp-caracteristicas-diferencias/)
- Correu gestionat (comparativa): [Microsoft 365 Business](https://www.microsoft.com/es-es/microsoft-365/business), [Exchange Online](https://www.microsoft.com/es-es/microsoft-365/exchange/compare-microsoft-exchange-online-plans), [Google Workspace](https://workspace.google.com/pricing?hl=es-419), [Zentyal](https://zentyal.com/community) i [Zimbra](https://www.zimbra.com/product/edition-comparison/)
- Àudio i vídeo: [W3Schools – HTML Multimedia](https://www.w3schools.com/html/html_media.asp), [exemple de `pjsip.conf` amb troncal d'operador](https://github.com/wifreaks/PJSIP-Movistar/blob/main/pjsip.conf) i [memòria UPC sobre serveis multimèdia](https://upcommons.upc.edu/bitstream/handle/2099.1/18245/memoria.pdf)
- Podcast: [validador de canals del W3C](https://validator.w3.org/feed/)

## Documentació dels serveis

| RA | Servei | Documentació |
| --- | --- | --- |
| RA1 | BIND 9 | <https://bind9.readthedocs.io/> |
| RA2 | ISC Kea | <https://kea.readthedocs.io/> |
| RA3 | Apache HTTP Server | <https://httpd.apache.org/docs/current/> |
| RA3 | Nginx | <https://nginx.org/en/docs/> |
| RA3 | Zabbix | <https://www.zabbix.com/documentation/8.0/en/manual> |
| RA4 | vsftpd · OpenSSH | `man vsftpd.conf` · `man sshd_config` |
| RA4 | SFTPGo | <https://docs.sftpgo.com/> |
| RA5 | Postfix | <https://www.postfix.org/documentation.html> |
| RA5 | Dovecot | <https://doc.dovecot.org/> |
| RA6 | Prosody · ejabberd | <https://prosody.im/doc> · <https://www.ejabberd.im/> |
| RA6 | INN | <https://www.eyrie.org/~eagle/software/inn/docs/> |
| RA6 | Mailman 3 | <https://docs.mailman3.org/> |
| RA7 | Asterisk | <https://docs.asterisk.org/> |
| RA7–RA8 | FFmpeg | <https://ffmpeg.org/documentation.html> |

## RFC de referència

| RFC | Tema |
| --- | --- |
| 1034, 1035 | DNS |
| 2136, 8945 | Actualitzacions dinàmiques de DNS i TSIG |
| 2131, 2132 | DHCP i opcions |
| 9110, 9112, 9113, 9114 | HTTP, HTTP/1.1, HTTP/2, HTTP/3 |
| 8446 | TLS 1.3 |
| 959, 4217 | FTP i FTP sobre TLS |
| 5321, 5322 | SMTP i format dels missatges |
| 9051, 1939 | IMAP4rev2 i POP3 |
| 7208, 6376, 9989 | SPF, DKIM i DMARC (la 9989 substitueix la 7489) |
| 6120, 6121 | XMPP |
| 3977 | NNTP |
| 3261, 3550 | SIP i RTP |
| 8216 | HLS |

## Certificacions (reforç)

- LPI: [resum de certificacions](https://www.lpi.org/our-certifications/summary-of-certifications), [101/102](https://www.lpi.org/our-certifications/exam-101-102-objectives/), [201/202](https://www.lpi.org/our-certifications/exam-201-202-objectives/) (DNS, DHCP, web, correu, fitxers) i [303](https://www.lpi.org/our-certifications/exam-303-objectives/) (seguretat i DNSSEC)
- Microsoft: [Windows Server Hybrid Administrator](https://learn.microsoft.com/en-us/credentials/certifications/windows-server-hybrid-administrator/) i [MS-700 Teams Administrator](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ms-700)

## Full de ruta d'ampliació: Services Engineering 2026

| Nivell | Àmbits | On es treballa |
| --- | --- | --- |
| Treballat al mòdul | DNS (BIND 9, zones, delegació, TSIG, DNS dinàmic), DHCP amb Kea i arrencada per xarxa (PXE), servidors web (Apache, Nginx, IIS), TLS i certificats (CA pròpia, Let's Encrypt), monitoratge i estadístiques (Zabbix, GoAccess, Matomo), SFTP i FTPS, correu (Postfix, Dovecot, SPF, DKIM, DMARC, S/MIME, OpenPGP) amb Zentyal, XMPP, notícies (NNTP) i llistes de distribució, streaming d'àudio (Icecast), telefonia IP (SIP, RTP, FreePBX), vídeo (HLS, WebRTC, MediaMTX) i videoconferència (Jitsi Meet) | A1–A8 |
| Ampliació opcional | DNSSEC, iPXE i HTTP boot, Kea amb DNS dinàmic i alta disponibilitat, Nginx com a proxy invers, HTTP/3 i QUIC, Caddy o Traefik, contenidors amb Docker i Podman (Pt0), Ansible per desplegar serveis, Matrix, FreePBX amb troncal real, repetició de pràctiques a AlmaLinux 10 | Nivell d'ampliació de cada pràctica |
| Altres mòduls | Assegurament de serveis (fail2ban, WAF, capçaleres, TLS estricte), auditoria i anàlisi de vulnerabilitats (Greenbone, OWASP ZAP), forense a partir dels registres, VLAN de veu i 802.1X, directori i inici de sessió únic (Samba AD, LDAP), SNMP i syslog a Zabbix, integració de la infraestructura | C037, C038, 0370, 0374, 0379 |
| Fora d'abast del cicle | Kubernetes (ingress, service mesh), DNS anycast i CDN, correu a gran escala i reputació d'enviament, Exchange Server híbrid, troncals SIP d'operador i IMS/VoLTE, streaming a gran escala (CDN, DRM, codificació adaptativa en directe), observabilitat amb OpenTelemetry, PKI corporativa (ACME intern, HSM) | Estada a l'empresa, LPIC-2/LPIC-3, RHCE i formació posterior |
