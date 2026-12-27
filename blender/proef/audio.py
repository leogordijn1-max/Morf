"""Haalbaarheidsproef: muziekschets en effecten puur uit code, gecodeerd met de audiobibliotheek van Blender."""
import sys, os, wave, json, numpy as np, aud
out = sys.argv[-1]; SR = 44100; BPM = 84; beat = 60/BPM; L = int(SR*beat*16); mix = np.zeros((L, 2)); rng = np.random.default_rng(1)
f = lambda n: 440*2**((n-69)/12)
def note(n, t, d, vol, kind, pan=.5):
    k = int(SR*d); x = np.arange(k)/SR; w = 2*np.pi*f(n)*x
    s = {'pad': (np.sin(w)+.5*np.sin(w*1.003)+.25*np.sin(2*w))*np.minimum(1, x/.6)*np.minimum(1, (d-x)/.8), 'harp': (np.sin(w)+.4*np.sin(2*w)*np.exp(-x*6)+.2*np.sin(3*w)*np.exp(-x*9))*np.exp(-x*3.2)*np.minimum(1, x/.004), 'fluit': np.sin(w+.12*np.sin(2*np.pi*5*x)*np.minimum(1, x*2))*np.minimum(1, x/.07)*np.minimum(1, (d-x)/.12)}[kind]*vol
    i = (int(t*beat*SR)+np.arange(k)) % L; np.add.at(mix[:, 0], i, s*(1-pan)); np.add.at(mix[:, 1], i, s*pan)     # rondgewikkeld = naadloze loop
for b, ch in enumerate([(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 67)]):
    for n in ch: note(n, b*4, beat*4.6, .05, 'pad', .35+.1*(n % 4))
    for i in range(8): note(ch[[0, 1, 2, 3, 2, 1, 2, 3][i]]+12, b*4+i*.5, 1.5, .11, 'harp', .3+.05*i)
for t, n, d in [(0, 76, 1.5), (1.5, 74, .5), (2, 72, 2), (4, 69, 1.5), (5.5, 72, .5), (6, 74, 2), (8, 76, 1), (9, 79, 1), (10, 76, 2), (12, 74, 1.5), (13.5, 71, .5), (14, 74, 2)]: note(n, t, d*beat, .09, 'fluit', .55)
D = int(SR*beat*.75); mix += .28*np.roll(mix[:, ::-1], D, 0)+.12*np.roll(mix, 2*D, 0); mix *= .8/np.abs(mix).max()
wav = out+'/_a.wav'; w = wave.open(wav, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
r = dict(duur_s=round(L/SR, 2), naad=float(np.abs(mix[0]-mix[-1]).max()), grootste_stap=float(np.abs(np.diff(mix, axis=0)).max()))
for ext, c, k in (('mp3', aud.CONTAINER_MP3, aud.CODEC_MP3), ('ogg', aud.CONTAINER_OGG, aud.CODEC_VORBIS)):
    p = f'{out}/proef_audio.{ext}'; aud.Sound.file(wav).write(p, SR, aud.CHANNELS_STEREO, aud.FORMAT_S16, c, k, 128000, 4096); r[ext+'_KB'] = os.path.getsize(p)//1024; r[ext+'_terug_s'] = round(aud.Sound.file(p).length/SR, 2)
print('INFO', json.dumps(r))
