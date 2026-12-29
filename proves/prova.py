#!/usr/bin/env python3
"""Munta els serveis dels apunts en un Ubuntu 26.04 D'UN SOL ÚS, amb la configuració que surt a les pàgines, i els prova.
Ús: sudo python3 proves/prova.py --sí [dns dhcp web fitxers correu]      Canvia usuaris, serveis i /etc: mai en un equip de veritat."""
import grp, json, os, pathlib, re, subprocess, sys, time, traceback
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blocs import bloc

if '--sí' not in sys.argv or os.geteuid():
    sys.exit(__doc__)
IP1, IP2, CLI = '192.168.150.10', '192.168.150.11', '192.168.150.77'
os.environ.update(LC_ALL='C.UTF-8', DEBIAN_FRONTEND='noninteractive')
be, mal = 0, []


def sh(ordre, codi=0, entrada=None, t=120):
    r = subprocess.run(['bash', '-c', ordre], capture_output=True, text=True, input=entrada, timeout=t, errors='replace')
    if codi is not None and r.returncode != codi:
        raise AssertionError(f'{ordre.strip()[:160]}\n      codi {r.returncode}: {(r.stderr or r.stdout).strip()[-900:]}')
    return r.stdout + (r.stderr if codi is None else '')


def prova(nom):
    def embolcalla(f):
        global be
        try:
            f()
            be += 1
            print(f'BÉ    {nom}', flush=True)
        except Exception as e:
            mal.append(nom)
            detall = str(e) if isinstance(e, (AssertionError, LookupError)) else traceback.format_exc()
            print(f'FALLA {nom}\n      {detall}', flush=True)
        return f
    return embolcalla


def conte(text, *trossos):
    for x in trossos:
        assert x in text, f'no hi ha «{x}» a: {text.strip()[-700:]}'


def escriu(cami, text, mode=0o644):
    p = pathlib.Path(cami)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')
    p.chmod(mode)


def instala(paquets):
    sh(f'apt-get install -y -q {paquets}', t=600)


def espera(f, s=20):
    fi = time.time() + s
    while True:
        try:
            return f()
        except Exception:
            if time.time() > fi:
                raise
            time.sleep(1)


def xarxa():
    sh(f'''ip link show enp1s0 >/dev/null 2>&1 && exit 0
ip link add enp1s0 type bridge && ip addr add {IP1}/24 dev enp1s0 && ip link set enp1s0 up
for n in us2:{IP2} cli:{CLI}; do ns=${{n%%:*}}; ip netns add $ns; ip link add v$ns type veth peer name enp1s0 netns $ns
ip link set v$ns master enp1s0 up; ip -n $ns link set lo up; ip -n $ns link set enp1s0 up; ip -n $ns addr add ${{n#*:}}/24 dev enp1s0; done''')
    sh('apt-get update -q', t=300)


