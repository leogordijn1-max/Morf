# De Morfjes-werkplaats

Van ontwerptekening naar speelbaar 3D-gerenderd Morfje. Drie voorbeelden: Parelpup (`drupsel.py`, glijdt op zijn buik), Sintelwelp (`kooltje.py`, vier slanke poten en een vlam) en Eikelpad (`sprietje.py`, vier korte poten, schild en blaadjes).

```
blender -b --factory-startup -P blender/morfjes/maak.py -- drupsel [previewmap] [animatie,animatie]
```

Zonder lijst animaties schrijft dit alles in één keer (ongeveer een tot twee minuten):

| Uitvoer | Waarvoor |
|---|---|
| `game/public/figuren/<id>.png` | het sprite-vel |
| `game/public/figuren/<id>_prent.png` | portretje voor de menu's, zelfde indeling als `px/<id>.png` |
| `game/src/data/vellen.json` | beschrijving van het vel; de game gebruikt hem vanzelf |
| `blender/scenes/morfjes/<id>.blend` | gerigd model met zes echte Blender-acties |
| previewmap | modelaanzichten, stroken en gifjes per animatie |

Met een lijst animaties is het een snelle proef en blijft de game onaangeraakt. De melding `LET OP past niet in het frame` betekent: `FRAME` groter of de beweging kleiner.

## Een nieuw Morfje

1. Zet het ontwerp in `blender/creatures/<id>/<naam>_ontwerp.png`: voorkant, zijkant, achterkant en schuin, op dezelfde schaal.
2. Kopieer het voorbeeld dat er het meest op lijkt naar `<id>.py` en vul in:
   - `KLEUR`: per materiaal vijf tinten (lijn, donker, midden, licht, hoogste licht), gemeten in het ontwerp.
   - `PXU`: sprite-pixels per 100 ontwerp-pixels. Kies hem zo dat hij even groot wordt als `px/<id>.png`.
   - `BOT`: het skelet. Alleen links invullen, `spiegel()` maakt rechts. `wortel` is verplicht, `kop` ook bij een gestempelde snuit.
   - `bouw(m)`: `m.lijf` smelt bollen tot één soepele huid, `m.buis` is voor vinnen, poten en staarten, `m.bol` voor ogen en losse delen. `m.voor(x, z)` geeft het punt op het gezicht, zodat neus en ogen altijd aansluiten.
   - `PRENTMAAT`: framemaat van de oude `px/<id>.png`, voor het portretje.
   - `ANIM` en `houding(h, naam, k, n)`: de zes bewegingen `rust`, `loop`, `aanval`, `geraakt`, `winst`, `slaap`.
3. Draai een proef per animatie, bekijk de stroken, en draai dan alles.

## Wat de werkplaats zelf regelt

- Voeten op de grond in elk frame; `h.zweef` tilt hem op voor een sprong.
- Rust en lopen in acht richtingen, de rest naar links en rechts zoals in het gevecht. Schuin voor staat 32 in plaats van 45 graden, zodat het gezicht leesbaar blijft.
- Ogen (`h.ogen`: open, half, dicht, blij, knijp) en snuit (`h.snuit`: open, groot, dicht) worden als pixelpatroon gestempeld. Kleiner dan acht pixels leest een gerenderd gezicht niet.
- Elke soort kan eigen patronen meegeven met `OOGPATROON` en `SNUITPATROON`. `OOGSPIEGEL` spiegelt het patroon voor het andere oog.
- `NAVEER` laat staart, oren, vlam of blaadjes vanzelf nadeinen als een veer. Per bot: slagen per seconde, demping en grootste uitslag. De lus blijft sluiten.
- `h.been(...)` zet een voet op een vaste plek en buigt de knie zelf, zodat poten niet glijden als het lijf beweegt. `h.wereld(...)` houdt bijvoorbeeld de kop waterpas.
- `GLOED` maakt materiaal dat zelf licht geeft: van binnen geel, naar de rand rood, van welke kant je ook kijkt.
- `KEER` spiegelt het Morfje in gekozen richtingen, zodat een vlam of staart opzij zichtbaar blijft.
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
- Hergebruiken zonder werk: ogen, snuit, licht, lijnen, vel, previews, koppeling met de game. Per Morfje opnieuw: kleuren, vormen en houdingen. Een ander lijf (vier poten, vleugels, geen poten) vraagt ook een eigen loop.

De oude sprite `px/<id>.png` blijft altijd staan: hij springt in als het nieuwe vel niet laadt, en met `?origineel` in de link speel je er helemaal mee.
