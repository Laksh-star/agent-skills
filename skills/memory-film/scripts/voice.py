"""The narrator. The person's own recording is always best; this is the stand-in, and the ear that checks both.

    python3 voice.py say 'The line.' v/1.wav [voice] [speed]          Kokoro (Apache 2.0), English only. Voices: 33 34 men with a Hindi accent, 31 32 women with one, 24-27 British men, 20-23 British women, 11-18 American men
    python3 voice.py pauses v/1.wav                                  every pause, and the words before and after it: use these times for captions and cuts
    python3 voice.py hear film.mp4                                   checks each spoken line of timeline.json in the finished film"""
import sys, os, json, re, subprocess, difflib, numpy as np, soundfile as sf
M = os.environ.get('MEMORY_FILM_MODELS', os.path.expanduser('~/.memory-film')); _r = None
K = M+'/kokoro-int8-multi-lang-v1_0'
def say(text, out, voice=33, speed=.88):
    """English only. Words the dictionary lacks are listed: respell them in the text, or add a line 'word sounds' to words.txt (copy the sounds of a similar word)"""
    import sherpa_onnx as so
    if not hasattr(say, 't'):
        lex = open(K+'/lexicon-gb-en.txt').read(); extra = ''.join(open(f).read().rstrip()+'\n' for f in(os.path.dirname(os.path.abspath(__file__))+'/words.txt', 'words.txt') if os.path.exists(f)); open('/tmp/_lex.txt', 'w').write(extra+lex); say.known = {l.split(' ', 1)[0] for l in (extra+lex).split('\n')}
        say.t = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(lexicon='/tmp/_lex.txt', dict_dir=K+'/dict', model=K+'/model.int8.onnx', voices=K+'/voices.bin', tokens=K+'/tokens.txt', data_dir=K+'/espeak-ng-data'), num_threads=2)))
    miss = [w for w in re.findall(r"[a-z']+", text.lower().replace('’', "'")) if w not in say.known]
    if miss: print('   not in the dictionary, will be skipped or spelled out:', miss)
    a = say.t.generate(text, sid=voice, speed=speed); x = np.array(a.samples)
    if len(x) == 0: raise SystemExit('the narrator made no sound for: '+text)
    k = np.where(np.abs(x) > .012*np.abs(x).max())[0]; x = x[max(0, k[0]-int(.03*a.sample_rate)):k[-1]+int(.08*a.sample_rate)]
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True); sf.write(out, x, a.sample_rate); return len(x)/a.sample_rate
def hear(x, sr, lang='en'):
    """speech to text; x mono. None if the recogniser is not installed"""
    global _r; import glob; from scipy.signal import resample_poly
    if _r is None:
        e = sorted(glob.glob(M+'/sherpa-onnx-whisper-*/*-encoder.int8.onnx'))
        if not e: return None
        import sherpa_onnx as so; b = e[0].replace('-encoder.int8.onnx', ''); _r = so.OfflineRecognizer.from_whisper(encoder=e[0], decoder=b+'-decoder.int8.onnx', tokens=b+'-tokens.txt', language=lang, num_threads=2)
    g = np.gcd(16000, sr); y = resample_poly(x, 16000//g, sr//g); y = np.concatenate([np.zeros(8000), y/max(1e-6, np.abs(y).max())*.7, np.zeros(24000)]).astype('float32'); s = _r.create_stream(); s.accept_waveform(16000, y); _r.decode_stream(s); return s.result.text.strip()
def pauses(path, db=-33, least=.08):
    x, sr = sf.read(path); x = x if x.ndim == 1 else x.mean(1); h = int(.02*sr); p = np.abs(x).max(); q = [20*np.log10(np.sqrt((x[i:i+h]**2).mean())/p+1e-6) < db for i in range(0, len(x)-h, h)]; O = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if (j-i)*.02 >= least and .3 < i*.02 and j*.02 < len(x)/sr-.25: O.append((round(i*.02, 2), round(j*.02, 2)))
        i = max(j, i+1)
    return O, x, sr
NUM = dict(zip('0 1 2 3 4 5 6 7 8 9 10 11 12'.split(), 'zero one two three four five six seven eight nine ten eleven twelve'.split()))
def norm(s): return [NUM.get(w, w) for w in norm_(s)]
def norm_(s): return re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ').replace('’', '')).split()
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['say']: print(round(say(a[1], a[2], int(a[3]) if len(a) > 3 else 33, float(a[4]) if len(a) > 4 else .88), 2), 'seconds')
    elif a[:1] == ['pauses']:
        for f in a[1:]:
            O, x, sr = pauses(f); print(f, round(len(x)/sr, 2), 's')
            for b, c in O: m = int((b+c)/2*sr); print(f'   silent {b}-{c}:', hear(x[:m], sr), ' || ', hear(x[m:], sr))
    elif a[:1] == ['hear']:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a[1], '-ac', '1', '-ar', '16000', '/tmp/_h.wav'], check=True); x, sr = sf.read('/tmp/_h.wav'); bad = 0
        for l in json.load(open('timeline.json'))['lines']:
            if not l['wav']: continue
            g = hear(x[max(0, int((l['t']-.12)*sr)):int((l['t']+l['dur']+.12)*sr)], sr); r = difflib.SequenceMatcher(None, norm(l['text']), norm(g or '')).ratio(); bad += r < .8; print('ok ' if r >= .8 else '?? ', l['text'], '' if r >= .95 else f'   heard: {g}')
        print('all lines clear' if not bad else f'{bad} to listen to')
    else: print(__doc__)
