---
name: carousel-aleksa
description: Napravi Instagram karusel (1080x1350, PNG + opis) u Aleksinom stilu za @orca.ai.aleksa, teget-plava pozadina i žuti akcenat. Koristi kad korisnik traži "carousel aleksa", "karusel za Aleksa", /carousel-aleksa, ili da se ovaj stil rekreira za novu temu ili tuđi karusel.
---

# Karusel Aleksa (@orca.ai.aleksa)

Boje i nalog su u `theme.json` (teget-plava pozadina i žuti akcenat). Raspored pravi `build.py`; ne prepisuj HTML ručno.

## Koraci

1. **Tema.** Uzmi temu ili izvorni karusel od korisnika. Ako je izvor tuđi karusel, uzmi ideju i strukturu, a tekst napiši svoj na srpskom. Ne izmišljaj šta piše na slajdovima koje nisi video, i reci šta si sam napisao. Na platnu ili u odgovoru navedi izvor.
2. **Spec.** Kopiraj `primer/spec.json` u radni folder i popuni ga. Obično 10 stavki, ukupno 13 slajdova.
3. **Slike.** Naslovna traži sliku koja odmah privlači pažnju (gornjih 1080×760). Generiši je preko Higgsfield-a (`gpt_image_2_6`, položena slika) ili uzmi sliku sa slobodnom licencom. Stavi je pored spec.json.
4. **Render.** `python "<folder ovog skilla>/build.py" spec.json "<projekat>/karusel_<tema>_aleksa"`
5. **Pregled.** Spoji PNG-ove u jednu sliku (ffmpeg `hstack`/`vstack`) i pogledaj ih: tekst ne sme da izađe iz okvira, ne sme biti praznih kutija, slike moraju da se učitaju.
6. **Opis.** Sačuvaj `opis_za_instagram.txt` u isti folder, pa otvori folder.

## Dve vrste slajdova sa stavkom

- **Tekst prompt:** polje `example` (kratak primer odgovora, do 2-3 reda). To su ilustracije, ne pravi odgovori modela; reci to korisniku.
- **Slika pre/posle:** umesto `example` stavi `"image": {"file": "primer.jpg", "label": "Levo pre, desno posle", "credit": "AI primer, napravljen ovim promptom"}`. Pre i posle su već spojeni u jednu sliku (široke parove složi jedan ispod drugog ili iseci portretno). Na naslovnoj tada može `"pre_post": true` (slika mora biti par levo/desno).

Primeri slika: pravi ljudi se ne menjaju; "pre" osobe generiši kao izmišljene. Za slike sa Wikimedia Commons proveri licencu i upiši autora u `credit`.

## Pravila teksta

- U `spec.json`: `[tekst]` = žuto mesto za popunjavanje, `*tekst*` = žuto isticanje.
- Prompt do oko 300 znakova, naslov stavke do oko 25, da sve stane.
- Naslovna: naredba ("Prestani da ..."), 2-3 loša zahteva u navodnicima, posledica, pa "Koristi ovih 10 prompta umesto toga:".
- Jezik: srpski, latinica, nivo 5. razreda. Bez dugih crta (em dash) i bez klišea.
- Opis ispod 500 karaktera, sa 3 hashtaga.
- CTA vodi u Skool zajednicu Orca AI Studio ("Link je u profilu"). Ne tvrdi da postoji automatska poruka.
- Profil mora imati link ka zajednici, jer slajd i opis kažu "moju zajednicu". Ako zajednica nije i Aleksina, pitaj pre objave.
