#!/usr/bin/env python3
"""Executa en un Ubuntu 26.04 D'UN SOL ÚS els exemples de les pàgines de teoria i comprova que les sortides que s'hi mostren són les reals.
Ús: sudo python3 proves/teoria.py --sí      Canvia usuaris, serveis i /etc: mai en un equip de veritat."""
import json, os, pathlib, re, shutil, socket, subprocess, sys, time, traceback, xml.dom.minidom
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blocs import DOCS, bloc

if '--sí' not in sys.argv or os.geteuid():
    sys.exit(__doc__)
PAQUETS = '''bind9 bind9-utils bind9-dnsutils kea-dhcp4-server isc-dhcp-client nginx apache2 curl openssl vsftpd openssh-server quota
postfix swaks gnupg inn2 ffmpeg icecast2'''
T = pathlib.Path('/t')
be, mal, saltades = 0, [], 0


class Saltada(Exception):
    pass


def sh(ordre, codi=0, t=120):
    # A un fitxer i no a una canonada: els dimonis que queden en marxa no la bloquegen.
    with open('/tmp/sortida', 'w+b') as f:
        r = subprocess.run(['bash', '-c', ordre], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=t)
        f.seek(0)
        o = f.read().decode(errors='replace')
    if codi is not None and r.returncode != codi:
        raise AssertionError(f'{ordre.strip()[:200]}\n      codi {r.returncode}: {o.strip()[-900:]}')
    return o


if '--dins' not in sys.argv:
    os.environ.update(LC_ALL='C.UTF-8', DEBIAN_FRONTEND='noninteractive')
    sh('echo "postfix postfix/main_mailer_type select Local only" | debconf-set-selections')
    if '--sense-apt' not in sys.argv:
        sh('apt-get update -q', t=300)
        sh('apt-get install -y -q ' + ' '.join(PAQUETS.split()), t=900)
    if pathlib.Path('/run/systemd/system').exists():
        sh('systemctl stop named kea-dhcp4-server nginx apache2 vsftpd postfix inn2 icecast2', None)
        sh('aa-teardown', None)            # els dimonis s'engeguen a mà amb fitxers fora dels camins habituals
    net = {k: os.environ[k] for k in ('PATH', 'LC_ALL', 'DEBIAN_FRONTEND')} | {'HOME': '/root'}
    os.execvpe('unshare', ['unshare', '-n', '-u', '-m', sys.executable, os.path.abspath(__file__), '--sí', '--dins'], net)


def prova(nom):
    def embolcalla(f):
        global be, saltades
        try:
            f()
            be += 1
            print(f'BÉ    {nom}', flush=True)
        except Saltada as e:
            saltades += 1
            print(f'NO PROVADA {nom} ({e})', flush=True)
        except Exception as e:
            mal.append(nom)
            print(f'FALLA {nom}\n      {e if isinstance(e, (AssertionError, LookupError)) else traceback.format_exc()}', flush=True)
        return f
    return embolcalla


def conte(text, *trossos):
    for x in trossos:
        assert x in text, f'no hi ha «{x}» a: {text.strip()[-900:]}'


def igual(ra, sortida, *trossos):
    """El tros surt a la pàgina de teoria i també a la sortida real (sense comptar els espais)."""
    net = lambda s: re.sub(r'\s+', ' ', s)
    pag = net((DOCS / f'teoria/ra{ra}.md').read_text(encoding='utf-8'))
    for x in trossos:
        assert net(x) in pag, f'la pàgina teoria/ra{ra}.md no diu «{x}»'
        assert net(x) in net(sortida), f'la sortida real no té «{x}»: {sortida.strip()[-900:]}'


def escriu(cami, text):
    p = pathlib.Path(cami)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')
    return p


def espera(f, s=20):
    fi = time.time() + s
    while True:
        try:
            return f()
        except Exception:
            if time.time() > fi:
                raise
            time.sleep(.5)


