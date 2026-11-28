import sys, json, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
import os
M=os.path.expanduser('~/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8')
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{M}/encoder.int8.onnx',decoder=f'{M}/decoder.int8.onnx',joiner=f'{M}/joiner.int8.onnx',tokens=f'{M}/tokens.txt',num_threads=2,model_type='nemo_transducer')
s,sr=sf.read(sys.argv[1]); s=s.mean(1) if s.ndim>1 else s
s=resample_poly(s,16000,sr).astype(np.float32); words=[]
CH=20
for i in range(0,len(s),16000*CH):
    st=rec.create_stream(); st.accept_waveform(16000,s[i:i+16000*CH]); rec.decode_stream(st)
    r=st.result; off=i/16000
    for tok,t in zip(r.tokens,r.timestamps): words.append((tok,round(t+off,2)))
json.dump(words,open(sys.argv[2],'w'))
txt=''; 
for tok,t in words:
    if tok.startswith(' ') or not txt: txt+=f' [{t}]'+tok
    else: txt+=tok
print(txt)
