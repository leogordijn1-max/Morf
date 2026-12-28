# Morfjes: het Fluisterbos (fase 1)

Een 3D-bos met pixel-art creatures. De oude game blijft gewoon speelbaar in de hoofdmap (`../index.html`) en heeft een eigen opslag.

## Starten

Eenmalig, met [Node.js](https://nodejs.org) 24 of nieuwer:

```powershell
cd game
npm install
```

Op de computer: `npm run dev`, open daarna het adres dat verschijnt.

## Op je telefoon

1. Zet telefoon en computer op dezelfde wifi.
2. Start `npm run telefoon`.
3. Open op je telefoon het adres achter **Network**, bijvoorbeeld `http://192.168.1.20:5173`.
4. Vraagt Windows om toegang voor Node.js? Kies **Privénetwerken**.

Werkt het adres niet, dan zit de telefoon vaak op een gastnetwerk of staat er een VPN aan.

## Besturen

| | Telefoon | Computer |
|---|---|---|
| Lopen | Duim neerzetten en slepen | WASD of pijltjes |
| Praten, openen | Gele knop | Gele knop, spatie of E |
| Ring | Tikken | Klikken of spatie |
| Meetgegevens | Team, Meetgegevens | F3 of `?debug` in de link |

Het spel kiest zelf een beeldkwaliteit en gaat een stap terug als het hapert. Zelf kiezen kan bij Team, knop **Beeld**: laag (30 beelden per seconde, voor oude telefoons), midden of hoog. Om te testen: `?kwaliteit=laag`, `midden` of `hoog` in de link.

## Opbouw

| Map | Wat |
|---|---|
| `src/logica/` | Spelregels zonder beeld: gevecht, gedrag, team, opdracht, botsing. Hier horen de tests bij |
| `src/beeld/` | Three.js: wereld, figuren, sfeer, camera, effecten, gevechtstoneel |
| `src/ui/` | Knoppen, teksten en schermen |
| `src/data/` | Creatures en sprite-vellen. Hier vervang je plaatjes |
| `src/spel.ts` | Knoopt alles aan elkaar |
| `src/invoer.ts`, `geluid.ts`, `opslag.ts`, `debug.ts` | Besturing, geluid, bewaren, meten |
| `src/data/plekken.ts` | Sfeer per plek: licht, kleuren, mist, deeltjes en camera |
| `public/wereld/` | Gemaakt door Blender, niet met de hand aanpassen |

## Testen

- `npm test`: regels, balans en botsing.
- `node tools/kijkpunten.mjs http://127.0.0.1:5202/ uitmap alles hoog`: foto's en meetcijfers vanaf vijftien vaste plekken.
- `node tools/bosbot.mjs uitmap drupsel 390 844` (vanuit de hoofdmap, met `npm run dev` aan): speelt het hele avontuur uit in Chrome.
- `node tools/verhaaltest.mjs uitmap 360 800`: controleert in Chrome de vaste baas, het groeilicht (ook met oude opslag) en of alle gevechtsteksten passen.
- `node tools/gevechtsmeting.mjs`: speelt duizenden gevechten zonder beeld en toont de winstkansen per starter.

De sterkte van de ruïnewachter en de baas staat vast in `src/logica/verhaal.ts`. Alleen wilde gevechten bewegen mee met hoe goed het gaat.

## Het bos opnieuw maken

`blender -b --factory-startup -P blender/fluisterbos/wereld.py -- alles` vanuit de hoofdmap. `snel` slaat het bakken van het licht over en gebruikt het bestaande `licht.png`; draai `alles` als er bomen of gebouwen zijn verplaatst.

De hoofdpersoon opnieuw renderen: `blender -b --factory-startup -P blender/held/held.py`. Het gerigde model staat in `blender/scenes/held.blend`.

Een Morfje maken of opnieuw renderen: zie [blender/morfjes/README.md](../blender/morfjes/README.md). De game leest `src/data/vellen.json`; Morfjes die daar niet in staan gebruiken `px/<id>.png`. Met `?origineel` in de link speel je helemaal met de oude sprites, om te vergelijken.
