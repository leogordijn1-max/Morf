# Morf · gameplay na de visuele update

Beoordeeld op b53edeb, uitsluitend de mobiele game in `game/`. Onderstaande observaties komen uit code en een simulatie van de gevechtsregels. Speeltijd, spelplezier en bediening op een telefoon zijn nog niet gemeten.

## Opdracht voor Claude Code

Voer eerst alleen sprint 1 hieronder uit op feature/fase-1-fluisterbos. Houd rekening met wijzigingen sinds de audit. Behoud bestaande saves, de drie starterkeuzes en de visuele stijl. Werk in aparte commits, test, push en lever een korte opname op een smal scherm plus meetresultaten. Laat latere sprints in de planning. Geen herbouw van de 33 modellen.

## Wat de speler nu doet

- Een starter van level 3 volgt de speler. Zeven wilde dieren vertegenwoordigen vier soorten, Eikelpad, Vonkkuiken, Klinklarf en Gifvisje. Slapen, schrikken, nieuwsgierigheid en zwemmen geven al verschillende manieren van benaderen. Houd die verschillen.
- Bij de Fluisterboom begint de zoektocht. De zingende kring vraagt beweging, de berken vragen stilstaan en de ruïne vraagt een gevecht. Dat is een sterk contrast. De aanwijzer naar het dichtstbijzijnde doel en de expliciete oplossingen kunnen de ontdekking kort maken. Houd hulp bereikbaar wanneer de speler vastloopt.
- De ruïne levert Klinklarf op. De omweg naar de kist levert Sterrups op level 5. Na drie lichtjes volgt de Oude Mospantser op level 6 en daarna eindigt de verhaallijn bij de wortelpoort. Spiegelmeer is een aankondiging.
- In het gevecht bestaan al focus, wisselen, elementvoordeel, pantser, parades, oerkracht, zichtbare zetten en een fasewissel. Maak de gevolgen van keuzes leesbaar voordat je meer knoppen toevoegt.

## Waar inspanning en beloning botsen

1. **Extra gevechten kunnen je positie verslechteren.** In `src/spel.ts` verhoogt iedere winst de opgeslagen moeilijkheid met 0,02 of 0,08 tot 1,8. Een nederlaag verlaagt haar 0,12 tot 0,7. In `src/logica/gevecht.ts` verandert dit vijandelijk leven, schade en verdedigingstijd. Een wilde tegenstander van level 4 laat je in `groei` hoogstens naar 5 groeien. Op die grens kan een extra overwinning de baas zwaarder maken zonder extra level.
2. **De eerste grote teamkeuze komt laat.** Nieuwe soorten en lichtjes groeien tot 5. De drie starters evolueren vanaf 6. Pas na de baas volgen twee groeistappen richting 7. Daardoor is de eerste evolutie doorgaans een afscheidscadeau. Wie de evolutie uitstelt en met een achtergebleven reserve speelt heeft na de poort nauwelijks inhaalmogelijkheden.
3. **Vangen levert snel weinig op.** Een perfecte vangst geeft twee exemplaren. Een dubbel verhoogt de stapel en behoudt het hoogste level. Een exemplaar kan bij evolutie achterblijven. De sterbonus bestaat in de formule, zonder duidelijke besteding van dubbelen in deze spelroute. Glans wordt bij het aanmaken van het wilde dier geloot met kans 1/40 en blijft aan dat object gekoppeld. Controleer herhaald vangen en herladen voordat je zeldzaamheid verder uitbouwt.
4. **De 33 vormen zijn geen 33 bosvangsten.** De volgende evoluties vragen levels 14–26 en soms specifieke daden. Het einddoel ‘vang alles’ geeft geen lokale checklist. Een speler kan niet zien wat hier werkelijk haalbaar is.

## Gevechtstest

2.400 gevechten via de echte klasse Gevecht op Node 24. Team van drie gewone Morfjes op level 5, starter voorop, dan Klinklarf en Vonkkuiken. Wisselen alleen bij uitschakeling. 200 vaste seeds per combinatie. Per ring 20% perfect, 60% goed, 20% mis. Mix kiest oerkracht zodra vol, anders element bij voldoende energie, anders tik. Geen focus of slim bewaren. Zelfde verdeling bij beide moeilijkheden, dus sneller wordende ringen zijn niet als extra menselijk nadeel gemodelleerd.

| Starter | Mix bij 1,08 | Mix bij 1,40 |
|---|---:|---:|
| Sintelwelp | 64/200 | 18/200 |
| Parelpup | 32/200 | 0/200 |
| Eikelpad | 52/200 | 5/200 |

Alleen tikken won 0 van 1.200. Bij mix daalde het totaal van 148/600 naar 23/600. De twee standen verschillen vier ruime zeges van 0,08. De test is een gevoeligheidsanalyse, geen schatting van echte winstpercentages. Hij bewijst ook niet dat een specifieke starter te zwak is. Test eerst een andere teamvolgorde, bewust pareren, focus en oerkracht tijdens een pantserbreuk.

## Sprint 1 · maak voorbereiding merkbaar