shutil.rmtree(T, ignore_errors=True)
T.mkdir()
os.chdir(T)
escriu('/t/hosts', '127.0.0.1 localhost news.example.com radio.example.com\n192.0.2.80 www.example.com example.com ftp.example.com\n192.0.2.25 mx.example.net\n')
sh('mount --bind /t/hosts /etc/hosts; hostname news.example.com; ip link set lo up; for a in 192.0.2.53 198.51.100.53 192.0.2.80 192.0.2.25; do ip addr add $a/32 dev lo; done')
print(sh('. /etc/os-release; echo "$PRETTY_NAME"').strip())
print(sh("dpkg-query -W -f '      ${Package} ${Version}\\n' bind9 kea-dhcp4-server nginx apache2 curl openssl vsftpd openssh-server postfix inn2 ffmpeg icecast2").rstrip())

# ── RA1 ──
P = 'teoria/ra1.md'
D = 'dig @192.0.2.53 '


def named():
    sh('pkill -x named; sleep 1; for x in p s; do named -c /t/$x/n.conf -g >/t/$x/log 2>&1 & done')
    espera(lambda: conte(sh(D + 'example.com SOA +short'), 'hostmaster'))


@prova('RA1: la zona d\'exemple, la delegació i la transferència amb TSIG')
def _():
    sh('mkdir -p p s; tsig-keygen -a hmac-sha256 xfer > xfer.key')
    secret = re.search(r'secret "([^"]+)"', pathlib.Path('xfer.key').read_text())[1]
    escriu('p/example.com.zone', bloc(P, '$ORIGIN example.com.\n$TTL') + bloc(P, 'bcn      IN NS'))
    pri, sec = bloc(P, 'also-notify').replace('********', secret).split('// Secundari')
    for d, ip, c in ('p', '192.0.2.53', pri), ('s', '198.51.100.53', sec):
        escriu(f'{d}/n.conf', f'options {{ directory "/t/{d}"; pid-file none; session-keyfile none; listen-on {{ {ip}; }}; listen-on-v6 {{ none; }}; recursion no; }}; controls {{}};\n{c}')
        sh(f'named-checkconf {d}/n.conf')
    named()
    espera(lambda: conte(sh('dig @198.51.100.53 example.com SOA +short'), '2026121401'))
    igual(1, sh(D + 'example.com AXFR', None), '; Transfer failed.')
    conte(sh(D + '-k xfer.key example.com AXFR'), 'web1.example.com.')


@prova('RA1: les capçaleres de dig i la taula de resultats')
def _():
    igual(1, sh(D + 'www.example.com A'), ';; flags: qr aa rd; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1', ';; WARNING: recursion requested but not available',
          'www.example.com. 3600 IN CNAME web1.example.com.', 'web1.example.com. 3600 IN A 192.0.2.80')
    igual(1, sh(D + 'intranet.bcn.example.com A'), ';; flags: qr rd; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 2',
          'bcn.example.com. 3600 IN NS ns1.bcn.example.com.', 'ns1.bcn.example.com. 3600 IN A 198.51.100.53')
    conte(sh(D + 'mail.example.com AAAA'), 'NOERROR', 'ANSWER: 0', 'SOA')
    conte(sh(D + 'nope.example.com A'), 'NXDOMAIN', 'SOA')
    conte(sh(D + 'www.example.org A'), 'REFUSED')


@prova('RA1: els missatges de named-checkzone')
def _():
    z = pathlib.Path('p/example.com.zone').read_text()
    escriu('z1', z + '@ IN CNAME web1\n')
    igual(1, sh('named-checkzone example.com z1', 1), 'example.com: CNAME and other data')
    escriu('z2', z + '@ IN MX 20 www\n')
    igual(1, sh('named-checkzone example.com z2'), "example.com/MX 'www.example.com' is a CNAME (illegal)")
    escriu('z3', z.replace('CNAME web1', 'CNAME web1.example.com'))
    igual(1, sh('named-checkzone -D example.com z3'), 'web1.example.com.example.com.')


@prova('RA1: la zona inversa de l\'exercici 2')
def _():
    escriu('inv', bloc(P, '$ORIGIN 100.51.198'))
    conte(sh('named-checkzone 100.51.198.in-addr.arpa inv'), 'OK')


