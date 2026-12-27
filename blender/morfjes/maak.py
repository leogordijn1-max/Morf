"""Draait binnen Blender; wordt aangeroepen door fabriek.py. -- <meet|snel|proef|vol|gifs> <id> [animatie,animatie]"""
import sys, os, importlib, time, json
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import werkplaats as w
A = sys.argv[sys.argv.index('--')+1:]; modus, id = A[:2]; t = [time.time()]; T = {}
def klok(n): T[n] = round(time.time()-t[0], 1); t[0] = time.time()
goed = True
if modus == 'meet': w.meet(id)
else:
    spec = importlib.import_module(id)
    if modus == 'snel': w.snel(spec, klok)
    elif modus == 'proef': w.proef(spec, A[2].split(',') if len(A) > 2 else list(w.ALLE), klok)
    elif modus == 'vol': goed = w.vol(spec, klok)
    elif modus == 'gifs': w.gifs(spec)
print('TIJDEN', json.dumps(T)); sys.stdout.flush(); os._exit(0 if goed else 3)
