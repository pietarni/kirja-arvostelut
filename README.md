# Kirja-arvostelut

Sovelluksessa käyttäjät voivat lisätä kirjoja ja arvostella niitä.

## Sovelluksen toiminnot

- Käyttäjä voi luoda tunnuksen ja kirjautua sisään.
- Käyttäjä voi lisätä, muokata ja poistaa kirjoja.
- Käyttäjä voi sekä selata että etsiä kirjoja hakusanoin.
- Kirjoja voi luokitella genren ja kielen mukaan.
- Käyttäjäsivulla näkyvät käyttäjän lisäämät kirjat ja tilastoja.
- Käyttäjä voi arvostella omia ja muiden lisäämiä kirjoja antamalla arvosanan ja kommentin.
- Kirjan sivulla näkyvät sen saamat arvostelut.

## Sovelluksen tilanne

Tällä hetkellä toteutettu:

- Käyttäjä voi luoda tunnuksen, kirjautua sisään ja kirjautua ulos.
- Käyttäjä voi lisätä kirjoja sekä muokata ja poistaa lisäämiään kirjoja.
- Käyttäjä näkee etusivulla kaikkien käyttäjien lisäämät kirjat ja jokaisen kirjan omalla sivullaan.
- Käyttäjä voi etsiä kirjoja hakusanalla, joka voi olla osa kirjan nimeä, kirjailijaa tai kuvausta.
- Käyttäjä voi valita kirjalle genren ja kielen, kun hän lisää tai muokkaa kirjaa. Vaihtoehdot ovat tietokannassa.
- Käyttäjäsivulla näkyvät käyttäjän lisäämät kirjat sekä tilastot lisätyistä kirjoista ja annetuista arvosteluista.
- Käyttäjä voi arvostella omia ja muiden lisäämiä kirjoja antamalla arvosanan 1–5 ja kommentin.
- Kirjan sivulla näkyvät sen arvostelut sekä arvostelujen määrä ja arvosanojen keskiarvo.
- Lomakkeet on suojattu CSRF-hyökkäyksiltä.

## Sovelluksen asennus

Asenna `flask`-kirjasto:

```
$ pip install flask
```

Luo tietokannan taulut ja lisää luokittelun vaihtoehdot:

```
$ sqlite3 database.db < schema.sql
$ sqlite3 database.db < init.sql
```

Voit käynnistää sovelluksen näin:

```
$ flask run
```

Sovellus on tämän jälkeen osoitteessa http://127.0.0.1:5000.

## Sovelluksen testaus

1. Luo tunnus ja kirjaudu sisään.
2. Lisää muutama kirja valikon linkistä "Uusi kirja", ja valitse kirjoille genre ja kieli.
3. Avaa kirjan sivu etusivulta, ja kokeile kirjan muokkaamista ja poistamista.
4. Etsi kirjoja "Etsi kirjaa" -sivulla esimerkiksi kirjailijan nimen osalla.
5. Kirjoita kirjan sivulla arvostelu antamalla arvosana ja kommentti.
6. Luo toinen tunnus, ja arvostele ensimmäisen käyttäjän lisäämä kirja.
7. Avaa käyttäjäsivu klikkaamalla käyttäjän nimeä, ja tarkista lisätyt kirjat ja tilastot.