def serveix():
    sh('pkill -x named; sleep 1; cd q; echo \'options { directory "/t/q"; pid-file none; session-keyfile none; listen-on { 192.0.2.53; }; listen-on-v6 { none; }; recursion no; }; controls {}; zone "example.com" { type primary; file "example.com.zone.signed"; };\' > n.conf; named -c /t/q/n.conf -g >log 2>&1 &')
    espera(lambda: conte(sh(D + 'example.com SOA +short'), 'hostmaster'))


@prova('RA1: DNSSEC amb la política «default»: una sola clau, i la caducitat trenca la validació')
def _():
    c = pathlib.Path('p/n.conf').read_text()
    escriu('p/n.conf', c.replace('file "example.com.zone";', 'file "example.com.zone"; dnssec-policy default; inline-signing yes;'))
    named()
    r = espera(lambda: re.search(r'RRSIG\s+A 13 3 3600 \d+ \d+ (\d+) example', sh(D + '+dnssec web1.example.com A')) or 1 / 0)
    claus = re.findall(r'DNSKEY\s+(\d+) 3 13', sh(D + 'example.com DNSKEY'))
    assert claus == ['257'], claus
    ds = sh('dnssec-dsfromkey p/Kexample.com*.key')
    conte(ds, f'IN DS {r[1]} 13 2 ')
    pag = re.search(r'IN DS\s+(\d+) 13 2.*?(\d+) example\.com\.', bloc(P, 'IN DS'), re.S)
    assert pag[1] == pag[2], 'amb una CSK, el DS i la signatura han de tenir el mateix identificador'
    sh('mkdir q; cp p/example.com.zone q; cd q; dnssec-keygen -q -a 13 example.com >/dev/null; dnssec-keygen -q -a 13 -f KSK example.com > ksk; dnssec-signzone -S -o example.com example.com.zone')
    serveix()
    conte(sh(f'''cd q; echo 'trust-anchors {{ example.com. static-key 257 3 13 "'$(grep -h DNSKEY $(cat ksk).key | sed 's/.*13 //; s/ //g')'"; }};' > a; delv -a a +root=example.com @192.0.2.53 web1.example.com A'''), 'fully validated')
    sh('cd q; dnssec-signzone -S -P -s 20260101000000 -e 20260201000000 -o example.com example.com.zone')
    serveix()
    conte(sh('cd q; delv -a a +root=example.com @192.0.2.53 web1.example.com A', None), 'expired')


sh('pkill -x named', None)

# ── RA2 ──
P = 'teoria/ra2.md'


@prova('RA2: la configuració de Kea, la reserva i els missatges del registre')
def _():
    sh('ip link add eth0 type veth peer name c0; ip addr add 192.0.2.1/24 dev eth0; ip link set eth0 up; mkdir -p /run/kea; chmod 750 /run/kea')
    c = json.loads(bloc(P, '"Dhcp4"', 'json'))
    c['Dhcp4']['lease-database']['persist'] = False
    c['Dhcp4']['valid-lifetime'] = 28800
    c['Dhcp4']['loggers'] = [{'name': 'kea-dhcp4', 'severity': 'INFO', 'output-options': [{'output': 'stdout'}]}]
    escriu('k.json', json.dumps(c))
    # El client, en una altra xarxa: només s'hi mou la interfície c0. Kea s'engega després, amb l'enllaç ja actiu.
    sh('''unshare -n sleep 60 & P=$!; sleep 1; ip link set c0 netns $P; N="nsenter -t $P -n"
$N ip link set c0 name eth0; $N ip link set eth0 address 52:54:00:aa:bb:cc; $N ip link set eth0 up; sleep 1
kea-dhcp4 -t k.json && { kea-dhcp4 -c k.json >kea.log 2>&1 & }; sleep 3
$N timeout 30 dhclient -v -1 -d -pf /t/dh.pid -lf /t/dh.leases -sf /bin/true eth0 >dh.log 2>&1 & sleep 8; pkill -x dhclient; kill $P''')
    dh, k = pathlib.Path('dh.log').read_text(), pathlib.Path('kea.log').read_text()
    igual(2, dh, 'DHCPDISCOVER on eth0 to 255.255.255.255 port 67', 'DHCPOFFER of 192.0.2.20 from 192.0.2.1', 'DHCPREQUEST for 192.0.2.20 on eth0 to 255.255.255.255 port 67',
          'DHCPACK of 192.0.2.20 from 192.0.2.1', 'bound to 192.0.2.20 -- renewal in')
    igual(2, k, 'DHCP4_LEASE_OFFER', 'lease 192.0.2.20 will be offered', 'DHCP4_LEASE_ALLOC', 'lease 192.0.2.20 has been allocated for 28800 seconds')


