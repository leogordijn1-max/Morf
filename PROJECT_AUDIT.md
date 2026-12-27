# Morfjes: projectaudit

Datum: 27 december 2026. Branch: `feature/3d-baas-intros`.

## 1. Conclusie

**Advies: richting B, een 2.5D-RPG met een 3D-wereld en jullie bestaande 2D-creatures.** Vooraf gerenderde Blender-video's (uit richting D) blijven erbij voor baas-intro's en verhaalmomenten.

Waarom:

- De 33 creatures zijn het sterkste bezit van het project. In B blijven ze pixel voor pixel intact.
- Een 3D-gebied is hier uit code te maken. Het testbos is in één sessie gebouwd, is 0,65 MB groot en draait live in de browser.
- Volledig 3D valt af op kwaliteit: van bovenaf oogt de 3D-versie van een creature slechter dan de originele sprite (zie hoofdstuk 7).

Grootste onzekerheden:

- **Er is nog niets op een echte telefoon gemeten.**
- De hoofdpersoon bestaat alleen als ruwe proef en is minder mooi dan de creatures.
- Er zijn geen aanvals-, schrik- of achteraanzicht-frames van de creatures.

![2.5D-proef](docs/audit/richting_B_25D.webp)

*Proefbeeld van richting B: 3D-bos en held, met de bestaande sprites van Mospantser en Parelpup.*

## 2. Repository

| Onderdeel | Inhoud | Grootte |
|---|---|---|
| `index.html` | De hele game: HTML, CSS en JavaScript, 381 regels | 70 KB (57 KB JS, 11 KB CSS) |
| `px/` | 33 spritesheets, elk 6 frames staan en 6 frames lopen | 1,1 MB, uitgepakt 39 MB geheugen |
| `bg/` | 6 gebiedsachtergronden, 1672 x 941 | 1,2 MB |
| `intro/` | 7 baas-intro's, 540 x 960, 2,6 s | 6 MB |
| `blender/` | Scripts en scènes | zie hoofdstuk 4 |

**Git:** `main` bevat één commit, het origineel. De 3D-intro's staan alleen op `feature/3d-baas-intros` en zijn nog niet samengevoegd. Bij de start van deze audit was de enige niet-gecommitte inhoud de map `render/` (`asmuil_loop.mp4` en `vulkaros.blend`, 46 MB). Die inhoud is nu opgenomen.

**Let op: de repository is openbaar en heeft geen licentiebestand.** Iedereen kan de code en het artwork bekijken en downloaden. Overweeg hem privé te maken als dit een commerciële game wordt.

Er zijn geen wachtwoorden of sleutels gevonden in de bestanden die nu worden gecommit.

## 3. Tools en software

### Computer

Intel Core 7 150U (10 kernen), 32 GB geheugen, geïntegreerde Intel-graphics, 762 GB vrij. Geen losse videokaart: renderen kan, maar zware Cycles-scènes duren lang.

### Geïnstalleerd en bruikbaar

| Tool | Versie | Opmerking |
|---|---|---|
| Blender | 5.3.1 | Werkt zonder venster vanuit scripts |
| Node.js / npm | 26.11 / 11.20 | Geen pakketten geïnstalleerd. Het npm-register is bereikbaar |
| Python | 3.14.8 en 3.13.7 | Alleen pip. NumPy is beschikbaar binnen Blender |
| Git / Git LFS | 2.45.1 / 3.5.1 | Pushen naar GitHub werkt |
| Chrome / Edge | 159 | Headless te besturen |
| VS Code, Visual Studio 2026, .NET 10 | | Niet nodig voor het advies |
| Docker Desktop, WSL | | De Docker-engine is niet getest. WSL heeft alleen de Docker-distributie |

### Niet aanwezig

ffmpeg, GitHub CLI, Java, Android SDK, Unity, Godot, Aseprite, GIMP, Krita, Audacity. Voor richting B is geen van deze direct nodig. Voor een Android-app zijn later Java en de Android SDK nodig. Voor een iOS-app is een Mac met Xcode nodig.

### MCP-servers in deze sessie

