# Voz de los Shorts «Bulo a bulo»: Piper es_ES-sharvard-medium, hablante 1. Lee S/guion.json {"frases": [...]}
import subprocess, json, wave, os
S = os.environ['S']
from piper import PiperVoice
from piper.config import SynthesisConfig
L = json.load(open(f'{S}/guion.json', encoding='utf-8'))['frases']
v = PiperVoice.load(os.environ.get('VOZ', os.path.expanduser('~/voz/es_ES-sharvard-medium.onnx')))
cfg = SynthesisConfig(speaker_id=1, length_scale=1.06, noise_scale=0.5, noise_w_scale=0.333)
dur = []
for i, t in enumerate(L):
    fn = f'{S}/l{i}.wav'
    with wave.open(fn, 'wb') as w:
        v.synthesize_wav(t, w, syn_config=cfg)
    dur.append(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fn])))
json.dump(dur, open(f'{S}/dur.json','w'))
print([round(d,1) for d in dur], round(sum(dur),1))
