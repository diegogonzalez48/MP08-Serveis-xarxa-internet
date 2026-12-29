# MP08 · Serveis de xarxa i internet (ASIX2)

**🌐 Web dels apunts: <https://diegogonzalez48.github.io/MP08-Serveis-xarxa-internet/>**

Apunts del mòdul **MP08 (0375) Serveis de xarxa i internet** del CFGS ASIX, en dues seccions per a cada
resultat d'aprenentatge (RA1–RA8):

- **Teoria (continguts oficials)**: teoria genèrica i àmplia, amb els títols literals dels continguts del currículum.
- **Guia del laboratori**: posada en pràctica amb **Ubuntu Server 26.04 LTS**, Zentyal 8.1 i FreePBX 17, amb AlmaLinux 10 com a ampliació opcional.

| RA | Teoria (contingut oficial) | Guia del laboratori |
| --- | --- | --- |
| RA1 | [1. Serveis de noms de dominis](docs/teoria/ra1.md) | [DNS](docs/ra1-dns.md) |
| RA2 | [2. Configuració automàtica de xarxa](docs/teoria/ra2.md) | [DHCP](docs/ra2-dhcp.md) |
| RA3 | [3. Servidors web](docs/teoria/ra3.md) | [Servidors web](docs/ra3-web.md) |
| RA4 | [4. Transferència de fitxers](docs/teoria/ra4.md) | [Transferència de fitxers](docs/ra4-transferencia.md) |
| RA5 | [5. Correu electrònic](docs/teoria/ra5.md) | [Correu electrònic](docs/ra5-correu.md) |
| RA6 | [6. Missatgeria, notícies i llistes](docs/teoria/ra6.md) | [Missatgeria, notícies i llistes](docs/ra6-missatgeria.md) |
| RA7 | [7. Servei d'àudio](docs/teoria/ra7.md) | [Àudio](docs/ra7-audio.md) |
| RA8 | [8. Servei de vídeo](docs/teoria/ra8.md) | [Vídeo](docs/ra8-video.md) |

## Web

El web es genera amb [Zensical](https://zensical.org/) (successor de Material for MkDocs, que llegeix el mateix
`mkdocs.yml`) i es publica a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
zensical serve          # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Manteniment

Revisat el 7/12/2026. El web és estàtic: el risc és a la cadena de construcció (Python, Zensical i les actions), no al servidor.

| Component | Versió fixada | Fi de suport | Font |
| --- | --- | --- | --- |
| Zensical (generador del web) | 0.1.8 (beta, MIT) | Sense data; el suport de `mkdocs.yml` es mantindrà sempre (fora del nucli més endavant) | [Documentació de Zensical](https://zensical.org/docs/setup/basics/) |
| Python (CI) | 3.14 | 31/10/2030 | [endoflife.date/python](https://endoflife.date/python) |
| Runner de GitHub Actions | `ubuntu-26.04` | 29/05/2031 (Ubuntu); GitHub manté les dues últimes versions | [endoflife.date/ubuntu](https://endoflife.date/ubuntu) |
| `actions/checkout`, `setup-python`, `upload-pages-artifact`, `deploy-pages` | v7.0.1, v7.1.0, v5.0.1, v5.0.1 (per SHA) | Node 24: 30/04/2028 | [endoflife.date/nodejs](https://endoflife.date/nodejs) |
| `pip-audit` (només CI) | 2.10.1 | — | [PyPI](https://pypi.org/project/pip-audit/) |
| `lycheeverse/lychee-action` (només CI) | v2.9.0 (per SHA) | — | [GitHub](https://github.com/lycheeverse/lychee-action) |
| Material for MkDocs (substituït) | — | 05/05/2027 | [PyPI](https://pypi.org/project/mkdocs-material/) |

**Automàtic**

- Dependabot obre cada dilluns una PR agrupada si hi ha versions noves de Zensical, de l'eina d'auditoria o de les actions (amb 7 dies d'espera per evitar versions retirades).
- El workflow *Auditoria de seguretat* passa `pip-audit` (PyPI i OSV) a cada *push*, a cada PR i el dia 1 de cada mes, i revisa els enllaços externs.
- Les alertes de Dependabot i el *secret scanning* amb *push protection* han d'estar actius a *Settings → Advanced Security*.

**Revisions manuals**

- Cada setembre, a l'inici de curs: fusionar les PR pendents de Dependabot i revisar aquesta taula.
- Abans de l'abril de 2028: comprovar que les actions ja fan servir Node 26 o posterior.
- Quan Zensical arribi a la 1.0: llegir les notes de versió abans d'actualitzar.
- Abans de l'octubre de 2030: passar a Python 3.15 o posterior (al workflow i en regenerar `requirements.txt`).
- Abans del maig de 2031: canviar el runner a la següent LTS d'Ubuntu.

### Actualitzar les dependències a mà

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras --allow-unsafe -o requirements.txt requirements.in
pip-compile --generate-hashes --strip-extras --allow-unsafe -o .github/audit/requirements.txt .github/audit/requirements.in
```

Contingut: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Els textos oficials del currículum són de la Generalitat de Catalunya.

## Proves

La configuració dels apunts de DNS, DHCP (v4 i v6), web, transferència de fitxers i correu es prova sola, cada mes i a cada canvi, en un Ubuntu 26.04 d'un sol ús (`.github/workflows/serveis.yml`). Les proves agafen els blocs directament de les pàgines: si algú canvia un exemple i deixa de funcionar, el workflow «Proves dels serveis» falla.

La **teoria** (RA1–RA8) també: `proves/teoria.py` executa els exemples de `docs/teoria/` i comprova que els missatges i les sortides que s'hi mostren són els que dona Ubuntu 26.04. Si una versió nova d'un paquet canvia un missatge, el workflow falla i cal actualitzar la pàgina.

No es proven: les pestanyes d'AlmaLinux i Windows, Amazon EC2, Zentyal, FreePBX, ni la **guia del laboratori** dels RA6, RA7 i RA8.

## Dibuixos

Els dibuixos són a `docs/assets/images/` i es generen amb `python3 eines/dibuixos/genera.py` (només biblioteca estàndard). No es retoquen a mà. El web no carrega cap script ni cap CDN.
