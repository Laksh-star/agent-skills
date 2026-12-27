#!/bin/bash
# fonts (Kalam, Dhurjati: SIL Open Font Licence), Python libraries, the stand-in narrator (Kokoro, Apache 2.0) and the recogniser (Whisper, MIT)
# usage: bash setup.sh            everything
#        bash setup.sh nomodels   drawing and sound only
set -e
pip install --break-system-packages -q pyvips pyvips-binary opencv-python-headless numpy scipy soundfile fonttools brotli sherpa-onnx
D=${MEMORY_FILM_MODELS:-$HOME/.memory-film}; mkdir -p "$D/f" ~/.fonts; cd "$D/f"
for p in kalam dhurjati; do [ -d $p ] || { u=$(curl -sSfL https://registry.npmjs.org/@fontsource/$p/latest | python3 -c "import json,sys;print(json.load(sys.stdin)['dist']['tarball'])"); mkdir $p; curl -sSfL "$u" | tar xz -C $p; }; done
python3 - <<'P'
import glob, os
from fontTools.ttLib import TTFont
for pat, name in (('kalam/package/files/kalam-latin-400-normal.woff2', 'KalamLat'), ('kalam/package/files/kalam-latin-700-normal.woff2', 'KalamLatB'), ('kalam/package/files/kalam-devanagari-700-normal.woff2', 'KalamDevB'), ('dhurjati/package/files/dhurjati-telugu-400-normal.woff2', 'DhurjatiT')):
    f = TTFont(glob.glob(pat)[0]); f.flavor = None
    for r in f['name'].names:
        if r.nameID in (1, 4, 16): r.string = name
        if r.nameID == 6: r.string = name
        if r.nameID in (2, 17): r.string = 'Regular'
    f['OS/2'].usWeightClass = 400; f['OS/2'].fsSelection = 64; f['head'].macStyle = 0; f.save(os.path.expanduser(f'~/.fonts/mf_{name}.ttf'))
P
fc-cache -f >/dev/null 2>&1 || true
if [ "$1" != nomodels ]; then
  cd "$D"; R=https://github.com/k2-fsa/sherpa-onnx/releases/download
  [ -d kokoro-int8-multi-lang-v1_0 ] || curl -sSfL $R/tts-models/kokoro-int8-multi-lang-v1_0.tar.bz2 | tar xj
  ls -d sherpa-onnx-whisper-* >/dev/null 2>&1 || curl -sSfL $R/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 | tar xj
fi
echo ready
