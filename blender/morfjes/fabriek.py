"""De fabriek: alles rond de werkplaats, met gewone Python en Blender op de achtergrond.

python blender/morfjes/fabriek.py meet <id>...               maten, schaal en kleuren uit het ontwerp
python blender/morfjes/fabriek.py snel <id>...               snelle blik: ontwerp.png en snel.png
python blender/morfjes/fabriek.py proef <id> loop,aanval     alleen deze animaties, alle richtingen (strook_*.png)
python blender/morfjes/fabriek.py vol <id>...                alles renderen wat veranderd is en keuren
python blender/morfjes/fabriek.py samen <id>...              goedgekeurde Morfjes in de game zetten (alleen de hoofdagent)
python blender/morfjes/fabriek.py batch <id>...              vol en daarna samen
python blender/morfjes/fabriek.py stand                      wat is klaar en hoeveel tijd kostte het

Alles staat in .werk/morfjes/<id>/. Hoogstens PLEKKEN Blenders draaien tegelijk op deze pc, ook als meerdere agents bezig zijn."""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8'); HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HIER)); WERK = os.environ.get('MORFJES_WERK') or os.path.join(ROOT, '.werk', 'morfjes'); PLEKKEN = int(os.environ.get('MORFJES_PLEKKEN', 4))
BLENDER = os.environ.get('BLENDER') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
VELLEN = os.path.join(ROOT, 'game', 'src', 'data', 'vellen.json')

class Slot:
    """Een plek die maar door een proces tegelijk bezet kan zijn. Het besturingssysteem geeft hem vrij, ook na een crash."""
    def __init__(s, naam, n=1): s.naam, s.n = naam, n
    def __enter__(s):
        os.makedirs(WERK, exist_ok=True)
        while True:
            for i in range(s.n):
                f = open(os.path.join(WERK, f'{s.naam}{i}.slot'), 'a+b')
                try:
                    f.seek(0)
                    if os.name == 'nt': import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    else: import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    s.f = f; return s
                except OSError: f.close()
            time.sleep(.2)
    def __exit__(s, *a):
        if os.name == 'nt': import msvcrt; s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_UNLCK, 1)
        s.f.close()

def draai(modus, id, *meer):
    map_ = os.path.join(WERK, id); os.makedirs(map_, exist_ok=True); t0 = time.time()
    with Slot('lijf_'+id), Slot('blender', PLEKKEN):       # nooit twee keer hetzelfde Morfje tegelijk
        t1 = time.time(); p = subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.join(HIER, 'maak.py'), '--', modus, id, *meer], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900)
    uit = p.stdout+p.stderr; open(os.path.join(map_, f'log_{modus}.txt'), 'w', encoding='utf-8').write(uit); regels = [r for r in p.stdout.splitlines() if r.strip() and '| Saved' not in r and not r.startswith(('Blender ', 'Fra:', 'Saved:', ' Time:', 'Info:', 'TIJDEN'))]; T = next((json.loads(r[7:]) for r in p.stdout.splitlines() if r.startswith('TIJDEN')), None); goed = p.returncode == 0 and T is not None
    if T is None: regels += ['--- fout ---', *uit.splitlines()[-14:]]
    s = time.time()-t1; open(os.path.join(map_, 'tijden.jsonl'), 'a', encoding='utf-8').write(json.dumps(dict(begin=round(t0), modus=modus, wacht=round(t1-t0, 1), duur=round(s, 1), goed=goed, delen=T))+'\n'); print(f'== {id} {modus}: {s:.0f}s {T or ""}\n'+'\n'.join(regels), flush=True); return goed

def samen(ids):
    """Zet vel, portretje, model en beschrijving in een keer op hun plek. Een Morfje dat is afgekeurd gaat niet mee."""
    ok = True
    with Slot('samen'):
        D = json.load(open(VELLEN, encoding='utf-8')); erbij = []
        for id in ids:
            m = os.path.join(WERK, id); k = json.load(open(os.path.join(m, 'keuring.json'), encoding='utf-8')) if os.path.exists(os.path.join(m, 'keuring.json')) else None
            if not k or k['fouten'] or os.path.getmtime(os.path.join(HIER, id+'.py')) > os.path.getmtime(os.path.join(m, 'keuring.json')): print(f'{id}: niet meegenomen,', 'nog niet gekeurd' if not k else '; '.join(k['fouten']) or 'beschrijving is nieuwer dan de keuring, draai eerst vol'); ok = False; continue
            erbij.append(id)
        for id in erbij:
            m = os.path.join(WERK, id)
            for van, naar in (('vel.png', f'game/public/figuren/{id}.png'), ('prent.png', f'game/public/figuren/{id}_prent.png'), ('model.blend', f'blender/scenes/morfjes/{id}.blend')): n = os.path.join(ROOT, naar); shutil.copyfile(os.path.join(m, van), n+'.tmp'); os.replace(n+'.tmp', n)
            D[id] = json.load(open(os.path.join(m, 'vel.json'), encoding='utf-8'))
        with open(VELLEN+'.tmp', 'w', encoding='utf-8', newline='\n') as f: json.dump(D, f, indent=1, sort_keys=True)
        os.replace(VELLEN+'.tmp', VELLEN); print('in de game:', ', '.join(erbij) or 'niets')
    return ok

def stand():
    for id in sorted(os.listdir(WERK)):
        f = os.path.join(WERK, id, 'tijden.jsonl')
        if not os.path.exists(f): continue
        T = [json.loads(r) for r in open(f, encoding='utf-8')]; k = os.path.join(WERK, id, 'keuring.json'); k = json.load(open(k, encoding='utf-8')) if os.path.exists(k) else None
        print(f"{id:12} {'goed' if k and not k['fouten'] else 'afgekeurd' if k else 'bezig':10} van eerste tot laatste {(T[-1]['begin']+T[-1]['wacht']+T[-1]['duur']-T[0]['begin'])/60:5.1f} min, Blender {sum(t['duur'] for t in T)/60:4.1f} min in {len(T)} keer, wachten op een plek {sum(t['wacht'] for t in T)/60:.1f} min; "+', '.join(f"{sum(t['modus'] == m for t in T)}x {m}" for m in ('snel', 'proef', 'vol')))

def alle(modus, ids):
    with ThreadPoolExecutor(PLEKKEN) as p: return all(list(p.map(lambda i: draai(modus, i), ids)))
if __name__ == '__main__':
    A = sys.argv[1:]
    if not A: sys.exit(__doc__)
    m, ids = A[0], A[1:]
    if m == 'stand': stand()
    elif m == 'proef': sys.exit(not draai('proef', *ids))
    elif m in ('meet', 'snel', 'vol', 'gifs'): sys.exit(not alle(m, ids))
    elif m == 'samen': sys.exit(not samen(ids))
    elif m == 'batch': alle('vol', ids); sys.exit(not samen(ids))
    else: sys.exit(__doc__)
