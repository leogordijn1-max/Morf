# Morfjes — herstel van ontwerp en beweging

Werk deze opdracht zelfstandig af voor alle 33 bestaande soorten. Leo wil de herkenbaarheid van de originele tekeningen terug en natuurlijkere bewegingen op telefoon. Behoud voortgang van andere commits. Controleer eerst wat sinds 90f1e01 al is opgelost. Werk in kleine commits per wijziging of familie. Ga zonder tussentijdse goedkeuring door tot alle families getest zijn. Meld echte blokkades en ga verder met de rest.

## Bewijs en grenzen

Op 90f1e01 zijn 33 ontwerpbladen vergeleken met een driekwartbeeld in rust en zijn de 33 zijwaartse loopreeksen bekeken. In game/src/data/vellen.json zijn er 198 clips met samen 9064 frameposities inclusief richtingen. Geen lege of randrakende frames gevonden bij controle van het alfakanaal. In elke looprichting zijn alle frames onderling verschillend. Dit zegt niets over voetcontact, timing of de kwaliteit van de beweging in de game. Die moet je nog live testen. Onderstaande lijst combineert zichtbare verschillen met te controleren punten. Verander alleen wat bij vergelijking daadwerkelijk verbetering geeft. Bewaar de originele PNG's in blender/creatures/<id>/ als vaste referentie.

## Eerst de gedeelde beweging herstellen

1. Reproduceer in game/src/spel.ts met een volger die achterblijft. De verplaatsing gebruikt een eigen minimumsnelheid, de resterende afstand tot een spoorpunt en soms 1,5× inhaalsnelheid. De animatie gebruikt 0,8 + 0,1 × spelersnelheid. Laat de stapfase van lopers afhangen van hun eigen werkelijk afgelegde afstand gedeeld door de afstand per cyclus per soort. Kalibreer op de beweging van de steunvoet in wereldruimte. Doe dit ook bij wilde lopers. Negeer teleportaties. Laat sprongen een volledige afzet en landing maken en houd vleugelslagen en zweven tijdgestuurd. 
2. Wilde bewegende niet-zwemmers krijgen allemaal abs(sin(t × 10)) × 0,1 extra hoogte. Schakel dit uit voor de gerenderde cycli en controleer grondcontact, schaduw en vlieghoogte. Behoud waterpeil en eventuele noodzakelijke hoogte voor vliegers. Vergelijk wild en volger naast elkaar.
3. Het volgen kiest steeds het dichtstbijzijnde spoorpunt plus één. Test krappe bochten, kruisingen en afremmen rond de volgafstand. Voorkom vastlopen op een bijna bereikt punt en afwisselend starten/stoppen met aparte start- en stopdrempels. In game/src/beeld/figuur.ts reset speel('loop') de tijd. Bewaar de pasfase bij korte onderbrekingen, eindig op een steunpose. Voorkom heen en weer schakelen rond de 45° sectorgrenzen. Behoud snelle bewuste omkeringen.
4. Controleer wilde richting bij stoppen. Die springt naar 7 of 1 en spiegel wordt na kijk overschreven. Bewaar de laatste kijkrichting waar passend. Controleer de overgang van acht richtingen naar twee voor slaap en acties. Eenmalige clips gebruiken een timer in echte seconden terwijl de frametijd met snelheid schaalt. Isoleer actietiming van het looptempo en test het laatste frame en het moment van impact.
5. Maak vóór massaal renderen een proef met Smeulvos, Koraalrob en Gletsjerreus. Vergelijk in dezelfde camera bij ware telefoongrootte en vergroot. Gebruik de uitkomst direct bij de rest. Pas de Blender-bron of generator aan zodat hergeneratie de fixes behoudt. Geen globale vervorming van de hele sprite.

## Per soort — ontwerp en bewegingsdoel

