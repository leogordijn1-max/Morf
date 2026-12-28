# De Morfjes-werkplaats

Van ontwerptekening naar speelbaar 3D-gerenderd Morfje. Alles gaat via `fabriek.py`, met gewone Python; Blender draait onzichtbaar op de achtergrond.

```
python blender/morfjes/fabriek.py meet <id>...            maten, schaal en kleuren uit het ontwerp
python blender/morfjes/fabriek.py snel <id>...            snelle blik: ontwerp naast model, en sleutelframes
python blender/morfjes/fabriek.py proef <id> loop,aanval  alleen deze animaties, alle richtingen
python blender/morfjes/fabriek.py vol <id>...             alles renderen wat veranderd is, en keuren
python blender/morfjes/fabriek.py samen <id>...           goedgekeurde Morfjes in de game zetten
python blender/morfjes/fabriek.py batch <id>...           vol en daarna samen
python blender/morfjes/fabriek.py stand                   wat is klaar en hoeveel tijd kostte het
```

| Bestand | Waarvoor |
|---|---|
| `anatomie.py` | herbruikbare lichamen (`Viervoeter`, `Rob`, `Tweevoeter`, `Kruiper`, `Zwever`) met hun zes bewegingen, en onderdelen: vlam, lok, vlies, blad, mos, plaat, poot, ogen |
| `<id>.py` | het Morfje zelf: kleuren, gewrichten, eigen vormen en eigen accenten |
| `werkplaats.py` | model, skelet, render, pixels, cache, vergelijking met het ontwerp en keuring |

- **Werkmap:** alles komt eerst in `.werk/morfjes/<id>/`, buiten git. Alleen `samen` schrijft naar de game, in één keer en achter een slot. Meerdere Morfjes tegelijk bouwen kan dus zonder dat ze elkaar overschrijven.
- **Cache:** per animatie wordt onthouden waarmee hij gemaakt is. Alleen wat echt verandert, wordt opnieuw gerenderd.
- **Drukte:** hoogstens vier Blenders tegelijk op deze pc (`MORFJES_PLEKKEN`), ook als meerdere agents bezig zijn.
- **Keuring:** let op afgesneden delen, losse stukken, zwevende voeten, schaal tegenover de oude sprite, kijkrichting, ontbrekende of stilstaande animaties, half doorzichtige pixels, grondhoogte en gelijkenis met het ontwerp. Een `FOUT` houdt een Morfje uit de game; `LET OP` vraagt om een blik.

## Een nieuw Morfje

1. Zet het ontwerp in `blender/creatures/<id>/<naam>_ontwerp.png`: voorkant, zijkant, achterkant en schuin, op dezelfde schaal. Draai `meet`.
2. Kopieer een Morfje met hetzelfde lichaam naar `<id>.py`: `smeulvos.py` (licht, draf), `knopbeer.py` (zwaar, stap), `neonkikker.py` (hop), `plonsotter.py` (rob), `stormarend.py` (vogel), `titanridder.py` (twee benen met armen), `kristalkrab.py` (krab), `sterrups.py` (rups), `nachtmompel.py` (vliegt) of `mompel.py` (hipt). Vul kleuren, gewrichten en vormen in. Alleen de linkerkant; rechts volgt vanzelf.
3. `houding` roept `L.beweeg(h, naam, k, n)` aan. Zet eigen accenten erbovenop met `h.bij`, `deinen` en `flakker`.
4. Draai `snel` tot het ontwerp en de bewegingen kloppen, dan `vol`, dan `samen`.

Een Morfje mag ook zonder gedeeld lichaam, zoals `kooltje.py`, `sprietje.py` en `drupsel.py`: dan schrijf je `BOT` en alle houdingen zelf.

## Wat de werkplaats zelf regelt

- Voeten op de grond in elk frame; `h.zweef` tilt hem op voor een sprong.
- Rust en lopen in acht richtingen, de rest naar links en rechts zoals in het gevecht. Schuin voor staat 32 in plaats van 45 graden, zodat het gezicht leesbaar blijft.
- Ogen (`h.ogen`: open, half, dicht, blij, knijp) en snuit (`h.snuit`: open, groot, dicht) worden als pixelpatroon gestempeld. Kleiner dan acht pixels leest een gerenderd gezicht niet.
- Elke soort kan eigen patronen meegeven met `OOGPATROON` en `SNUITPATROON`. `OOGSPIEGEL` spiegelt het patroon voor het andere oog.
- `NAVEER` laat staart, oren, vlam of blaadjes vanzelf nadeinen als een veer. Per bot: slagen per seconde, demping en grootste uitslag. De lus blijft sluiten.
- `h.been(...)` zet een voet op een vaste plek en buigt de knie zelf, zodat poten niet glijden als het lijf beweegt. `h.wereld(...)` houdt bijvoorbeeld de kop waterpas.
- De lengte van een pas wordt gemeten en gaat als `pas` mee naar `vellen.json`. De game (`logica/gang.ts`) speelt de pas af op de echte afstand. Korte pootjes glijden bij rennen: geef ze een langere pas.
- `LOOPDRAAI` laat hem zoveel graden schuin lopen, zoals een krab.
- `vergelijking.py` zet tekening, oud en nieuw naast elkaar in `docs/vergelijking/`, met `--gif` ook bewegend.
- `GLOED` maakt materiaal dat zelf licht geeft: van binnen geel, naar de rand rood, van welke kant je ook kijkt.
- `KEER` spiegelt het Morfje in gekozen richtingen, zodat een vlam of staart opzij zichtbaar blijft.
- `DRAAIMEE` draait een bot per kijkrichting, zodat een platte vlam of vin altijd zijn volle vorm laat zien (zie `smeulvos.py`).
- `OPZIJ` schuift hem in een gevecht zoveel meter naar het midden, zodat een vlam of lange staart in beeld blijft.
- `NAAD` trekt een lijn langs losse delen die over het lijf vallen, en geeft ze een lichte bovenrand.
- `DRADEN` zijn lijnen van precies één pixel, voor snorharen en voelsprieten.
- `gespiegeld=True` bij een animatie toont een scheve houding aan beide kanten van zijn mooiste zijde.

## Lessen uit de proef

- Beoordeel altijd op ware grootte naast de oude sprite. Het model zag er al goed uit toen het gezicht in de sprite nog een klont was.
- `schuif` draait mee met het bot erboven. Bij een gebogen borst moet je de verschuiving dus terugrekenen.
- Zijaanzichten verbergen het gezicht. Laat hem in rust om zich heen kijken, dan zie je het toch.
- Een kop die naar binnen schuift moet stijf aan het bot `kop` zitten. Rekt het vel mee met de nek, dan verdwijnen de ogen.
- Controleer de terugval door `figuren/<id>*` te blokkeren. Een Morfje dat vooraf geladen wordt, loopt een ander pad dan de rest.
- `DRAAIMEE` op een klapperende vleugel kantelt de slag mee. Zet er een hulpbot voor, zoals `tussen()` in `vonkkuiken.py`.
- Het laagste punt bepaalt de grond: een hangende vleugel of schaar tilt het hele lijf op. Zwevers hebben daarom `h.vast`.
- Een lijn deelt vormen via import uit zijn eerste Morfje. Verander je dat bestand, draai dan ook `vol` voor de rest van de lijn.
- Een lichaam dat nog niet bestaat hoort als nieuwe klasse in `anatomie.py`, met alle zes bewegingen erin.

De oude sprite `px/<id>.png` blijft altijd staan: hij springt in als het nieuwe vel niet laadt, en met `?origineel` in de link speel je er helemaal mee.