def dns():
    P = 'ra1-dns.md'
    instala('bind9 bind9-utils bind9-dnsutils')
    print('      versió', sh('named -v').strip())
    Z = '/var/lib/bind/db.asix2.lan'

    @prova('DNS: opcions i zones dels apunts passen named-checkconf i named-checkzone')
    def _():
        escriu('/etc/bind/named.conf.options', bloc(P, 'named.conf.options (Ubuntu)').replace('172.30.5.6; ', ''))
        sh('tsig-keygen -a hmac-sha256 ddns-key > /etc/bind/ddns.key; chgrp bind /etc/bind/ddns.key; chmod 640 /etc/bind/ddns.key')
        escriu('/etc/bind/named.conf.local', 'include "/etc/bind/ddns.key";\n' + bloc(P, 'named.conf.local (us1)'))
        escriu(Z, bloc(P, 'title="/var/lib/bind/db.asix2.lan"') + bloc(P, 'delegació a Windows Server'))
        escriu('/var/lib/bind/db.192.168.150', bloc(P, 'title="/var/lib/bind/db.192.168.150"'))
        sh('chown bind:bind /var/lib/bind/db.*')
        sh('named-checkconf')
        for l in ('named-checkzone asix2.lan ' + Z, 'named-checkzone 150.168.192.in-addr.arpa /var/lib/bind/db.192.168.150'):
            conte(bloc(P, 'sudo named-checkconf'), l)
            conte(sh(l), 'OK')
        sh('systemctl restart named')

    @prova('DNS: respostes de les ordres de verificació')
    def _():
        espera(lambda: conte(sh(f'dig @{IP1} www.asix2.lan'), ' aa ', IP1))
        conte(sh(f'dig @{IP1} asix2.lan MX +short'), '10 us2.asix2.lan.')
        conte(sh(f'dig @{IP1} -x {IP2} +short'), 'us2.asix2.lan.')

    @prova('DNS: el secundari rep la zona; una altra IP no la pot demanar')
    def _():
        escriu('/tmp/us2/etc/named.conf', 'options { directory "/var/cache/bind"; pid-file none; session-keyfile "/var/cache/bind/s.key"; listen-on { 192.168.150.11; }; listen-on-v6 { none; }; recursion no; };\ncontrols {};\n' + bloc(P, 'named.conf.local (us2)'))
        sh('''mkdir -p /tmp/us2/lib /tmp/us2/cache; chown bind /tmp/us2/lib /tmp/us2/cache; chmod 755 /tmp/us2 /tmp/us2/etc
ip netns exec us2 unshare -m bash -c 'mount --make-rprivate /; mount --bind /tmp/us2/etc /etc/bind; mount --bind /tmp/us2/lib /var/lib/bind; mount --bind /tmp/us2/cache /var/cache/bind; exec named -u bind -c /etc/bind/named.conf' ''')
        espera(lambda: conte(sh(f'dig @{IP2} asix2.lan SOA +short'), '2026120401'))
        conte(sh(f'ip netns exec cli dig @{IP1} asix2.lan AXFR', None), 'Transfer failed')

    @prova('DNS: canvi amb nsupdate signat, i NOTIFY cap al secundari')
    def _():
        o = bloc(P, 'nsupdate -k /etc/bind/ddns.key')
        sh(o[o.index('nsupdate -k'):])
        conte(sh(f'dig @{IP1} portatil01.asix2.lan +short'), '192.168.150.150')
        espera(lambda: conte(sh(f'dig @{IP2} portatil01.asix2.lan +short'), '192.168.150.150'))
        conte(sh(f'printf "server {IP1}\\nzone asix2.lan\\nupdate add x.asix2.lan. 60 A 1.2.3.4\\nsend\\n" | nsupdate', None), 'REFUSED')

    @prova('DNS: recursió per a la xarxa interna i DNSSEC (flag ad)')
    def _():
        espera(lambda: conte(sh(f'dig @{IP1} +dnssec www.isc.org'), ' ad'), 40)

    @prova('DNS: zona signada amb dnssec-policy')
    def _():
        c = pathlib.Path('/etc/bind/named.conf.local').read_text()
        extra = re.search(r'dnssec-policy[^}]*?;(?: inline-signing yes;)?', bloc(P, 'dnssec-policy default')).group(0)
        escriu('/etc/bind/named.conf.local', c.replace('file "/var/lib/bind/db.asix2.lan";', 'file "/var/lib/bind/db.asix2.lan"; ' + extra))
        sh('named-checkconf && systemctl restart named')
        espera(lambda: conte(sh(f'dig @{IP1} +dnssec www.asix2.lan'), 'RRSIG'), 40)