@prova('RA2: Kea no arrenca amb un rang fora de la subxarxa')
def _():
    sh('pkill -x kea-dhcp4; sed "s#192.0.2.0/24#198.51.100.0/24#" k.json > k2.json')
    igual(2, sh('kea-dhcp4 -t k2.json', 1), 'a pool of type V4, with the following address range: 192.0.2.50-192.0.2.199', 'does not match the prefix of a subnet: 198.51.100.0/24 to which it is being added')


sh('ip link del eth0', None)

# ── RA3 ──
P = 'teoria/ra3.md'
C = 'curl -sS --cacert r.crt '


@prova('RA3: els llocs virtuals d\'Apache i de Nginx tenen la sintaxi correcta')
def _():
    sh('mkdir -p /var/www/example /var/www/intranet; a2enmod -q auth_basic; touch /etc/apache2/.htpasswd')
    escriu('/etc/apache2/sites-enabled/teoria.conf', '\n'.join(bloc(P, x, 'apache') for x in ('ServerAlias example.com', '<Directory /var/www/intranet>', 'AuthType Basic')))
    try:
        conte(sh('apachectl -t'), 'Syntax OK')
        conte(sh('apachectl -S'), 'www.example.com', 'intranet.example.com')
    finally:
        os.remove('/etc/apache2/sites-enabled/teoria.conf')
    v = bloc(P, 'example-access.log', 'nginx')
    escriu('v.conf', 'pid /t/v.pid; events {} http {' + v[:v.rindex('}')] + bloc(P, 'location /admin/', 'nginx') + '} }')
    conte(sh('nginx -t -c /t/v.conf'), 'syntax is ok')


@prova('RA3: curl -v i la cadena de certificats')
def _():
    sh('''q() { openssl "$@" 2>/dev/null; }; CA='basicConstraints=critical,CA:TRUE\\nkeyUsage=critical,keyCertSign,cRLSign'
q req -x509 -newkey rsa:2048 -nodes -keyout r.key -out r.crt -subj "/CN=Exemple Root CA" -days 3650 -addext keyUsage=critical,keyCertSign,cRLSign
q req -newkey rsa:2048 -nodes -keyout i.key -out i.csr -subj "/CN=Exemple Intermedia CA"; q x509 -req -in i.csr -CA r.crt -CAkey r.key -days 1000 -out i.crt -extfile <(printf "$CA")
q req -newkey rsa:2048 -nodes -keyout s.key -out s.csr -subj "/CN=www.example.com"; q x509 -req -in s.csr -CA i.crt -CAkey i.key -days 90 -out s.crt -extfile <(printf 'subjectAltName=DNS:www.example.com')
cat s.crt i.crt > fullchain.pem; mkdir html; echo hola > html/index.html; chmod 755 /t''')
    app = bloc(P, 'location /app/', 'nginx').replace('proxy_pass', 'proxy_read_timeout 1s; proxy_pass')
    tls = 'server_name www.example.com; root /t/html; ssl_certificate_key /t/s.key;'
    escriu('n.conf', 'error_log /t/err.log; pid /t/n.pid; events {} http { access_log off;' + bloc(P, 'return 444', 'nginx')
           + f'server {{ listen 443 ssl; http2 on; {tls} ssl_certificate /t/fullchain.pem; add_header Strict-Transport-Security "max-age=31536000"; {app} }}'
           + f'server {{ listen 8443 ssl; {tls} ssl_certificate /t/s.crt; }} }}')
    sh('nginx -c /t/n.conf')
    igual(3, espera(lambda: sh(C + '-v https://www.example.com/')), '* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / X25519MLKEM768 / RSASSA-PSS', '* ALPN: server accepted h2',
          '* subject: CN=www.example.com', '* issuer: CN=Exemple Intermedia CA', '< HTTP/2 200', '< strict-transport-security: max-age=31536000')
    s = 'openssl s_client -connect www.example.com:%d -servername www.example.com -CAfile r.crt </dev/null'
    igual(3, sh(s % 443), 'Certificate chain', '0 s:CN=www.example.com i:CN=Exemple Intermedia CA', '1 s:CN=Exemple Intermedia CA i:CN=Exemple Root CA', 'Verify return code: 0 (ok)')
    falta = 'curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)'
    igual(3, sh(C + 'https://www.example.com:8443/', 60), falta)
    igual(3, sh('curl -sS https://www.example.com/', 60), falta)
    assert ' 1 s:' not in sh(s % 8443, None)
    igual(3, sh(C + 'https://example.com/', 60), 'no alternative certificate subject name matches')


