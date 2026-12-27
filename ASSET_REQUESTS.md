# Beelden voor Morfjes, fase 1 (Fluisterbos)

Deze lijst is voor ChatGPT. De game draait nu al zonder deze beelden: alles hieronder vervangt of verrijkt iets wat er al staat.
Werk van boven naar beneden, want bovenaan zie je het meeste verschil.

## Regels voor elk sprite-vel

| | |
|---|---|
| Bestand | PNG, 32 bits, echt transparante achtergrond (geen witte, grijze of geblokte achtergrond) |
| Pixels | Echte pixel-art op ware grootte: 1 getekende pixel = 1 pixel in het bestand. Niet vergroot, geen vervaging, geen half doorzichtige randen |
| Raster | Elk frame precies even groot, zonder tussenruimte, zonder lijnen, tekst of nummers |
| Voeten | In elk frame op dezelfde hoogte en in het midden. Anders trilt de figuur |
| Marge | Minstens 2 lege pixels rondom in elk frame. Staart, vlam of blad mag nooit in het buurframe steken |
| Schaduw | Niet meetekenen. De game maakt zelf schaduw |
| Licht | Zacht, van linksboven. Geen gloed rond de figuur, die maakt de game ook |
| Stijl | Donkere gekleurde omlijning (geen puur zwart), 3 à 4 tinten per kleur, zoals `px/sprietje.png` en `px/knopbeer.png` |
| Camera | De wereld wordt schuin van boven bekeken, ongeveer 35 graden. Je ziet dus een klein beetje van de bovenkant |

**Lukt een heel vel niet strak?** Lever dan losse PNG's, één per houding, allemaal even groot. Ik zet ze zelf in het raster.
Geef altijd het bestaande vel uit `px/` als voorbeeld mee, zodat het dezelfde creature blijft.

**Volgorde van richtingen** (rijen van boven naar beneden, gezien vanaf de camera):
voor, rechtsvoor, rechts, rechtsachter, achter, linksachter, links, linksvoor.

## 1. De held (belangrijkst)

Nu staat er een testfiguur uit Blender: `game/public/wereld/held.png`.

### 1a. Ontwerpblad
- `held_ontwerp.png`, 2048 x 2048, witte achtergrond mag hier wel.
- Dezelfde figuur van voren, van opzij, van achteren en schuin van voren, rechtop, armen iets los van het lijf.
- Kind of tiener van ongeveer 12 jaar, avontuurlijk, herkenbaar silhouet op 60 pixels hoog. Hoofd ongeveer een derde van de lengte.
- Warm accent (sjaal, muts of rugzak) dat opvalt tegen groen gras. Vermijd groen als hoofdkleur.
- Geen logo's en niets wat op een bestaande gamefiguur lijkt.

Met alleen dit blad kan ik het 3D-model in Blender aanpassen en alle richtingen zelf renderen. **Dit is de beste route.**

### 1b. Of direct een vel
- `held.png`, **1152 x 768**, frames van **96 x 96**, 12 kolommen en 8 rijen.
- Kolom 1 t/m 4: stilstaan en ademen. Kolom 5 t/m 12: een loopcyclus van 8 frames.
- Eén rij per richting, in de volgorde hierboven.
- Voetzolen op 16 pixels vanaf de onderkant. Figuur ongeveer 64 pixels hoog.

## 2. Aanval en geraakt worden

Nu beweegt en vervormt de game het bestaande plaatje. Eigen houdingen maken gevechten veel sterker.

- Per creature `NAAM_actie.png`: 6 kolommen, 2 rijen. Kijkt naar **links**, net als de bestaande vellen.
- Rij 1, aanval: 1 en 2 uithalen, 3 springen of slaan, 4 raak, 5 en 6 terugkomen.
- Rij 2, geraakt: 1 en 2 klap, 3 en 4 wankelen, 5 en 6 herstellen.