| ID | Ontwerp naast de originele PNG | Beweging om te testen en verfijnen |
|---|---|---|
| kooltje | Bewaar de zittende babyvorm, grote oren, crèmekleurige voetjes en dunne staart | Laat de achterhand overeind komen voor de eerste stap, vlam volgt vertraagd |
| smeulvos | Vlammen raken elkaar in driekwartbeeld. Geef beide dunne staarten afzonderlijk leesbare bogen en behoud de lage houding | Lenige diagonale passen, staarten met verschillende fase |
| vulkaros | Herstel het volume van de vurige kraag en de gelaagde staartwaaier rond de donkere kop | Krachtige afzet, rustige kop en uitlopende vlammen |
| drupsel | Vergelijk de kleine mond en smalle vinnen met de open lach en brede ronde vinnen van Parelpup | Buik draagt gewicht, vinnen duwen af, staart volgt |
| plonsotter | Koraalrob heeft nu een compact rechtop lijf en hoekige vinnen. Herstel de lange hals, golvende vinranden en gespleten staart | Vloeiende golf van borst naar staart, afzet met vinnen op land |
| getijdraak | De blauwe golfmanen lezen als een massief blok. Scheid krullen met lichte schuimranden en open ruimte | Laat manen, hals en staart na elkaar bewegen |
| sprietje | Houd gezicht en oogjes zichtbaar onder de eikeldop, herstel de structuur van de dop | Kleine wisselende passen, spruit veert na |
| knopbeer | Vergelijk de hoogte van de jonge boom, de mosrand en spiralen op de knieën | Duidelijke steunpoten, boom volgt de romp vertraagd |
| eikentoren | Kroon oogt fel en vlak. Breng donkere bladlagen, dikke gedraaide takken en zichtbare stam terug | Zware passen met geringe beweging van de kroon |
| kiezelkrab | Check de ronde steenstructuur en zichtbaarheid van ogen onder de rand | Zijwaarts scharen met afwisselende steunpoten |
| kristalkrab | Behoud de ruwe rode rotslagen en het licht uit de kern, controleer schaarvorm | Poten verplaatsen afzonderlijk, kristal blijft stabiel |
| canyonkolos | Vergelijk de hoekige voorste schaar en de andere schaar met alle vier aanzichten. Geen extra wapens of armen | Zwaar zijwaarts lopen, duidelijke belasting voor het slaan |
| vonkkuiken | Behoud ronde kuikenvorm, kleine snavel en donkere vleugeltips | Korte stapjes met zichtbare voetwissel |
| bliksemvleugel | Check de gele bliksemtekening en de scheiding tussen vleugel en staart | In de zijreeks blijven vleugels hoog. Maak grondpas of vlucht duidelijk herkenbaar |
| stormarend | Bewaar brede vleugelspanwijdte en lange puntige staartveren | Controleer volledige neerwaartse slag in vlucht of ontspannen gevouwen vleugels op de grond |
| klinklarf | Vergelijk ronde segmenten, oranje randen en pootjes onder de schaal | Laat segmenten achtereenvolgens samentrekken en strekken |
| staalkever | Houd de kaakpunten los van elkaar en laat alle poten afleesbaar | Wissel twee driepotige steungroepen af |
| titanridder | Check de donkere taille, imposante schouders en scherpe klauwen | Gewicht op één been per stap, klauwen bewegen tegengesteld |
| gifvisje | Bewaar brede glimlach, wangvlekken en paarse vin met gele stippen | Staart stuurt de golf, kop blijft relatief stabiel |
| neonkikker | Check de felroze rugvlekken, groene tenen en ronde ogen | Laat horizontale afstand vooral tijdens de sprong ontstaan, met korte hurklanding |
| sporenkoning | Bewaar de ogen onder de hoed en de losse kleine paddenstoelen | Lage zware afzet en zachte landing, hoed veert na |
| vriesbeer | Vergelijk ronde wangen, lach en compacte zithouding met de welp | Speelse korte vierpotige stap, nette overgang uit zit |
| kristalbeer | Vergelijk de puntige schouderkraag en ijsrug met de vrij gladde witte romp | Zichtbare schouderrol en vaste voorpoot tijdens belasting |
| gletsjerreus | Grote losse rugpunten domineren het zijbeeld. Herstel de brede borst, zware vuisten en gelaagde ijskraag | Maak de gewichtsverplaatsing tussen beide voeten duidelijk en laat vuisten uitzwaaien |
| sterrups | Houd de stervormige ogen, voelers en lila segmenten leesbaar | Achterlijf trekt in, kop schuift daarna vooruit |
| maancocon | Check de gouden banden, maansikkel en kleine zijvleugels | Rustige zweefcyclus, vleugeltjes sneller dan het lijf |
| kosmosvlinder | Vergelijk de fijne maantekens en lintstaarten met de vereenvoudigde vleugelvlakken | Vleugels draaien vanaf de wortel, linten volgen vertraagd |
| mompel | Bewaar het ingebakerde silhouet en de smalle lichtjes van de ogen | Test of de forse verticale beweging als bewuste sprong leest, met afzet en landing |
| nachtmompel | Herstel waar nodig de zachte borstkraag en gebogen vleugelranden | Vleugels vouwen bij opslag en strekken bij neerslag |
| schimvorst | Controleer de recent aangepaste strenge kop, kroon, rafelranden en paarse rookkrullen | Houd kop stabiel en laat rook en vleugels onafhankelijk uitlopen |
| wolklam | Bewaar ronde wolkrullen, kleine hoorntjes en mintgroene tekens | Lichte huppel met afzet van de achterpoten |
| windram | Check de volle borstwol en krullen langs flanken en staart | Stevige draf, kop en hoorns blijven samen stabiel |
| bergkoning | Herstel de lange golvende manen onder de zware spiraalhoorns en de gelaagde windlinten | Statige passen met rustige kop, linten volgen de draai |

## Vereist bewijs voor afronding

- Maak een herhaalbare preview voor alle 33 met originele tekening en oude en nieuwe render. Toon voor, links, achter en schuin links op gelijke schaal met dezelfde grondlijn. Daarnaast bewegende vergelijkingen op normale snelheid. Gebruik kolom én rij per clip uit het manifest, sommige vellen hebben meerdere clips op dezelfde rij.
- Controleer voor elk ID rust en loop in acht richtingen en aanval, geraakt, winst en slaap aan beide kanten. Bekijk de lusovergang, anatomie, oogrichting, schaduw, uitsnede, effecttiming en terugkeer naar rust. Bewaar een korte bevinding en teststatus per soort. Geen willekeurige details toevoegen om een verschil te forceren.
- Speel op een smal mobiel scherm bij 30 en 60 fps. Test sluipen, sprinten, inhalen, stoppen, omkeren, bocht, brug, helling, water, slapen en gevecht. Kijk of een steunvoet op dezelfde plek in de wereld blijft. Controleer laadtijd, geheugengebruik en frametijd voor en na. Draai de bestaande build en tests en rapporteer de uitkomsten.
- Lever commits, previews, resterende afwijkingen en een overzicht van werkelijk geteste soorten op. Laat onbevestigde punten expliciet open.