@prova('RA3: redirecció, lloc per defecte i errors 502 i 504 del proxy')
def _():
    igual(3, sh("curl -sI 'http://www.example.com/docs?x=1'"), 'HTTP/1.1 301 Moved Permanently', 'Location: https://www.example.com/docs?x=1')
    igual(3, sh('curl -sS http://192.0.2.80/', 52), 'curl: (52) Empty reply from server')
    codi = C + "-o /dev/null -w '%{http_code}' https://www.example.com/app/"
    assert sh(codi) == '502'
    with socket.create_server(('127.0.0.1', 3000)):
        assert sh(codi) == '504'


# ── RA4 ──
P = 'teoria/ra4.md'


@prova('RA4: la sessió FTP, ordre per ordre')
def _():
    sh('mkdir -p /srv/ftp /run/vsftpd/empty; echo hola > /srv/ftp/a.txt')
    escriu('v.cf', 'listen=YES\nanonymous_enable=YES\npasv_min_port=40000\npasv_max_port=40100\nsecure_chroot_dir=/run/vsftpd/empty\n')
    sh('chown root:root v.cf; vsftpd /t/v.cf >/dev/null 2>&1 &')
    o = espera(lambda: sh('curl -sv ftp://ftp.example.com/a.txt'))
    igual(4, o, *[l for l in bloc(P, 'vsFTPd').splitlines() if l[0] in '<>' and '|||' not in l], '< 229 Entering Extended Passive Mode (|||')


@prova('RA4: SFTP engabiat, missatges d\'error i clau limitada')
def _():
    sh(bloc(P, 'useradd -G sftpusers').split('sshd -t')[0])
    sh("usermod -p '*' client1; ssh-keygen -q -t ed25519 -N '' -f k; ssh-keygen -A; mkdir -p /run/sshd ak")
    clau = bloc(P, 'restrict,from=').replace('ssh-ed25519 AAAA… copia@erp', pathlib.Path('k.pub').read_text()).replace('192.0.2.10', '192.0.2.80')
    escriu('ak/client1', clau)
    escriu('sd', 'Port 2222\nUsePAM no\nPidFile none\nAuthorizedKeysFile /t/ak/%u\nSubsystem sftp internal-sftp\n' + bloc(P, 'Match Group sftpusers'))
    sh('$(which sshd) -f /t/sd -E /t/sshd.log')
    o = '-o StrictHostKeyChecking=no -o BatchMode=yes -o LogLevel=ERROR -i k'
    s = lambda ordres: sh(f"printf '{ordres}' | sftp {o} -P 2222 client1@192.0.2.80", None)
    r = s('pwd\\nput k.pub\\nput k.pub /x\\n')
    conte(r, '/pujades')
    igual(4, r, 'Permission denied')
    assert pathlib.Path('/srv/sftp/client1/pujades/k.pub').exists() and not pathlib.Path('/srv/sftp/client1/x').exists()
    igual(4, sh(f'ssh {o} -p 2222 client1@192.0.2.80 id', None), 'This service allows sftp connections only.')
    sh('chmod 775 /srv/sftp/client1')
    igual(4, s('pwd\\n'), 'client_loop: send disconnect: Broken pipe')
    igual(4, pathlib.Path('sshd.log').read_text(), 'bad ownership or modes for chroot directory')
    sh('chmod 755 /srv/sftp/client1')
    escriu('ak/client1', clau.replace('192.0.2.80', '192.0.2.10'))
    conte(s('pwd\\n'), 'Permission denied (publickey')