| Volgorde | Creature | Bestand | Frame | Heel vel | Aanval |
|---|---|---|---|---|---|
| 1 | De Oude Mospantser | `knopbeer_actie.png` | 116 x 113 | 696 x 226 | Komt op zijn achterpoten en stampt neer |
| 2 | Parelpup | `drupsel_actie.png` | 64 x 48 | 384 x 96 | Slaat met zijn staart, spetters aan de vin |
| 3 | Sintelwelp | `kooltje_actie.png` | 65 x 77 | 390 x 154 | Springt met vlammende staart naar voren |
| 4 | Eikelpad | `sprietje_actie.png` | 58 x 61 | 348 x 122 | Trekt zich in en ramt met zijn schild |
| 5 | Klinklarf | `klinklarf_actie.png` | 61 x 42 | 366 x 84 | Rolt zich half op en ramt |
| 6 | Vonkkuiken | `vonkkuiken_actie.png` | 55 x 60 | 330 x 120 | Vleugels wijd, pikt, vonkjes in de veren |
| 7 | Gifvisje | `gifvisje_actie.png` | 72 x 37 | 432 x 74 | Blaast zich op en spuugt |
| 8 | Sterrups | `sterrups_actie.png` | 58 x 72 | 348 x 144 | Richt zich op, stippen lichten op |

Steekt een houding buiten het frame, bijvoorbeeld door open vleugels? Maak dan alle frames van dat vel even veel groter en zet de nieuwe maat in je bericht.

## 3. Meer richtingen in de wereld

Creatures lopen nu altijd van opzij. Met een voor- en achterkant voelt het bos echter.

- `NAAM_wereld.png`: 6 kolommen, **8 rijen**, zelfde framemaat als in de tabel hierboven.
- Rij 1 t/m 4 stilstaan: voor, rechts, achter, links. Rij 5 t/m 8 lopen, in dezelfde volgorde.
- Eerst de creatures die je kunt laten meelopen: `drupsel`, `kooltje`, `sprietje`. Daarna `klinklarf`, `vonkkuiken`.
- Voorbeeld: `drupsel_wereld.png` is 384 x 384.

## 4. Gezicht van de Fluisterboom

- `fluisterboom_portret.png`, 512 x 512, transparant, pixel-art zoals hierboven op 128 x 128 en daarna exact 4 keer vergroot.
- Een oude, vriendelijke eik. Het gezicht zit in de schors, met zacht mintgroen licht (`#8ff5d2`) in de ogen.
- Drie versies naast elkaar in één bestand mag ook (1536 x 512): rustig, blij, geschrokken.

## 5. Bewoners voor later in het bos

Alleen ontwerpbladen, zoals 1a (2048 x 2048, vier kanten):

1. `npc_oma_mos.png`: oude kruidenzoekster met een grote mand. Rustig en een beetje geheimzinnig.
2. `npc_rivaal.png`: kind van dezelfde leeftijd als de held, zelfverzekerd, koele kleuren.
3. `npc_wachter.png`: boswachter met lantaarn en lange jas.

## 6. Sfeerbeelden als referentie

Deze komen niet in de game. Ik gebruik ze om licht, kleur en vormen op te bouwen. Staand, 1080 x 1920, geen figuren en geen tekst.

1. `ref_spiegelmeer_dag.png`: het volgende gebied. Een helder meer in een bosrand, spiegelend water, waterlelies, een oude steiger.
2. `ref_spiegelmeer_nacht.png`: dezelfde plek in maanlicht.
3. `ref_fluisterbos_diep.png`: een donkerder deel van het huidige bos met reuzenwortels en gloeiende paddenstoelen.

## 7. Titel en icoon

- `logo.png`: het woord **Morfjes**, 1600 x 600, transparant, goed leesbaar op 200 pixels breed.
- `icoon.png`: 1024 x 1024, dichte achtergrond, één creature groot in beeld, belangrijke delen binnen de middelste 80%.

## Aanleveren

Zet alles in één map met precies deze bestandsnamen, of stuur een zip. Een deel is ook goed.
Ik voeg de vellen per figuur samen in `game/public/figuren/`. Daarna is het één regel aanpassen in `game/src/data/figuren.ts`.
