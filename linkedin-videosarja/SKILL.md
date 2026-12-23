---
name: linkedin-videosarja
description: Muokkaa puhelimella tai Macin QuickTimella kuvatun puhevideon LinkedIn-videosarjan jaksoksi samaan tyyliin kuin muut jaksot, eli leikkaa, rajaa 4:5-muotoon, lisää otsikon, tekstitykset, lumisateen, grafiikan ja kansiruudun. Käytä, kun käyttäjä pyytää editoimaan sarjan jakson tai tekemään videosta linkkarivideon.
---

# LinkedIn-videosarja: videon muokkaus

Raakavideo muutetaan valmiiksi LinkedIn-videoksi. Kaikilla jaksoilla on sama ulkoasu, joten älä muuta tyyliä, ellei käyttäjä pyydä.

Alkuperäinen käyttö: Viisasten joulukalenteri, yhdeksän lyhyttä videota tekoälyn johtamisesta, julkaistu joulukuun alkulukupäivinä.

## Ennen ensimmäistä käyttöä

- Kerro tässä, missä kansiossa raakavideot ovat ja mihin valmiit videot tallennetaan (esim. pilvikansio, joka on yhdistetty Claudeen).
- Vaihda sarjan nimi kickeriin: `build.py`, funktio `title_events`, teksti "VIISASTEN JOULUKALENTERI".
- Lumisade on joulusarjan tunnusmerkki. Sen saa pois poistamalla rivin `E += snow_events(DUR)`.

## Tiedostot ja kansiot

- Muokkaa videota vain pyydettäessä. Älä seuraa kansiota äläkä käsittele uusia videoita omin päin.
- Tallenna valmis video uudella nimellä, esim. `jakso_2_otsikko.mp4`. Älä korvaa raakavideota.
- Tekstitys tehdään käyttäjän käsikirjoituksesta sana sanalta, myös puhekieliset muodot.

## Työvaiheet

1. **Hae video ja teksti.** Siirrä raakavideo työtilaan ja pyydä tai lue jakson käsikirjoitus.
2. **Etsi puhe.** Pura ääni: `ffmpeg -i video.mov -ac 1 -ar 16000 a.wav`. Kirjoita `cfg.json`, jossa ovat `wav`, `t0`, `t1`, `out` ja `phrases`. Phrases on käsikirjoitus lauseiksi tai sivulauseiksi pilkottuna. Aja `python3 scripts/dpalign.py cfg.json`. Skripti etsii puhejaksot äänen voimakkuudesta ja sovittaa lauseet niihin. Tarkista tulos ja korjaa `al.json` käsin tarvittaessa.
3. **Rajaa.** Ota kuvia alusta, puolivälistä ja lopusta. Valitse rajaus `[x, y, 522, 560]` niin, että kasvot ovat vaakasuunnassa keskellä ja pään yläpuolella on vähän tilaa. Varmista, ettei taustalla näy mitään yksityistä, kuten perhekuvia tai papereita. Tarkista rajaus kuvasta ennen renderöintiä.
4. **Valitse leikkaus.** `T0` on noin 0,5 s ennen ensimmäistä sanaa, ja `END` noin 0,6 s viimeisen sanan jälkeen. Tavoitepituus on alle 45 s.
5. **Tee grafiikka (jos pyydetty).** Grafiikka on PNG-sarja, jonka koko on 880 × 700–760 ja joka tulee kohtaan (100, 330). Tyyli: tummansininen läpikuultava paneeli (17,24,33, alfa 215, pyöristys 28), kultainen korostus (212,175,55), punainen (226,96,96) huonolle asialle ja Inter-fontti. Ajoita animaatiot puheeseen: grafiikka tulee näkyviin, kun aiheesta aletaan puhua, ja häviää ennen loppukehotusta, jotta kasvot näkyvät lopussa. Tee myös kansiruudun kuva valmiista tilanteesta. Esimerkki on tiedostossa `references/esimerkki_grafiikka_luukku2.py`. Tarkista grafiikka kuvista ennen kuin renderöit kaikki ruudut.
6. **Renderöi.** Kirjoita `config.json` (rakenne on `scripts/build.py`:n alussa) ja aja `python3 scripts/build.py config.json`. Skripti tekee:
   - 1080 × 1350 -kuvan: tummansininen liukuväritausta, video pyöristetyssä laatikossa 960 × 1030 kohdassa (60, 260) ja kevyt värimäärittely
   - kickerin "SARJAN NIMI · LUUKKU N", otsikon (Inter Light 66) ja ohuen viivan
   - tekstityksen (Inter SemiBold 52), joka on ajastettu puhejaksoihin tavumäärän mukaan
   - lumisateen, jonka siemenluku on aina 7
   - äänen siivouksen: highpass, kohinanpoisto ja loudnorm −16 LUFS
   - valinnaisesti grafiikkakerroksen ja 1,5 sekunnin kansiruudun videon alkuun (LinkedInin esikatselukuva)
7. **Tarkista.** Katso skriptin tekemät `chk_*.jpg`-kuvat ja lisäksi kuvat grafiikan tärkeistä hetkistä. Tarkista, että tekstitys ei mene grafiikan päälle eikä taustalla näy mitään yksityistä.
8. **Toimita.** Tallenna valmis video sovittuun kansioon ja lähetä se myös keskusteluun. Kerro lyhyesti, mitä grafiikka tekee missäkin kohdassa.

## Vaatimukset

ffmpeg (libass-tuella), Python 3, numpy, Pillow ja Inter-fontti. Tekstitys on suomeksi, ja tavulaskenta on tehty suomelle.