@prova('RA4: quota dins d\'ext4, amb límit dur')
def _():
    if not re.search(r'CONFIG_QFMT_V2=[ym]', sh('cat /boot/config-$(uname -r); zcat /proc/config.gz', None)):
        raise Saltada('aquest nucli no té quotes')
    sh('modprobe quota_v2', None)
    sh('truncate -s 64M q.img; mkfs.ext4 -q q.img; tune2fs -O quota q.img; mkdir -p /mnt/q; mount -o loop,usrquota,grpquota q.img /mnt/q; chmod 777 /mnt/q')
    try:
        igual(4, sh('quotaon -p /mnt/q', None), 'is on')
        sh('setquota -u client1 1000 1200 0 0 /mnt/q')
        conte(sh("setpriv --reuid client1 --clear-groups dd if=/dev/zero of=/mnt/q/f bs=100k count=30", 1), 'quota exceeded')
        conte(sh('repquota -s /mnt/q'), 'client1')
    finally:
        sh('umount /mnt/q')


# ── RA5 ──
P = 'teoria/ra5.md'


@prova('RA5: la sessió SMTP amb STARTTLS i la denegació de relé')
def _():
    sh("""postconf -e myhostname=mx.example.net 'mydestination=mx.example.net, example.net, localhost' smtpd_tls_cert_file=/t/fullchain.pem smtpd_tls_key_file=/t/s.key \
smtpd_tls_security_level=may mynetworks=127.0.0.0/8 inet_interfaces=all inet_protocols=ipv4 'smtpd_banner=$myhostname ESMTP' maillog_file=/var/log/mail.log 'smtpd_relay_restrictions='
postconf -X smtpd_relay_restrictions; id pau >/dev/null 2>&1 || useradd -m pau; newaliases; postfix check""")
    # «postfix start» ho demana a systemd, i s'engegaria fora d'aquesta xarxa aïllada.
    sh('/usr/lib/postfix/sbin/master -w')
    try:
        espera(lambda: conte(sh('ss -ltn'), ':25 '))
    except AssertionError:
        raise AssertionError(sh('ss -ltnp; postfix status; postconf -M | head -5; ps ax | grep -i postfix; tail -20 /var/log/mail.log; journalctl -n 20 --no-pager -t postfix/master -t postfix/postfix-script', None))
    o = espera(lambda: sh('swaks --server mx.example.net --helo mail.example.com --from anna@example.com --to pau@example.net --tls'))
    igual(5, o, *[l for l in bloc(P, 'TLS started').splitlines() if 'STARTTLS' not in l], '250-STARTTLS', '-> STARTTLS')
    o = sh('swaks --server mx.example.net --local-interface 192.0.2.25 --from anna@example.com --to b@example.org', None)
    igual(5, o, '<** 454 4.7.1 <b@example.org>: Relay access denied')
    sh("postconf -e 'smtpd_relay_restrictions=permit_mynetworks,reject_unauth_destination'; pkill -HUP -x master; pkill -x smtpd; sleep 1")
    conte(sh('swaks --server mx.example.net --local-interface 192.0.2.25 --from anna@example.com --to b@example.org', None), '554 5.7.1')