| Server | Status | Nut voor dit project |
|---|---|---|
| Blender | Server draait, **geen verbinding met Blender** | Zie hieronder |
| Ingebouwde browser | Werkt | Game testen en screenshots |
| Claude in Chrome | Beschikbaar, niet getest | Testen in de eigen Chrome |
| Computer use | Beschikbaar, niet getest | Desktopprogramma's bedienen |
| Claude-artifacts, Claude Docs | Verbonden | Delen van prototypes en documenten |
| Easel, geplande taken, Claude-platformdocs | Verbonden | Beperkt nut |

Op het claude.ai-account staan geen plugins aan. **Er is geen beeldgenerator en geen verbinding met ChatGPT.** Beelden uit ChatGPT moeten als bestand worden aangeleverd.

## 4. Blender

### Verbinding

- De MCP-server kan Blender niet bereiken op `localhost:9876`. Er draait geen Blender-venster en in de Blender-configuratie is geen add-on gevonden.
- De MCP-functies die Blender op de achtergrond starten falen ook, omdat `BLENDER_PATH` niet is ingesteld.
- **Er was dus geen open scène om te inspecteren.** Geïnspecteerd zijn de opgeslagen scènes.
- Dit blokkeert niets. Alles hieronder is gemaakt door Blender rechtstreeks met Python-scripts te starten. Die aanpak is herhaalbaar en past goed bij Git.
- Live meekijken kan pas als de Blender-MCP-add-on in Blender is geïnstalleerd en aangezet.

### Wat er is gemaakt

| Werk | Bestand | Status |
|---|---|---|
| Asmuil als 3D-voxelbeest, liggend, loop van 5 s | `blender/morfje3d.py`, `blender/scenes/vulkaros.blend`, `docs/audit/asmuil_loop.mp4` | Klaar |
| Intro's voor alle 7 bazen | `blender/baas_intro.py`, `intro/*.mp4` | In de game, getest op desktop |
| Proefgebied Fluisterbos met gerigde held | `blender/proef/gebied.py`, `blender/scenes/proef_fluisterbos.blend` | Proef, geen productiekwaliteit |

De intro's zijn volledig uit het script te reproduceren. Daarom zijn hiervan geen losse `.blend`-bestanden opgeslagen.

**Scène `vulkaros.blend`:** EEVEE, 1280 x 720, 120 frames op 24 fps, 105 objecten. Zes meshes van Asmuil (één per animatieframe, elk ongeveer 110.000 vlakken), een vloer van 180.000 vlakken, basaltzuilen, 90 vonken, vier lampen en een camera die rond het beest draait. Geen skelet: de beweging komt van het wisselen van de zes meshes.

**Hoe de omzetting werkt:** elke pixel wordt een blokje. De diepte volgt uit de afstand tot de rand, donkere lijnen worden groeven en felle kleuren geven licht. De achterkant is een spiegeling van de voorkant.

![Asmuil](docs/audit/scene_vulkaros_31.webp)