def dhcp():
    P = 'ra2-dhcp.md'
    instala('kea-dhcp4-server udhcpc tftpd-hpa tftp-hpa')
    print('      versió', sh('kea-dhcp4 -v').strip())

    def munta(extra=None):
        c = json.loads(bloc(P, 'title="/etc/kea/kea-dhcp4.conf"'))
        (extra or (lambda d: None))(c['Dhcp4'])
        pathlib.Path('/etc/kea/kea-dhcp4.conf').write_text(json.dumps(c, indent=2))        # com un editor: no toca els permisos
        sh(bloc(P, 'comprova la sintaxi').splitlines()[0])
        sh('systemctl restart kea-dhcp4-server; sleep 2; systemctl is-active kea-dhcp4-server')

    guio = '/tmp/udhcpc.sh'
    escriu(guio, '#!/bin/sh\n[ "$1" = bound ] && env | grep -E "^(ip|router|dns|domain|lease|boot_file|siaddr|ntpsrv)="\nexit 0\n', 0o755)
    demana = lambda mes='': sh(f'ip netns exec cli busybox udhcpc -i enp1s0 -n -q -t 5 -T 1 -s {guio} {mes} 2>&1')

    @prova('DHCP: un client rep adreça del rang i les opcions')
    def _():
        munta()
        o = espera(demana)
        n = int(re.search(r'^ip=192\.168\.150\.(\d+)', o, re.M)[1])
        assert 100 <= n <= 199, o
        conte(o, 'router=192.168.150.254', 'dns=192.168.150.10 192.168.150.11', 'domain=asix2.lan', 'lease=3600')

    @prova('DHCP: la reserva per MAC')
    def _():
        sh('ip -n cli link set enp1s0 address 52:54:00:aa:bb:cc')
        conte(espera(demana), 'ip=192.168.150.50')

    @prova('DHCP: classes BIOS/UEFI, opció 150 i integració amb DDNS, tot junt')
    def _():
        def extra(d):
            for t in ('"client-classes"', '"cisco-tftp", "code"', '"dhcp-ddns"'):
                d.update({k: d.get(k, []) + v if isinstance(v, list) else v for k, v in json.loads('{' + bloc(P, t) + '}').items()})
            d['dhcp-ddns']['enable-updates'] = False
        munta(extra)
        conte(espera(lambda: demana('-x 93:0007')), 'boot_file=bootx64.efi')
        conte(espera(lambda: demana('-x 93:0000')), 'boot_file=pxelinux.0')

    @prova('DHCPv6: RA amb M=1 i adreça, DNS i domini donats per Kea')
    def _():
        instala('kea-dhcp6-server radvd dhcpcd-base')
        abans = sh('cat /etc/resolv.conf')
        sh('ip -6 addr replace fd00:80::10/64 dev enp1s0 nodad')
        escriu('/etc/radvd.conf', bloc(P, 'title="/etc/radvd.conf"'))
        pathlib.Path('/etc/kea/kea-dhcp6.conf').write_text(bloc(P, 'title="/etc/kea/kea-dhcp6.conf"'))
        for l in bloc(P, 'kea-dhcp6 -t').splitlines()[:2]: sh(l)
        sh('sleep 3; systemctl is-active kea-dhcp6-server radvd')
        d = sh('ip netns exec cli timeout 45 dhcpcd -6 -B -1 -d -t 30 -C resolv.conf enp1s0 >/tmp/d6 2>&1 </dev/null; cat /tmp/d6; ip -n cli -6 addr show dev enp1s0; ip -n cli -6 route', None)
        assert re.search(r'inet6 fd00:80::(1[0-9a-f]{3}|50)/', d), d + sh('journalctl -u kea-dhcp6-server -u radvd -n 20 --no-pager -o cat', None)
        assert 'default' not in d.split('inet6', 1)[1], 'us1 s\'anuncia com a porta d\'enllaç:\n' + d
        conte(sh('cat /var/lib/kea/kea-leases6.csv'), 'fd00:80::')
        assert sh('cat /etc/resolv.conf') == abans, 'el client de prova ha canviat el DNS de l\'amfitrió'

    @prova('TFTP: descarregar un fitxer')
    def _():
        sh('echo prova > /srv/tftp/pxelinux.0; systemctl restart tftpd-hpa')
        sh(f'cd /tmp && {bloc("ra4-transferencia.md", "tftp-server        #").strip().splitlines()[-1]} && grep -q prova pxelinux.0')


