import librosa, numpy as np, json
def segs(f):
    y,sr=librosa.load(f,sr=44100); iv=librosa.effects.split(y,top_db=38)
    m=[]
    for a,b in iv:
        if m and a/sr-m[-1][1]<0.45: m[-1][1]=b/sr
        else: m.append([a/sr,b/sr])
    return [s for s in m if s[1]-s[0]>0.25]
for f in 'gshn': print(f,[(round(a,2),round(b,2)) for a,b in segs(f+'.wav')])
