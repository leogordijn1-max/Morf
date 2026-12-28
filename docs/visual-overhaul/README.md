# Fluisterbos: nieuwe look (fase 2)

De spelwereld is vernieuwd. De Morfjes, het verhaal en de spelregels zijn hetzelfde gebleven.

## Bewegend beeld

Alles is opgenomen in het spel zelf, op stand hoog.

| Film | Wat je ziet |
|---|---|
| [spelbeeld.mp4](film/spelbeeld.mp4) | Een wandeling van het begin naar de Fluisterboom |
| [water.mp4](film/water.mp4) | Stroming, schuim, spiegeling en kringen bij de stapstenen |
| [waterval.mp4](film/waterval.mp4) | De oever bij de waterval |
| [zwammenkring.mp4](film/zwammenkring.mp4) | Lichtgevende zwammen, vuurlicht op de grond |
| [donkerwoud.mp4](film/donkerwoud.mp4) | Grondmist en vuurvliegjes |
| [altaar.mp4](film/altaar.mp4) | Kristallen en paars licht |
| [nacht.mp4](film/nacht.mp4) | De Fluisterboom in de nacht |

## Voor en na

Links de oude versie, rechts de nieuwe op stand hoog. De speler staat steeds op precies dezelfde plek. De camera kijkt op sommige plekken nu wat verder of vlakker, want de camerastand per plek is onderdeel van de vernieuwing. Het donkere woud, het altaar en de aankomst bestonden eerst niet als aparte plek; daar zie je wat er toen op die plaats stond.

**Begin van het pad**

![Begin van het pad, links voor en rechts na](vergelijking/start.jpg)

**Kruising**

![Kruising, links voor en rechts na](vergelijking/kruising.jpg)

**Beek met brug**

![Beek met brug, links voor en rechts na](vergelijking/brug.jpg)

**Stapstenen**

![Stapstenen, links voor en rechts na](vergelijking/stenen.jpg)

**Zwammenkring**

![Zwammenkring, links voor en rechts na](vergelijking/kring.jpg)

**Oude ruïne**

![Oude ruïne, links voor en rechts na](vergelijking/ruine.jpg)

**Verborgen hoek met kist**

![Verborgen hoek met kist, links voor en rechts na](vergelijking/geheim.jpg)

**Zonnige wei**

![Zonnige wei, links voor en rechts na](vergelijking/wei.jpg)

**Oever bij de waterval**

![Oever bij de waterval, links voor en rechts na](vergelijking/oever.jpg)

**Berkenkring**

![Berkenkring, links voor en rechts na](vergelijking/berken.jpg)

**Donker woud**

![Donker woud, links voor en rechts na](vergelijking/donker.jpg)

**Paars altaar**

![Paars altaar, links voor en rechts na](vergelijking/altaar.jpg)

**Aankomst bij de Fluisterboom**

![Aankomst bij de Fluisterboom, links voor en rechts na](vergelijking/aankomst.jpg)

**De Fluisterboom**

![De Fluisterboom, links voor en rechts na](vergelijking/boom.jpg)

Gevecht, nacht en eindbaas staan in [gevecht-en-nacht.jpg](gevecht-en-nacht.jpg). De drie standen naast elkaar staan in [standen.jpg](standen.jpg).

## Prestaties

Gemeten op één laptop met ingebouwde Intel-videokaart, in Chrome zonder venster, oud en nieuw direct na elkaar. Een frametijd onder 16,7 ms is genoeg voor 60 beelden per seconde.

**Er is niet op een echte telefoon gemeten.** De standen zijn ingericht op oude, gewone en snelle telefoons, maar of ze daar 30 of 60 beelden per seconde halen moet nog blijken.

| | Voor | Laag | Midden | Hoog |
|---|---|---|---|---|
| Beeld per scherm van 390 bij 844 | 780 x 1688 | 487 x 1055 | 682 x 1477 | 780 x 1688 |
| Frametijd gemiddeld, ronde 1 / ronde 2 (ms) | 7,9 / 6,5 | 8,6 / 7,6 | 15,7 / 10,8 | 16,3 / 15,5 |
| Frametijd zwaarste plek, ronde 1 / ronde 2 (ms) | 10,0 / 8,1 | 10,4 / 8,6 | 18,0 / 12,0 | 19,0 / 17,0 |
| Tekenopdrachten, gemiddeld | 48 | 80 | 104 | 134 |
| Driehoeken, gemiddeld | 42.129 | 66.559 | 79.227 | 99.824 |
| Laadtijd vanaf de lokale server (ms) | 1.776 | 2.912 | 3.507 | 3.317 |
| Download (KB, zonder compressie) | 3.548 | 4.525 | 4.525 | 4.525 |
| Texturen / geometrieën / shaders | 9 / 55 / 12 | 13 / 90 / 13 | 20 / 92 / 17 | 20 / 92 / 17 |
| JavaScript-geheugen (MB) | 8 | 12 | 11 | 13 |