def web():
    P = 'ra3-web.md'
    instala('apache2 apache2-utils php-fpm curl openssl')
    print('      versió', sh('apache2 -v | head -1; openssl version; php -v 2>/dev/null | head -1', None).strip())
    c = lambda url, mes='': sh(f'curl -s -o /tmp/r -w "%{{http_code}}" {mes} --resolve intranet.asix2.lan:80:{IP1} --resolve intranet.asix2.lan:443:{IP1} {url}; echo; cat /tmp/r', None)
    LLOC = '/etc/apache2/sites-available/intranet.asix2.lan.conf'

    @prova('Web: lloc virtual d\'Apache')
    def _():
        sh('systemctl stop nginx', None); sh('systemctl start apache2')
        escriu(LLOC, bloc(P, 'title="' + LLOC))
        for l in bloc(P, 'a2ensite intranet').strip().splitlines(): sh(l)
        conte(espera(lambda: c('http://intranet.asix2.lan/')), '200', 'Intranet')

    @prova('Web: PHP-FPM')
    def _():
        o = bloc(P, 'a2enconf php').replace('sudo apt install php-fpm\n', '')
        sh(o)
        conte(espera(lambda: sh('curl -s http://localhost/info.php')), 'FPM/FastCGI')
        sh('rm /var/www/html/info.php')

    for metode, marca, fitxer in (('Basic', 'htpasswd -c', 'AuthType Basic'), ('Digest', 'htdigest -c', 'AuthType Digest')):
        @prova(f'Web: autenticació {metode}')
        def _():
            sh('mkdir -p /var/www/intranet/privat; echo secret > /var/www/intranet/privat/index.html')
            o = bloc(P, marca)
            for l in o.strip().splitlines():
                l = l.split('#')[0]
                if 'pere' not in l:
                    sh(l.replace('htpasswd -c', 'htpasswd -ic').replace('sudo ', ''), entrada='Clau-de-prova1\n') if metode == 'Basic' else (
                        sh(l) if 'htdigest' not in l else sh('H=$(printf "anna:Zona privada:Clau-de-prova1" | md5sum | cut -d" " -f1); echo "anna:Zona privada:$H" > /etc/apache2/.htdigest'))
            escriu('/etc/apache2/conf-enabled/prova.conf', bloc(P, fitxer))
            sh('apachectl configtest && systemctl reload apache2; sleep 1')
            conte(c('http://intranet.asix2.lan/privat/'), '401')
            conte(c('http://intranet.asix2.lan/privat/', f'--{metode.lower()} -u anna:Clau-de-prova1'), '200', 'secret')
            sh('rm /etc/apache2/conf-enabled/prova.conf')

    @prova('Web: CA pròpia, HTTPS, redirecció, HSTS i HTTP/2')
    def _():
        sh('mkdir -p /root/ca && cd /root/ca && set -e\n' + bloc(P, 'CN=CA ASIX2').replace(' -aes-256-cbc', ''))
        sh('cd /root/ca && openssl verify -x509_strict -purpose sslserver -verify_hostname intranet.asix2.lan -CAfile ca.crt web.crt')
        sh('install -m 644 /root/ca/web.crt /etc/ssl/certs/intranet.crt; install -m 600 /root/ca/web.key /etc/ssl/private/intranet.key')
        a = bloc(P, '# Redirigeix HTTP')
        dalt, baix = a.split('# Dins del VirtualHost *:443')
        s = bloc(P, 'SSLEngine on').replace('</VirtualHost>', baix + '\n</VirtualHost>')
        escriu(LLOC, dalt + s)
        sh('a2enmod ssl headers http2'); conte(bloc(P, 'a2enmod ssl headers'), 'http2')
        sh('apachectl configtest && { systemctl restart apache2 || { journalctl -u apache2 -n 12 --no-pager -o cat; tail -8 /var/log/apache2/error.log; ss -ltnp; exit 1; } >&2; }')
        conte(c('http://intranet.asix2.lan/'), '301')
        o = espera(lambda: sh(f'curl -sI --http2 --cacert /root/ca/ca.crt --resolve intranet.asix2.lan:443:{IP1} https://intranet.asix2.lan/'))
        conte(o.lower(), 'http/2 200', 'strict-transport-security')
        assert sh(f'openssl s_client -connect {IP1}:443 -tls1_1 </dev/null >/dev/null 2>&1; echo $?').strip() != '0', 'accepta TLS 1.1'

    @prova('Web: lloc virtual de Nginx amb PHP')
    def _():
        sh('systemctl stop apache2'); instala('nginx')
        escriu('/etc/nginx/sites-available/intranet.asix2.lan', bloc(P, 'title="/etc/nginx/sites-available'))
        sh(bloc(P, 'ln -s /etc/nginx/sites-available').replace('reload', 'restart'))
        sh("echo '<?php echo 6*7;' > /var/www/intranet/p.php")
        conte(espera(lambda: c('http://intranet.asix2.lan/')), '200', 'Intranet')
        conte(c('http://intranet.asix2.lan/p.php'), '200', '42')
        sh('systemctl stop nginx')