@prova('RA5: signatura amb GnuPG')
def _():
    os.environ['GNUPGHOME'] = '/t/g'
    sh('mkdir -m700 g; echo x > informe.pdf')
    ordres = [l.split('#')[0] for l in bloc(P, 'gpg --quick-generate-key').splitlines()]
    sh(ordres[0].replace('gpg ', "gpg --batch --passphrase '' ") + '\n' + ordres[1].replace('gpg ', 'gpg --batch '))
    igual(5, sh(ordres[2]), 'Good signature')
    sh('echo y >> informe.pdf')
    igual(5, sh(ordres[2], 1), 'BAD signature')
    sh('gpgconf --kill gpg-agent')


# ── RA6 ──
P = 'teoria/ra6.md'


@prova('RA6: els registres SRV i les estrofes XMPP')
def _():
    escriu('x', '$TTL 3600\n@ IN SOA ns1 h 1 1 1 1 1\n@ IN NS ns1\nns1 IN A 192.0.2.53\nxmpp IN A 192.0.2.80\n' + bloc(P, '_xmpp-client._tcp.example.com.'))
    conte(sh('named-checkzone example.com x'), 'OK')
    xml.dom.minidom.parseString('<a>' + bloc(P, 'jabber:iq:roster', 'xml') + '</a>')


@prova('RA6: la sessió NNTP amb INN')
def _():
    sh("""sed -i 's/^pathhost:.*/pathhost: news.example.com/; s/^domain:.*/domain: example.com/' /etc/news/inn.conf; mkdir -p /run/news; chown news:news /run/news
chmod 755 /t; setpriv --reuid news --regid news --init-groups env HOME=/var/lib/news /usr/lib/news/bin/rc.news >/tmp/rc.log 2>&1""", None)
    espera(lambda: sh('setpriv --reuid news --regid news --init-groups /usr/lib/news/bin/ctlinnd newgroup local.asix y anna'))
    r = []
    with socket.create_connection(('127.0.0.1', 119), 10) as s, s.makefile('rw', newline='') as f:
        def c(x, llegeix=True):
            f.write(x + '\r\n')
            f.flush()
            if llegeix:
                r.append(f.readline().strip())
        f.readline()
        c('MODE READER')
        c('POST')
        c('From: a@example.com\r\nNewsgroups: local.asix\r\nSubject: x\r\nMessage-ID: <abc@news.example.com>\r\n\r\nhola\r\n.')
        time.sleep(3)
        c('GROUP local.asix')
        c('HEAD 1')
        while f.readline().strip() != '.':
            pass
        c('QUIT')
    o = '\n'.join(r)
    igual(6, o, '200 news.example.com InterNetNews NNRP server INN 2.7.4', 'ready (posting ok)', '<abc@news.example.com>', '205 Bye!')
    conte(o, '211 1 1 1 local.asix', '221 1 ')


# ── RA7 i RA8 ──
F = 'ffmpeg -hide_banner -y '
xifres = lambda n: f'{n:,}'.replace(',', ' ')


@prova('RA7: el mateix àudio en cinc formats i les ordres de conversió')
def _():
    P = 'teoria/ra7.md'
    so = ("0.25*sin(2*PI*({}+110*floor(mod(t,{})))*t)*exp(-2*mod(t,0.5))+0.02*(random({})-0.5)")
    sh(F + f'''-f lavfi -i "aevalsrc='{so.format(220, 4, 0)}|{so.format(330, 3, 1)}':s=48000:d=60" -c:a pcm_s16le e.wav''')
    for f, o in ('wav', ''), ('flac', ''), ('mp3', '-b:a 192k'), ('m4a', '-c:a aac -b:a 128k'), ('opus', '-c:a libopus -b:a 64k'):
        if o or f == 'flac':
            sh(F + f'-i e.wav {o} e.{f}')
        mida = os.path.getsize(f'e.{f}')
        nom = {'m4a': 'AAC', 'opus': 'Opus'}.get(f, f.upper())
        fila = re.search(rf'^\| {nom}\b[^|]*\|[^|]*\| ([\d ]+) B \|', (DOCS / P).read_text(), re.M)[1]
        # Els codificadors poden variar una mica segons el processador.
        assert abs(int(fila.replace(' ', '')) / mida - 1) < .02, f'{nom}: la pàgina diu {fila} i aquí surt {xifres(mida)}'
    sh('cp e.wav entrevista.wav')
    for l in bloc(P, 'ffprobe -hide_banner entrevista.wav').splitlines():
        if l.startswith('ff'):
            sh(l.replace('ffmpeg ', 'ffmpeg -y '))
    sh(F + '-i e.wav -af volume=-11.2dB episodi.wav')
    igual(7, sh(bloc(P, 'print_format=summary')), *bloc(P, 'Input Integrated').strip().splitlines())
    xml.dom.minidom.parseString(bloc(P, '<rss version', 'xml'))