Frametijd per plek in ms, ronde 1 / ronde 2:

| Plek | Voor | Laag | Midden | Hoog |
|---|---|---|---|---|
| start | 7,5 / 5,4 | 7,0 / 6,2 | 14,2 / 11,4 | 11,6 / 13,2 |
| kring | 9,6 / 6,8 | 9,0 / 8,6 | 18,0 / 9,9 | 19,0 / 16,7 |
| brug | 7,3 / 7,1 | 10,4 / 8,3 | 16,6 / 10,2 | 16,4 / 14,0 |
| stenen | 10,0 / 8,1 | 8,9 / 7,8 | 16,0 / 12,0 | 18,5 / 16,8 |
| wei | 6,3 / 5,9 | 8,9 / 6,7 | 17,2 / 11,0 | 17,8 / 17,0 |
| boom | 6,4 / 5,4 | 7,4 / 7,9 | 11,9 / 10,1 | 14,4 / 15,5 |

- De frametijden komen van zes plekken, twee rondes. De rest van de tabel is gemiddeld over vijftien plekken.
- De laptop wisselt zelf van snelheid, dus tussen twee rondes zit soms een derde verschil. Een eerdere ronde gaf hoog 7,3 ms, sneller dan midden. Die is afgekeurd.
- Het nieuwe bos is zwaarder dan het oude. Op deze laptop kiest het spel zelf stand midden.
- Haalt het toestel het niet, dan gaat eerst de scherpte stap voor stap omlaag en daarna de stand.
- Laden duurt langer dan eerst, vooral door het bouwen van meer shaders. Die worden naast elkaar gebouwd; toen dat nog één voor één ging, duurde laden op hoog 4,8 seconden.

## Hoe het werkt

| Onderdeel | Aanpak | Waar |
|---|---|---|
| Zonlicht | Eén vaste schaduwkaart van alle bomen, een keer getekend. Bladschaduw beweegt mee met de wind, wolken schuiven over | `gedeeld.ts`, `wereld.ts` |
| Indirect licht | Hemellicht onder het bladerdak, gebakken in Blender | `licht.png` |
| Stralen | Stappen door de schaduwkaart op kwart resolutie, alleen sterk op de grens van licht en schaduw | `nabewerking.ts` |
| Kleur en sfeer | Eigen licht, mist, kleuren, deeltjes en camerastand per plek, vloeiend gemengd | `plekken.ts`, `sfeer.ts` |
| Bodem | Acht getekende grondsoorten, een keer gemengd op de videokaart op afstand tot pad, bos en water | `wereld.ts`, `stof.py` |
| Begroeiing | Soorten gekozen op vocht, licht en afstand tot het water. Doorschijnend blad, wind, gras dat wijkt voor speler en Morfjes | `wereld.py`, `leven.ts` |
| Water | Stroomkaart die de beek volgt, gespiegelde bomen op lage resolutie, schuim, kringen, lichtvlekken op de bodem | `water.ts` |
| Morfjes in de wereld | Lokaal licht, bladschaduw, contactschaduw en randlicht. Vuur kleurt de grond, ijs geeft koude deeltjes. De modellen zelf zijn niet aangepast | `figuur.ts`, `leven.ts` |
| Camera | Bomen voor de speler lossen op; in een gevecht ook alles voor de tegenstander. Onscherpte alleen bij gevechten en ontdekkingen | `camera.ts`, `wereld.ts` |
| Kwaliteit | Laag zonder schaduwkaart, spiegeling en nabewerking, op 30 beelden per seconde. Midden en hoog met alles, in twee maten | `kwaliteit.ts` |

De TypeScript-bestanden staan in `game/src/beeld/` en `game/src/data/`, de Python-bestanden in `blender/fluisterbos/`.

## Gecontroleerd

- 49 van de 49 tests slagen, waaronder bereikbaarheid van alle plekken.
- Een speelbot heeft het hele avontuur uitgespeeld op laag en op midden: vangen, drie lichtjes, kist, eindbaas, poort en herladen. Op midden was dat de eindversie, op laag de versie vlak voor de laatste ronde aan bodem en kleur.
- De plaatjes en films hierboven zijn nagekeken.

## Wat nog beter kan

- Meten op echte telefoons, en daar de standen op bijstellen.
- Hoog zit op deze laptop rond de grens van 60 beelden per seconde. De meeste winst zit in minder driehoeken per boom op afstand.
- Struiken die dicht bij de camera staan lossen op met een zichtbaar stippelpatroon.
- De grote zwammen en de rotsen hebben een hoekiger vorm dan de rest.

## Zelf opnieuw maken

```powershell
node tools/kijkpunten.mjs http://127.0.0.1:5202/ uitmap alles hoog
```

Dat maakt dezelfde foto's en metingen, met het spel aan op dat adres. Films maak je met `tools/film.mjs`, vergelijkingen met `tools/fotoblad.mjs`.
