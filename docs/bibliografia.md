# Bibliografia i recursos

## Materials del mòdul

- IOC – Materials de l'MP08 Serveis de xarxa i internet (ASIX):
  <https://ioc.xtec.cat/materials/FP/Recursos/fp_asx_m08_/web/fp_asx_m08_htmlindex/material_pdf.html>
- IOC – Materials del mòdul 0375:
  <https://ioc.xtec.cat/materials/FP/Recursos/fp_asx_m0375_/web/fp_asx_m0375_htmlindex/material_pdf.html>
- Linux Professional Institute – Learning Materials (LPIC-1 101/102 i altres):
  <https://learning.lpi.org/en/learning-materials/all-materials/>

- W3Schools – HTML Multimedia (`<audio>` i `<video>`): <https://www.w3schools.com/html/html_media.asp>
- Exemple de `pjsip.conf` amb troncal SIP d'operador (Movistar): <https://github.com/wifreaks/PJSIP-Movistar/blob/main/pjsip.conf>

## Documentació oficial dels sistemes

- Ubuntu Server documentation: <https://ubuntu.com/server/docs>
- Ubuntu Server – Mail services: <https://ubuntu.com/server/docs/how-to/mail-services/>
- AlmaLinux Wiki: <https://wiki.almalinux.org/>
- Red Hat Enterprise Linux 10 documentation (compatible amb AlmaLinux 10): <https://docs.redhat.com/>

## Guies d'Ubuntu i de Red Hat per RA

| RA | Ubuntu Server | Red Hat Enterprise Linux 10 |
| --- | --- | --- |
| RA1 | [Install DNS](https://ubuntu.com/server/docs/how-to/networking/install-dns/) | [Managing networking infrastructure services](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html-single/managing_networking_infrastructure_services/index) |
| RA2 | [About DHCP](https://ubuntu.com/server/docs/explanation/networking/about-dhcp/) | [Providing DHCP services](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/managing_networking_infrastructure_services/providing-dhcp-services) |
| RA3 | [Introduction to web servers](https://ubuntu.com/server/docs/explanation/intro-to/web-servers/) | [Deploying web servers and reverse proxies](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/deploying_web_servers_and_reverse_proxies/index) |
| RA4 | [OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/#openssh-server) · [FTP](https://ubuntu.com/server/docs/how-to/networking/ftp/) | [Securing networks](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html-single/securing_networks/index) |
| RA5 | [Mail services](https://ubuntu.com/server/docs/how-to/mail-services/) | — |

Comparativa FTPS, FTPES i SFTP: <https://www.redeszone.net/tutoriales/servidores/ftps-ftpes-sftp-caracteristicas-diferencias/>

## Documentació dels serveis

| RA | Servei | Documentació |
| --- | --- | --- |
| RA1 | BIND 9 | <https://bind9.readthedocs.io/> |
| RA2 | ISC Kea | <https://kea.readthedocs.io/> |
| RA3 | Apache HTTP Server | <https://httpd.apache.org/docs/current/> |
| RA3 | Nginx | <https://nginx.org/en/docs/> |
| RA3 | Certbot / Let's Encrypt | <https://eff-certbot.readthedocs.io/> |
| RA4 | vsftpd | `man vsftpd.conf` |
| RA4 | OpenSSH | `man sshd_config` |
| RA4 | SFTPGo | <https://docs.sftpgo.com/> |
| RA5 | Postfix | <https://www.postfix.org/documentation.html> |
| RA5 | Dovecot | <https://doc.dovecot.org/> |
| RA5 | Rspamd | <https://rspamd.com/doc/> |
| RA6 | Prosody | <https://prosody.im/doc> |
| RA6 | INN | <https://www.eyrie.org/~eagle/software/inn/docs/> |
| RA6 | Mailman 3 | <https://docs.mailman3.org/> |
| RA7 | Icecast | <https://icecast.org/docs/> |
| RA7 | Asterisk | <https://docs.asterisk.org/> |
| RA7–RA8 | FFmpeg | <https://ffmpeg.org/documentation.html> |
| RA8 | MediaMTX | <https://github.com/bluenviron/mediamtx> |
| RA8 | Jitsi Meet | <https://jitsi.github.io/handbook/> |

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
| 7208, 6376, 7489 | SPF, DKIM i DMARC |
| 6120, 6121 | XMPP |
| 3977 | NNTP |
| 3261, 3550 | SIP i RTP |
| 8216 | HLS |