def fitxers():
    P = 'ra4-transferencia.md'
    instala('openssh-server vsftpd lftp sshpass curl openssl')
    W = 'Clau-de-prova1'

    @prova('SFTP: usuari engabiat, sense shell')
    def _():
        o = bloc(P, 'groupadd sftponly').replace('sudo passwd pere', f'echo pere:{W} | chpasswd')
        sh(o)
        escriu('/etc/ssh/sshd_config.d/50-sftp.conf', bloc(P, 'title="/etc/ssh/sshd_config.d/50-sftp.conf"'))
        sh('mkdir -p /run/sshd; sshd -t && systemctl restart ssh')
        S = f'sshpass -p {W} sftp -o StrictHostKeyChecking=no -o PubkeyAuthentication=no -o BatchMode=no -b - pere@{IP1}'
        conte(sh(S + ' || (journalctl -u ssh -n 15 --no-pager >&2; false)', entrada='pwd\nput /etc/hostname pujades/h\nls pujades\n'), 'working directory: /\n', 'pujades/h')
        conte(sh(f'sshpass -p {W} ssh -o StrictHostKeyChecking=no -o PubkeyAuthentication=no pere@{IP1} id', None), 'sftp')

    @prova('FTP: la configuració dels apunts arrenca; anònim i usuari engabiat')
    def _():
        escriu('/etc/vsftpd.conf', bloc(P, 'title="/etc/vsftpd.conf'))
        o = bloc(P, 'LLEGEIX.txt').replace('sudo passwd anna', f'echo anna:{W} | chpasswd')
        sh('mkdir -p /srv/ftp/usuaris; userdel -r anna 2>/dev/null; true')
        sh('set -e\n' + o)
        sh('sleep 1; systemctl is-active vsftpd')
        conte(sh(f'curl -s ftp://{IP1}/LLEGEIX.txt'), 'Benvinguts')
        sh(f'curl -s -T /etc/hostname -u anna:{W} ftp://{IP1}/fitxers/h')
        conte(sh(f'curl -s -T /etc/hostname -u anna:{W} ftp://{IP1}/h; echo codi=$?', None), 'codi=25')
        conte(sh(f'lftp -e "set ftp:passive-mode off; ls fitxers; bye" -u anna,{W} {IP1}'), ' h')

    @prova('FTPS: TLS obligatori')
    def _():
        sh('openssl req -x509 -nodes -days 30 -newkey rsa:2048 -keyout /etc/ssl/private/ftp.key -out /etc/ssl/certs/ftp.crt -subj /CN=ftp.asix2.lan 2>/dev/null')
        escriu('/etc/vsftpd.conf', bloc(P, 'title="/etc/vsftpd.conf') + '\n' + bloc(P, 'ssl_enable=YES'))
        sh('systemctl restart vsftpd; sleep 1; systemctl is-active vsftpd')
        conte(sh(f'curl -s -u anna:{W} ftp://{IP1}/fitxers/; echo codi=$?', None), 'codi=67')
        conte(sh(f'curl -s -k --ssl-reqd -u anna:{W} ftp://{IP1}/fitxers/'), ' h')


