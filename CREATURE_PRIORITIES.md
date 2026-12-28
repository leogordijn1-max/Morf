# Welke Morfjes verdienen nog tijd?

Beoordeling van de spelversies op 871472d. De losse Smeulvos-proef blijft buiten de game. Deze lijst vervangt de brede opdracht uit CREATURE_REVIEW.md voor de volgende ronde.

## Opdracht voor Claude Code

Pak uitsluitend de drie rode soorten aan, in onderstaande volgorde. Werk aan de onderdelen die hun silhouet bepalen. Hergebruik het skelet en goede bewegingen waar dat kan. Laat de overige dertig en de gedeelde renderer intact. Geen nieuwe universele stijlronde. Controleer nieuwere wijzigingen en behoud lokaal werk.

Maak eerst per soort een goedkope proef van de voor-, zij-, achter- en linksvoorpose, naast de tekening en de huidige sprite op gelijke schaal. Bekijk ook de drie evoluties naast elkaar op een donkere en een lichte spelachtergrond. Render pas alle clips als het verschil op klein formaat overtuigt. Houd de oude versie als de winst alleen ingezoomd zichtbaar is. Geen tussentijdse toestemming nodig. Lever per soort een aparte commit, een korte voor/na-GIF op spelgrootte en een verslag van de draai-, loop- en gevechtstest. Controleer alle richtingen, voet- of vincontact, zichtbaarheid van het gezicht, impact van aanvallen en overgang naar rust. Draai de bestaande tests. Meld wat niet live getest kon worden. Stop na rood.

## Rood · drie gerichte verbouwingen

1. **Canyonkolos** (canyonkolos). In de [vergelijking](docs/vergelijking/canyonkolos.png) heeft het model een blokhamer die ik in de getekende aanzichten niet herken. De ogen verdwijnen onder een vrij gladde stapel steen. De eindvorm hoort breder en zwaarder te ogen dan Kristalkrab. Vervang de blokvorm door een gelaagde zware rotsklauw naar de tekening. Breng de poten breder onder de schaal, geef het gezicht een donkere opening en laat breuklijnen doorlopen. Behoud de timing van de slag en de spelregels. Test dat de klauw ook bij de impact herkenbaar blijft en het gezicht in rust vrij is. Voeg geen wapens toe aan de eerdere stadia.
2. **Koraalrob** (plonsotter). In de [vergelijking](docs/vergelijking/plonsotter.png) veranderen de lange soepele voorvinnen in vlakke waaiers en de rugvin domineert de hals. Bouw een vloeiende lijn van kaak naar borst, verleng de voorvinnen met gebogen uiteinden en maak één lob van de staart schuin naar achteren gericht. Houd de eigen zeeleeuwengang. Controleer alle acht draairichtingen achter elkaar, vooral voor naar schuin waar de staart van formaat wisselt. Het moet op kleine schaal een sierlijke tussenstap zijn tussen Parelpup en Oceaanvorst.
3. **Gletsjerreus** (gletsjerreus). Op de [tekening](docs/vergelijking/gletsjerreus.png) omlijsten schouders en ijskraag een dreigende kop. In de sprite steken vooral lange rugspiesen uit en verdwijnt het kleine gezicht in wit. Draai de buitenste platen richting schouders, kort de langste rugpunten in, accentueer wenkbrauw en snuit met donkerblauw en scheid vuist en duim. Behoud de tweebenige gang. Test of kop, beide vuisten en borst ook bij een frontale aanval afzonderlijk zichtbaar blijven. De stap vanaf Kristalbeer moet vooral in kracht en houding zitten.

## Oranje · later uitsluitend beweging testen

Dit zijn vermoedens uit de framevolgorde. Reproduceer eerst bij normale snelheid als volger en wild exemplaar. Alleen aanpassen als het ook op een telefoon stoort.

| Soort | Risico en kleinste ingreep |
|---|---|
| Parelpup (drupsel) | De buik komt hoog los tijdens de vinbeweging. Controleer of dat als huppel of zweven leest. Bij zweven de borst lager houden tot de vinnen afzetten. |
| Stormarend (stormarend) | De volle rustvleugels worden bij lopen een compact pakket. Test herhaald starten en stoppen. Laat de vleugels in twee tussenposes invouwen als het silhouet plots krimpt. |
| Sterrups (sterrups) | De segmenten lopen in zijaanzicht visueel samen. Laat de achterste segmenten eerst aansluiten en daarna de kop reiken als hij nu over de grond lijkt te schuiven. |

