# Sprint 1: eerlijke baas, eerste evolutie en leesbare gevechten

Uitgevoerd volgens [GAMEPLAY_AUDIT.md](../../GAMEPLAY_AUDIT.md). [Korte opname op 360 x 800](sprint1.mp4): groeilicht, baasgevecht, verlies en opnieuw. Een script speelt daarin en zet het verlies in scène door het team bijna leeg te maken.

## Wat er veranderd is

- **Vaste baas.** De ruïnewachter en de Oude Mospantser hebben een vaste sterkte. Winnen in het wild maakt ze niet meer zwaarder, ook niet in een oud opgeslagen spel.
- **Hulp als je vastzit.** Na twee nederlagen op rij kun je "Opnieuw met hulp" kiezen. Dat geldt alleen voor dat gevecht en staat in beeld.
- **Groeilicht.** Na het tweede lichtje mag één jonge starter uit je verzameling evolueren, nog vóór de baas. Uitstellen kan; dan staat het bij Team.
- **Een breuk levert nu echt iets op.** Het spel raadde aan om oerkracht te bewaren voor een gebroken pantser. Brak je het pantser in je eigen beurt, dan was het alweer hersteld voordat je kon slaan. Nu krijg je één klap op het open pantser, en oerkracht doet dan dubbele schade.
- **Duidelijke beurt.** Bij opladen en RAMP zie je hoeveel pantser er nog is en dat wisselen je beurt kost. Na verlies krijg je één tip over de kans die je miste, en je kunt meteen opnieuw.

## Winstkans tegen de baas, voor en na

200 nagespeelde gevechten per vakje, met dezelfde vaste worpen als de audit. Oud 1,08 en 1,40 zijn de stand na één en na vijf ruime zeges. "Gewoon" is 20% perfect, 60% goed, 20% mis; "geoefend" is 35%, 50%, 15%.

| Starter en team | Gewoon, oud 1,08 | Oud 1,40 | Nieuw | Geoefend, oud 1,08 | Oud 1,40 | Nieuw |
|---|---:|---:|---:|---:|---:|---:|
| Sintelwelp, geen evolutie | 32% | 9% | **64%** | 86% | 49% | **97%** |
| Sintelwelp, met evolutie | 52% | 18% | **88%** | 94% | 73% | **99%** |
| Sintelwelp, evolutie en Gifvisje | 84% | 40% | **99%** | 98% | 90% | **100%** |
| Parelpup, geen evolutie | 16% | 0% | **35%** | 59% | 22% | **87%** |
| Parelpup, met evolutie | 21% | 3% | **50%** | 73% | 32% | **93%** |
| Parelpup, evolutie en Gifvisje | 35% | 11% | **77%** | 87% | 61% | **99%** |
| Eikelpad, geen evolutie | 26% | 3% | **51%** | 73% | 35% | **91%** |
| Eikelpad, met evolutie | 38% | 9% | **78%** | 88% | 52% | **99%** |
| Eikelpad, evolutie en Gifvisje | 59% | 21% | **94%** | 95% | 71% | **100%** |

Het team bestaat verder uit Klinklarf en Vonkkuiken op level 5, of Gifvisje en Klinklarf. Alleen maar stoten wint nog steeds bijna nooit (0 tot 1%).

Parelpup blijft de moeilijkste keuze, want blad is sterk tegen water. Evolueren en een Gifvisje vangen maken dat grotendeels goed. Dit zijn vergelijkingen tussen versies, geen voorspelling van hoe vaak echte spelers winnen.

De baas is ook in het echte spel vergeleken met opgeslagen moeilijkheid 1, 1,32 en 1,8. Leven, schade en ringduur waren precies gelijk.

## Hele avontuur, gespeeld door de bot

| Starter en beeld | Volgorde lichtjes | Perfect / goed / mis | Zelf lopen | Eerste nieuwe soort | Evolutie | Vrije gevechten | Breuk bij de baas | Baaspogingen | Einde |
|---|---|---|---:|---:|---:|---:|---|---:|---:|
| Sintelwelp, laag | berken, kring, ruine | 86 / 14 / 0% | 2 s | 12 s | 73 s | 1 | ja, 1x | 1 | 179 s |
| Parelpup, laag | kring, ruine, berken | 88 / 12 / 0% | 2 s | 12 s | 81 s | 1 | ja, 1x | 1 | 185 s |
| Eikelpad, laag | ruine, berken, kring | 92 / 8 / 0% | 2 s | 24 s | 83 s | 1 | ja, 2x | 1 | 190 s |
| Sintelwelp, midden | kring, berken, ruine | 46 / 33 / 21% | 2 s | 25 s | 69 s | 0 | ja, 1x | 1 | 175 s |
| Parelpup, midden | berken, ruine, kring | 40 / 40 / 21% | 2 s | 13 s | 90 s | 1 | ja, 2x | 1 | 221 s |
| Eikelpad, midden | ruine, kring, berken | 40 / 36 / 25% | 2 s | 80 s | 95 s | 1 | nee | 1 | 222 s |

De tijden tellen vanaf de keuze van de starter. De bot leest niets, kent de weg en kiest meteen, dus een mens doet er veel langer over. Laag is gespeeld op 360 x 800 met een bijna foutloze hand, midden op 390 x 844 met een slordige. Alle zes de runs haalden het einde zonder foutmelding. Bij Sintelwelp op midden was er op dat moment geen wild Morfje om mee te oefenen. Alle cijfers staan in [avontuur-bot.json](avontuur-bot.json).

## Wat verder getest is

- Alle zes volgordes van lichtjes, oude opslag met twee en met drie lichtjes, uitstellen, herladen tijdens de keuze en herladen midden in de evolutie.
- Stapels, glanzende exemplaren en een team waarin de nieuwe vorm al zit.
- Alle nieuwe teksten met lange namen op 360 x 800 en 390 x 844. De naam Bliksemvleugel liep daar over de energie heen; dat is opgelost.

## Nog open

- **Mensen:** er heeft nog niemand gespeeld. Of de tips helpen en of de baas leuk zwaar is, weten we dus niet.
- **Echte telefoon:** niet getest. Alles draaide in Chrome op een laptop met een nagebootst telefoonscherm.
- **Sprint 2 en verder:** niet aan begonnen.