def correu():
    P = 'ra5-correu.md'
    W = 'Clau-de-prova1'
    sh('echo "postfix postfix/main_mailer_type select Internet Site" | debconf-set-selections; echo "postfix postfix/mailname string asix2.lan" | debconf-set-selections')
    instala('postfix mailutils dovecot-imapd dovecot-pop3d dovecot-lmtpd swaks openssl curl')
    print('      versió', sh('postconf mail_version; dovecot --version').strip())
    sh(f'grep -q us2.asix2.lan /etc/hosts || echo "{IP1} us2.asix2.lan" >> /etc/hosts')
    sh('openssl req -x509 -nodes -days 30 -newkey rsa:2048 -keyout /etc/ssl/private/correu.key -out /etc/ssl/certs/correu.crt -subj /CN=us2.asix2.lan -addext subjectAltName=DNS:us2.asix2.lan 2>/dev/null')
    for u in ('anna', 'pere'):
        sh(f'id {u} >/dev/null 2>&1 && userdel -r {u} 2>/dev/null; useradd -m -s /bin/bash {u} && echo {u}:{W} | chpasswd', None)

    @prova('Correu: main.cf dels apunts, sense avisos de Postfix')
    def _():
        t = pathlib.Path('/etc/postfix/main.cf').read_text()
        nou = bloc(P, 'main.cf (fragment)') + '\n' + bloc(P, 'main.cf (afegir)')
        claus = set(re.findall(r'^(\w+)\s*=', nou, re.M))
        vell = '\n'.join(l for l in t.splitlines() if not (m := re.match(r'(\w+)\s*=', l)) or m[1] not in claus)
        escriu('/etc/postfix/main.cf', vell + '\n' + nou)
        m = pathlib.Path('/etc/postfix/master.cf').read_text()
        escriu('/etc/postfix/master.cf', m + '\n' + bloc(P, 'master.cf (descomenta)'))
        escriu('/etc/aliases', bloc(P, 'title="/etc/aliases"'))
        a = sh('postfix check 2>&1 | grep -vE "^updating |etc/resolv.conf$|^$"; postconf -n 2>&1 >/dev/null; newaliases 2>&1', None)
        assert not a.strip(), a
        conte(sh('postconf -h message_size_limit smtpd_tls_security_level'), '26214400\nmay')

    @prova('Correu: Dovecot accepta la configuració i crea els sockets')
    def _():
        d = bloc(P, 'dovecot_config_version = ')
        escriu('/etc/dovecot/conf.d/99-asix2.conf', re.sub(r'^dovecot_(config|storage)_version.*$', '', d, flags=re.M))
        sh('doveconf -n >/dev/null && systemctl restart dovecot postfix; sleep 2; systemctl is-active dovecot postfix')
        sh('test -S /var/spool/postfix/private/auth && test -S /var/spool/postfix/private/dovecot-lmtp')

    @prova('Correu: lliurament local i àlies, a Maildir')
    def _():
        sh('echo Prova | mail -s Hola pere@asix2.lan; echo Info | mail -s Alies info@asix2.lan')
        try:
            espera(lambda: conte(sh('cat ~pere/Maildir/new/*'), 'Subject: Hola', 'Subject: Alies'), 25)
        except AssertionError:
            raise AssertionError(sh('journalctl -u postfix -u "postfix@*" -u dovecot -n 25 --no-pager -o cat; find ~pere/Maildir; doveconf -n', None))

    S = 'swaks --to pere@asix2.lan --from anna@asix2.lan --server us2.asix2.lan --port 587'

    @prova('Correu: enviament autenticat pel 587, només amb TLS')
    def _():
        conte(sh(f'{S} --tls --auth-user anna --auth-password {W}'), '250 2.0.0')
        conte(sh(f'{S} --auth-user anna --auth-password {W}', None), 'STARTTLS')
        conte(sh(f'{S} --tls', None), 'denied')

    @prova('Correu: no és open relay')
    def _():
        conte(sh(f'ip netns exec cli swaks --to algu@example.com --from x@example.net --server {IP1} --port 25', None), 'elay access denied')

    @prova('Correu: IMAPS sí, IMAP sense xifrar no')
    def _():
        conte(sh(f'curl -s --cacert /etc/ssl/certs/correu.crt -u pere:{W} "imaps://us2.asix2.lan/INBOX;MAILINDEX=1"'), 'Subject:')
        conte(sh(f'curl -s -u pere:{W} imap://us2.asix2.lan/; echo codi=$?', None), 'codi=')
        assert 'codi=0' not in sh(f'ip netns exec cli curl -s -u pere:{W} imap://{IP1}/; echo codi=$?', None), 'accepta contrasenyes en clar'

    @prova('Correu: les restriccions de recepció són vàlides')
    def _():
        r = bloc(P, 'restriccions de recepció')
        escriu('/etc/postfix/main.cf', pathlib.Path('/etc/postfix/main.cf').read_text() + '\n' + r)
        a = sh('postfix check 2>&1 | grep -vE "^updating |etc/resolv.conf$|^$"; postconf -n 2>&1 >/dev/null', None)
        assert not a.strip(), a
        sh('systemctl reload postfix; sleep 1')
        conte(sh(f'{S} --tls --auth-user anna --auth-password {W}'), '250 2.0.0')


print(sh('. /etc/os-release; echo "$PRETTY_NAME"').strip())
xarxa()
for part in [a for a in sys.argv[1:] if a != '--sí'] or ['dns', 'dhcp', 'web', 'fitxers', 'correu']:
    print(f'== {part}', flush=True)
    try:
        globals()[part]()
    except Exception:
        mal.append(part)
        print(f'FALLA {part}: {traceback.format_exc()}')
print(f'\n{be} bé, {len(mal)} malament')
sys.exit(bool(mal))
