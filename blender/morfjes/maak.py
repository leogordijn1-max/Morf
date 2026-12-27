"""blender -b --factory-startup -P blender/morfjes/maak.py -- <id> [map voor previews] [animatie,animatie]
Met een lijst animaties erachter is het een snelle proef: dan wordt er niets naar de game geschreven."""
import sys, os, importlib
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import werkplaats
A = sys.argv[sys.argv.index('--')+1:]; werkplaats.maak(importlib.import_module(A[0]), A[1] if len(A) > 1 else None, A[2].split(',') if len(A) > 2 else None)