![Alle baas-intro's](docs/audit/baas_intros.webp)

*Boven: frame 9, vlak voor de lichtflits. Onder: frame 55.*

## 5. Wat kan er echt?

"Getest" betekent dat het in deze audit is uitgevoerd en gecontroleerd.

| Mogelijkheid | Oordeel | Bewijs en grens |
|---|---|---|
| 3D-modelling | **Goed** voor voxels en gestileerde vormen | Getest: bomen, rotsen, planten, held. Organische modellen op het niveau van de sprites zijn niet haalbaar gebleken |
| Rigging | **Goed** voor eenvoudige figuren | Getest: held met 10 botten, elk lichaamsdeel vast aan één bot. Soepel buigende huid niet getest |
| Skeletanimatie | **Redelijk** | Getest: `rust` en `lopen`. Technisch correct, maar de loop is nog stijf |
| Procedurele omgevingen | **Zeer goed** | Getest: bos met pad, vijver en 998 objecten uit 12 meshes |
| Texturing | **Goed** via kleuren per vlak en het eigen artwork | De vloeren in de intro's halen hun kleur uit `bg/`. Handgeschilderde texturen moeten van buiten komen |
| Belichting | **Zeer goed** | EEVEE getest. Lightmap van 1024 x 1024 gebakken in 15 s |
| Deeltjes | **Goed** | Vonken, sneeuw en regen in de intro's. In de game bestaat al een effectensysteem op canvas |
| Sprites renderen | **Goed** | Getest: 4 richtingen x 8 frames van 64 px in 23 s |
| GLB-export | **Goed** | Getest: held 414 KB met skelet en 2 animaties. Terug ingelezen: skelet, gewichten en animaties compleet |
| Mobiele optimalisatie | **Deels bewezen** | Gebied van 6,1 MB naar 0,65 MB met Draco. Snelheid alleen op een laptop gemeten |
| Browserautomatisering | **Zeer goed** | Getest: bot speelde zelfstandig een gevecht uit in 19 s, 26 ringen, geen fouten |
| Audio | **Technisch mogelijk, kwaliteit onbekend** | Muziekschets van 11,4 s uit code, als MP3 en OGG. **Ik kan geluid niet beluisteren**, dus een mens moet dit beoordelen |
| Visuele kwaliteitscontrole | **Goed** voor techniek, beperkt voor smaak | Getest: flikker- en loopcontrole over 120 frames, screenshots op drie formaten, controle op lege beelden |

![Live in de browser](docs/audit/realtime_webgl.webp)

*Geen render, maar het testbos live in de browser via WebGL, met schaduw.*

### Snelheidsmeting van het testbos

735.000 driehoeken in 12 tekenopdrachten, gemeten op de Intel-chip van deze laptop, op 780 x 1688:

| Situatie | Tijd per frame |
|---|---|
| Met schaduw die elk frame opnieuw wordt berekend | 4 tot 15 ms, verschilt per meting |
| Met schaduw die één keer wordt berekend | 2 tot 8 ms |

Voor 60 beelden per seconde is 16,7 ms beschikbaar. Een telefoon heeft een andere chip en wordt warm, dus dit voorspelt geen telefoonprestaties. Het toont wel dat de scène ruim te optimaliseren is: het streefbudget in hoofdstuk 8 gaat uit van een derde van dit aantal driehoeken.

![Held als sprites](docs/audit/held_spritesheet_3x.png)

## 6. De huidige game

![Schermen van de huidige game](docs/audit/game_overzicht.webp)

*Van links naar rechts: reis, wild, sluipen, gevecht, winst. Uiterst rechts het 3D-proefgebied.*

De game is klein, maar compleet: 33 creatures in 11 driestapsfamilies, 11 types, 6 gebieden, 31 vaste gevechten, een eindeloze arena, evoluties met voorwaarden, glanzende varianten, sterren en een verhaal met einde. Er is alleen geen vrij rondlopen en geen hoofdpersoon.

### Herbruikbaar

| Onderdeel | Oordeel |
|---|---|
| Creature-, type-, gebieds- en baasgegevens | **Direct herbruikbaar** als databestanden |
| Vechtsysteem met ringen, pareren, pantser, combo's en RAMP | **Regels behouden**, weergave opnieuw bouwen. Dit is het unieke hart van de game |
| Typekarakters bij het sluipen | **Behouden**. Past direct op creatures die in de wereld rondlopen |
| Evolutievoorwaarden, proeven en sterren | **Direct herbruikbaar** |
| Verhaal en dialogen | **Goede basis**, moet worden uitgebreid |
| Sprites en achtergronden | **Direct herbruikbaar** |
| Baas-intro's | **Direct herbruikbaar** |
| Effectensysteem en gesynthetiseerd geluid | **Bruikbaar** als tijdelijke oplossing |
| Opslag en overzetten van oude saves | **Idee behouden**, uitbreiden voor positie, geheimen en opdrachten |
| Schermopbouw | **Vervangen** |

### Technische aandachtspunten

- Alles staat in één bestand met zeer compacte code (regels tot 1.688 tekens). Spelregels, weergave en timing lopen door elkaar, wat uitbreiden riskant maakt.
- Er zijn geen automatische tests.
- Cloudopslag werkt alleen als de game binnen claude.ai draait. Elders is er alleen lokale opslag, die een browser kan wissen.
- Lettertypen komen van Google Fonts en er is geen offline-ondersteuning.
- In het geteste gevecht duurde één frame ongeveer 0,5 seconde. De oorzaak is niet onderzocht.
- Oceaanvorst en Oerwoudreus zijn alleen via evolutie te krijgen.

### Creatures

![Alle 33 creatures](docs/audit/creatures_33.png)

De stijl is consistent en onderscheidend. Beperkingen voor een vrij verkenbare wereld: alle creatures zijn van opzij getekend, en er zijn alleen frames voor staan en lopen. Spiegelen geeft links en rechts. Aanvallen zijn op te vangen met beweging, vervorming, flits en deeltjes, zoals de game nu al doet.

## 7. Vergelijking van de richtingen

| A: volledig 2D (nu) | B: 2.5D | C: volledig 3D | D: vooraf gerenderd |
|---|---|---|---|
| zie game-overzicht hierboven | ![B](docs/audit/richting_B_25D.webp) | ![C](docs/audit/richting_C_3D.webp) | ![D](docs/audit/richting_D_voorgerenderd.png) |

Scores van 1 (slecht) tot 5 (uitstekend). Dit is een beoordeling op basis van de proeven, geen meting. Bij ontwikkeltijd betekent 5: snelst klaar.

| Criterium | A | B | C | D |
|---|:-:|:-:|:-:|:-:|
| Visuele kwaliteit | 3 | **5** | 3 | 4 |
| Ontwikkeltijd | **4** | 3 | 1 | 3 |
| Haalbaar met onze tools | 3 | **4** | 2 | **4** |
| Mobiele prestaties | **5** | 4 | 3 | **5** |
| Hergebruik van assets | **5** | **5** | 2 | **5** |
| Snel nieuwe content | 3 | **5** | 2 | 3 |
| Onderhoudbaarheid | **4** | **4** | 2 | 3 |
| **Totaal (max. 35)** | 27 | **30** | 15 | 27 |

**A. Volledig 2D.** Licht en veilig. Het knelpunt is de wereld: er zijn geen tegels, gebouwen of karakters van bovenaf. Elk gebied vraagt nieuw, stijlvast pixelwerk van buiten.

**B. 2.5D.** Diepte, schaduw, licht en camerabeweging, terwijl de creatures hun eigen stijl houden. Eén generator kan alle zes gebieden maken. Risico's: prestaties op oudere telefoons, sprites die van opzij blijven kijken, en een blokkerige look die te veel op Minecraft lijkt als we er geen eigen stijl aan geven.

**C. Volledig 3D.** 33 creatures moeten opnieuw worden gemodelleerd, gerigd en geanimeerd. De automatische omzetting overtuigt van voren, zoals in de intro's, maar niet van bovenaf. Eén middelgroot beest kost bovendien 51.000 driehoeken. Dit bedreigt juist het sterkste onderdeel.

**D. Vooraf gerenderd.** Mooi en licht. Nadelen: een vaste camera, botsingen en diepte moeten apart worden bijgehouden, elke wijziging vraagt een nieuwe render, en grote gebieden worden grote afbeeldingen. Wel ideaal voor intro's, verhaalscènes en een wereldkaart.

## 8. Aanbeveling

### Techniek

- **Three.js met TypeScript en Vite.** Alle drie zijn via npm beschikbaar. Er is geen extra programma nodig en de game blijft via een link te spelen en te testen.
- **Blender-scripts maken GLB-bestanden** per gebied. De browser voegt creatures, water, licht en effecten live toe.
- **Spelregels los van de weergave**, zodat gevechten automatisch te testen zijn.
- **Eerst als webapp.** Pas als de game goed voelt, verpakken met Capacitor voor de appstores.

### Creatieve lijn

- **Camera:** schuin van bovenaf, staand beeld, met de speler iets onder het midden.
- **Besturing:** één duim. Slepen om te lopen, tikken om te praten, te sluipen of te vechten.
- **Creatures:** zichtbaar in de wereld, met het gedrag dat nu al per type in het sluipsysteem zit.
- **Gevechten:** op de plek zelf. De camera zakt naar een zijaanzicht, waar de sprites op hun mooist zijn.
- **Bazen:** eigen arena, 3D-intro en één eigen spelregel per baas.
- **Stijl:** fijnere blokken en kleuren uit de bestaande achtergronden, zodat het Morfjes blijft en geen Minecraft-kloon wordt.
- **Hoofdpersoon:** ontwerp uitwerken met ChatGPT, daarna als gerigd 3D-model bouwen en als pixelsprite renderen. Zo past hij bij de creatures en houdt hij in alle richtingen dezelfde vorm.

### Streefbudget voor mobiel

| Onderdeel | Doel |
|---|---|
| Zichtbare driehoeken | maximaal 250.000 |
| Tekenopdrachten | maximaal 60 |
| Schaduw | vooraf gebakken of eenmalig berekend; alleen een simpele schaduw onder bewegende figuren |
| Gebied | maximaal 1 MB als GLB |
| Eerste keer laden | maximaal 5 MB |
| Beeldsnelheid | 60 fps, met een lichte stand op 30 fps |

### Stappenplan

De tijden zijn ruwe schattingen van mijn eigen werktijd, inclusief renderen en testen. Jullie speeltests, feedback en het maken van beelden in ChatGPT komen daar bovenop en bepalen waarschijnlijk de doorlooptijd.

| Fase | Resultaat | Werktijd |
|---|---|---|
| 1. Speelbare proef | Eén klein stuk Fluisterbos: lopen, 3 creatures, sluipen, één gevecht. **Testen op echte telefoons** | 1 tot 2 uur |
| 2. Fluisterbos compleet | Heel gebied, geheimen, opdracht, dorpje, Oude Mospantser als baas | 2 tot 3 uur |
| 3. Overige gebieden | Vijf gebieden met eigen sfeer, creatures, bazen en verhaal | 4 tot 8 uur |
| 4. Afwerking | Finale, balans, geluid, opslag, lichte stand, installeerbare webapp | 2 tot 4 uur |

**Fase 1 is een beslismoment.** Haalt het geen stabiele 30 fps op een gemiddelde telefoon, dan vallen we terug op D: dezelfde Blender-gebieden, maar vooraf gerenderd. Het gebiedsontwerp en de spelregels blijven dan bruikbaar.

### Bijdragen vanuit ChatGPT

| Wat | Specificatie |
|---|---|
| Hoofdpersoon | Voor-, zij- en achteraanzicht op één vel, neutrale houding, effen achtergrond |
| Bewoners | 4 tot 6 karakters in dezelfde opzet |
| Sfeerbeelden | Eén per gebied, schuin van bovenaf, staand, kleuren uit `bg/` |
| Iconen en logo | PNG met echte transparantie |
| Extra creature-poses | Aanval en geraakt. Eerst met één creature proberen, want gelijke vorm en pixelgrootte houden is lastig |

## 9. Te beslissen

1. Akkoord met richting B, met D als terugvaloptie?
2. Hoofdpersoon als pixelsprite uit een 3D-model (advies) of volledig 3D in beeld?
3. Welke telefoons moeten het minimaal goed doen? Eén oudere Android en één iPhone om op te testen zou ideaal zijn.
4. Blijft de repository openbaar?
5. Wie beoordeelt muziek en geluid, of leveren jullie die zelf aan?

## 10. Bestanden en herhalen

| Bestand | Doel |
|---|---|
| `blender/baas_intro.py` | Baas-intro's renderen |
| `blender/morfje3d.py` | Eerste scène van Asmuil opnieuw bouwen |
| `blender/proef/gebied.py` | Proefgebied: `beeld`, `sprites`, `glb` of `bake` |
| `blender/proef/audio.py` | Muziekschets, resultaat in `docs/audit/proef_audio.mp3` |
| `tools/speelbot.mjs` | Speelt de game, maakt screenshots en meet snelheid |
| `tools/webgl_proef.html` | Snelheidsproef in WebGL |

`.blend`-bestanden staan in Git LFS. Voer na het klonen eenmalig `git lfs install` uit. Lokale renders in `render/` worden genegeerd.
