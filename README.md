# LinkedIn-videosarja: Claude-skill videoiden editointiin

Tämä Claude-skill muokkaa puhevideon valmiiksi LinkedIn-videoksi. Tein sillä kaikki yhdeksän videota [Viisasten joulukalenteriin](docs/nain_tein_joulukalenterin.pdf) joulukuussa 2026.

![Esimerkki valmiista jaksosta](docs/esimerkki_luukku2.jpg)

## Mitä skill tekee

- Leikkaa alun ja lopun hiljaisuuden pois
- Rajaa kuvan LinkedInin 4:5-muotoon, kasvot keskelle
- Lisää sarjan otsikon ja jakson numeron
- Tekee tekstityksen käsikirjoituksesta ja ajoittaa sen puheeseen
- Lisää animoidun grafiikan pyydettäessä
- Siivoaa äänen ja tasaa voimakkuuden
- Lisää lumisateen ja kansiruudun esikatselukuvaksi

Yhden videon kuvaamiseen meni noin kaksi minuuttia ja editointiin Claudella noin kolme minuuttia.

## Sisältö

```
linkedin-videosarja/
├── SKILL.md          ohje Claudelle, 8 vaihetta
├── scripts/
│   ├── dpalign.py    tekstitys puheen tahtiin
│   └── build.py      koko video yhdellä ajolla
├── assets/
│   ├── bg.png        sarjan tausta
│   └── mask.png      pyöristetty videolaatikko
└── references/
    └── esimerkki_grafiikka_luukku2.py
docs/
└── nain_tein_joulukalenterin.pdf   työnkulku LinkedIn-dokumenttina
```

## Käyttöönotto

1. Lataa repo: **Code → Download ZIP**.
2. Pakkaa kansio `linkedin-videosarja` zip-tiedostoksi ja lisää se Claudeen skilliksi. Jos organisaatiosi sallii, sen voi tehdä Clauden asetuksista.
3. Muokkaa `SKILL.md`:n kohtaa *Ennen ensimmäistä käyttöä*: kerro, missä kansiossa videosi ovat, ja vaihda sarjan nimi.
4. Pyydä Claudea: *"Tee tästä videosta linkkarivideo"* ja liitä mukaan käsikirjoitus.

Skill tarvitsee ffmpegin, Pythonin (numpy ja Pillow) ja Inter-fontin. Clauden pilvityötilassa ne ovat valmiina. Tekstityksen tavulaskenta on tehty suomelle.

## Lisenssi

MIT. Saat käyttää, muokata ja jakaa skilliä vapaasti, kunhan lisenssiteksti säilyy mukana. Katso [LICENSE](LICENSE).