## Geel · acht lokale verbeteringen bij een volgende render

| Soort | Eén wijziging die op klein formaat telt |
|---|---|
| Oceaanvorst (getijdraak) | Maak de buitenste golfkrullen los van de kop met twee openingen. Ook de tekening bevat veel concurrerende krullen. Laat fijn schuim weg. |
| Mospantser (knopbeer) | Geef het mos aan de voorkant een donkere onderrand zodat het oog op een groene bosachtergrond vrij blijft. |
| Oerwoudreus (eikentoren) | Laat meer van de gedraaide stam onder de kroon zien. Het lijf lijkt veel op Mospantser en het verschil moet al in silhouet overtuigen. |
| Kristalkrab (kristalkrab) | Breek de gladde ring rond de opening op in hoekige kristalvlakken. Houd de kern als herkenningsteken van stadium twee. |
| Staalkever (staalkever) | Donkere contactlijn tussen de zilveren kaken en het schild voor het vooraanzicht. |
| Vrieswelp (vriesbeer) | Geef de kleine mond één donker accent voor de glimlach uit het ontwerp. Behoud de ronde kop. |
| Schimvorst (schimvorst) | Maak een rustige donkere zone achter de ogen. Ook de tekening is erg druk rond het gezicht. Schrappen levert hier meer op dan extra rook. |
| Bergkoning (bergkoning) | Geef de manen een langere asymmetrische boog over de schouder. De hoorns alleen dragen nu het verschil met Windram. |

## Groen · negentien houden

| Familie | Waarom behouden |
|---|---|
| Vuur | Sintelwelp (kooltje), Smeulvos (smeulvos) en Vulkaros (vulkaros) hebben een goed leesbare groei van enkele vlam naar dubbele staart en waaier. De incidentele overlap bij Smeulvos rechtvaardigt de kosten van vervanging niet. |
| Blad | Eikelpad (sprietje) heeft een helder gezicht onder een herkenbare dop. |
| Aarde | Kiezelkrab (kiezelkrab) werkt juist dankzij de simpele ronde steen en kleine scharen. |
| Storm | Vonkkuiken (vonkkuiken) en Bliksemvleugel (bliksemvleugel) hebben duidelijk verschillende proporties met dezelfde gele kuif en donkere veerpunten. |
| Metaal | Klinklarf (klinklarf) en Titanridder (titanridder) delen de oranje naden. De ridderhouding maakt de derde vorm direct herkenbaar. |
| Gif | Gifvisje (gifvisje), Neonkikker (neonkikker) en Sporenkoning (sporenkoning) vormen de sterkste ontwikkeling. Staart, springpoten en hoed communiceren drie eigen rollen. De afwijkende houding van Neonkikker schaadt de herkenning nauwelijks. |
| IJs | Kristalbeer (kristalbeer) heeft een sterke vierpotige houding en een duidelijke ijsrug. |
| Kosmos | Maancocon (maancocon) en Nachtkeizerin (kosmosvlinder) behouden de maansikkel en hebben sterk contrasterende contouren. De fijne nevel van het ontwerp hoeft op mobiel niet terug. |
| Schim | Schemerpop (mompel) en Nachtvleer (nachtmompel) groeien logisch van ingepakte vleugels naar open spanwijdte. |
| Wind | Wolklam (wolklam) en Windram (windram) zijn herkenbaar door de wolkrullen en groene hoorns. De slankere romp van Windram is acceptabel. |

## Basis van de beoordeling

Alle 33 [vergelijkingen](docs/vergelijking) zijn bekeken met de originele vier aanzichten, de huidige voorste driekwartsprite op oorspronkelijke pixelmaat en framevolgordes van rust, zijwaartse beweging en aanval. Ook de eerdere [bevindingen](docs/vergelijking/bevindingen.json) zijn meegewogen. Prioriteit volgt zichtbaarheid tijdens spelen, verschil tussen evoluties en verwachte winst per werkuur. Dit is een visuele selectie. Snelheid, grondcontact in de wereld en leesbaarheid op een echt toestel moeten nog live worden bevestigd.
