# Voz de los Shorts «Bulo a bulo»: Piper es_ES-sharvard-medium, hablante 1. Lee S/guion.json {"frases": [...]}
import subprocess, json, wave, os
S = os.environ['S']
from piper import PiperVoice
from piper.config import SynthesisConfig
L = json.load(open(f'{S}/guion.json', encoding='utf-8'))['frases']
v = PiperVoice.load(os.environ.get('VOZ', os.path.expanduser('~/voz/es_ES-sharvard-medium.onnx')))
HABLANTE = int(os.environ.get('HABLANTE', '1'))   # 0 = hombre grave · 1 = la voz de siempre
RITMO = float(os.environ.get('RITMO', '165'))     # palabras por minuto (Jose Miguel, 07/12/2026: 165)
# Velocidad base medida a length_scale 1.0: hablante 0 ≈ 214 p/min, hablante 1 ≈ 211 p/min
BASE = {0: 214, 1: 211}.get(HABLANTE, 211)
cfg = SynthesisConfig(speaker_id=HABLANTE, length_scale=round(BASE / RITMO, 3), noise_scale=0.5, noise_w_scale=0.333)
dur = []
for i, t in enumerate(L):
    fn = f'{S}/l{i}.wav'
    with wave.open(fn, 'wb') as w:
        v.synthesize_wav(t, w, syn_config=cfg)
    dur.append(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fn])))
json.dump(dur, open(f'{S}/dur.json','w'))
print([round(d,1) for d in dur], round(sum(dur),1))