1. **Eerlijke baas.** Ontkoppel verplichte gevechten van eerder gewonnen wilde gevechten. Gebruik per verhaalgevecht een vaste uitgangswaarde en test die voor alle starters. Behoud desgewenst hulp na herhaalde nederlagen uitsluitend voor dat gevecht, zichtbaar en optioneel. Bestaande hoge opgeslagen waarden mogen de baas niet alsnog versterken. Test met exact dezelfde teams, inputs en nul versus vier extra ruime overwinningen op de groeigrens. Vijandelijk leven, schade en ringduur moeten gelijk zijn.
2. **Eerste evolutie vóór de baas.** Na het tweede unieke licht krijgt de speler éénmalig de keuze om een geschikte startervorm uit de eigen collectie naar minstens level 6 te brengen. Leg uit welke vorm volgt, laat uitstellen toe via Team en bied een keuze bij meerdere geschikte kandidaten. Gebruik de bestaande evolutiedialoog. Bewaak dubbele stapels en voorkom verlies van teamplekken als de doelvorm al bestaat. Bewaar toekenning en ontvangst betrouwbaar over herladen en oude saves heen. Laat de speler de nieuwe vorm uitproberen vóór het inleveren van de lichtjes. Geen verplichte evolutie. Test alle zes volgordes van lichtjes, oud opgeslagen spel bij 2/3 en 3/3, uitstellen en opnieuw openen. Vergelijk ook baasbalans met en zonder evolutie.
3. **Maak de volgende zet begrijpelijk.** Gebruik de bestaande aankondiging en knoppen. Toon bij opladen of RAMP kort hoeveel pantser nog resteert en of wisselen een beurt kost. Na verlies één tip op basis van de gemiste kans, bijvoorbeeld ongebruikte volle oerkracht tijdens een pantserbreuk. Laat een mislukte poging direct opnieuw proberen. Geen extra dialoog tijdens de ring. Test op 360 × 800 en 390 × 844 met lange namen.
4. **Speeltest.** Draai in game npm test en npm run build. Voeg regressietests toe en doorloop het avontuur op laag en midden met alle starters. Rapporteer per poging tijd tot eerste eigen keuze, eerste vangst, evolutie, aantal optionele gevechten, wel of geen pantserbreuk, baaspogingen en einde. Houd bot en menselijke observaties apart. Meet lokaal. Geen externe tracking. Beschrijf wat op een echt toestel is getest en wat openblijft.

## Daarna, in deze volgorde

- **Sprint 2 · ontdekking.** Geef in Team een boslijst met silhouetten voor de vier wilde soorten en een apart geheim voor de kist. Tel gekozen starters en evoluties afzonderlijk. Laat het altaar na de eerste vangst een optioneel spoor tonen. Volg bijvoorbeeld lichtsporen langs de beek naar een bijzondere ontmoeting. Maak de beloning voorspelbaar na het oplossen van de aanwijzing. Gebruik dubbelen voor cosmetische varianten of informatie over leefgebieden. Geen verplichte herhaling voor kracht. Laat een teruggekeerd wild dier opnieuw op glans loten en voorkom een eindeloze gegarandeerde glansbron.
- **Sprint 3 · Spiegelmeer.** Open de poort naar een echt tweede hoofdstuk. Laat stroming de route veranderen, gebruik waterkringen als aanwijzingen en geef de baas een afleesbare getijdenaanval waarop focus of wisselen nuttig is. Geef ook reservesoorten een inhaalroute. Bouw eerst één complete speelbare route met eigen slot en terugkeer naar het bos.
- **Campagne.** Voorstel voor een eindig avontuur met zes gebieden. Fluisterbos leert team en timing, Spiegelmeer routekeuze, Vulkaanflank risico bij het doorzetten, Schemergrot speuren, Hemeltop teamcombinaties en Stormkliffen een finale rond de gevallen ster. Plan per familie vindplek, evolutielevel en haalbare daad. Zorg dat ook level 26 en de bijbehorende daden vóór de finale bereikbaar zijn. Gebruik korte sessies met blijvende voortgang en een duidelijk einddoel. Bepaal de omvang na getimede speeltests van de eerste twee hoofdstukken. Geen wachttimers of kunstmatig opgerekte gevechten.

## Reproduceerbare nulmeting

Plaats dit tijdelijk als `game/src/bosmeting.mjs` op b53edeb en voer uit met Node 24. De uitvoer toont moeilijkheid, starter, strategie, aantal zeges en gemiddelde aanvalsbeurten. Herhaal na de wijziging ook via de echte aanroep vanuit Spel zodat de gekozen moeilijkheid wordt getest.

```js
import {Gevecht} from './logica/gevecht.ts'
import {maakMorf,nieuweVerzameling} from './logica/team.ts'
for(let moeilijkheid of [1.08,1.4])for(let sp of ['kooltje','drupsel','sprietje'])for(let style of ['tik','mix']){
let win=0,turns=0
for(let i=1;i<=200;i++){
let seed=i*1027, n=0,v=nieuweVerzameling(),team=[sp,'klinklarf','vonkkuiken'].map(k=>maakMorf(v,k,5))
let t=new Proxy({kies(g,m){if(++n>100)throw Error('loop');if(m)return {soort:'wissel',naar:g.team.findIndex(x=>x.hp>0)};return {soort:style==='tik'?'tik':g.oer>=100?'oer':g.ik.energie>=2?'el':'tik'}},ring(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;let r=seed/4294967296;return r<.2?'P':r<.8?'G':'M'}},{get:(a,k)=>a[k]??(()=>{})})
let g=new Gevecht(team,{vijand:{sp:'knopbeer',lv:6},baas:true,trap:4,moeilijkheid},t)
win+=await g.speel()==='gewonnen';turns+=g.tel.beurten
}
console.log(moeilijkheid,sp,style,win,turns/200)}

```