@prova('RA7: emetre cap a Icecast i comprovar el flux')
def _():
    sh("mkdir ice; sed 's#hackme#secret#; s#/var/log/icecast2#/t/ice#' /etc/icecast2/icecast.xml > ice/i.xml; chown -R icecast2 ice; chmod 600 ice/i.xml; cp e.flac musica.flac")
    sh('setpriv --reuid icecast2 --clear-groups icecast2 -c /t/ice/i.xml >ice.log 2>&1 &')
    ordre, comprova = bloc('teoria/ra7.md', 'icecast://source').replace('********', 'secret').split('\ncurl')
    espera(lambda: conte(sh('ss -ltn'), ':8000'))
    sh(ordre + ' >ff.log 2>&1 &')
    o = espera(lambda: (lambda x: (conte(x, '200 OK'), x)[1])(sh('curl' + comprova, None)))
    igual(7, o, 'Content-Type: audio/ogg')
    conte(sh('curl -sI http://radio.example.com:8000/radio.opus'), '405')
    sh('pkill -INT -x ffmpeg; sleep 1; pkill -x icecast2', None)


@prova('RA8: ffprobe, l\'ordre dels fotogrames i HLS')
def _():
    P = 'teoria/ra8.md'
    sh(F + '-f lavfi -i testsrc2=s=1920x1080:r=25:d=12 -f lavfi -i sine=d=12 -c:v libx264 -g 50 -pix_fmt yuv420p -c:a aac original.mp4')
    o = sh('ffprobe -v error -select_streams v -show_entries stream=codec_name,profile,level,pix_fmt,width,height,r_frame_rate original.mp4')
    for x in bloc(P, 'codec_name=h264').split():
        igual(8, o, x)
    o = sh('ffprobe -v error -select_streams v -show_entries frame=pict_type -of csv=p=0 original.mp4')
    tipus = re.findall('[IPB]', o)
    assert tipus[0] == tipus[50] == 'I' and 'I' not in tipus[1:50], tipus[:60]
    igual(8, ' '.join(tipus), bloc(P, 'I B B').strip(' …\n'))
    sh(bloc(P, "'seg%03d.ts'").replace('ffmpeg ', 'ffmpeg -y '))
    assert pathlib.Path('index.m3u8').read_text() == bloc(P, 'seg000.ts')


@prova('RA8: conversió a MP4 per a web i qualitat de 720p')
def _():
    sh('mkdir 720p; ' + F + '-f lavfi -i testsrc2=s=1920x1080:r=50:d=8 -f lavfi -i sine=d=8 -c:v libx264 -preset ultrafast -c:a aac classe.mov')
    sh(bloc('teoria/ra8.md', 'classe.mov -c:v').replace('ffmpeg ', 'ffmpeg -y '), t=300)
    conte(pathlib.Path('720p/index.m3u8').read_text(), '#EXTINF:4.000000')


sh('nginx -c /t/n.conf -s stop; pkill -x vsftpd; pkill -f /t/sd; pkill -x master; pkill -x innd', None)
print(f'\n{be} bé, {len(mal)} malament, {saltades} no provades')
sys.exit(bool(mal))
