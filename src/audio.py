"""Original synthesized score and speech. espeak-ng fallback, not Kokoro."""
import json
import math
from pathlib import Path
import subprocess
import tempfile
import wave
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'; OUT.mkdir(exist_ok=True)
SR=48000; N=60*SR

def main():
    t=np.arange(N,dtype=np.float32)/SR
    music=np.zeros(N,dtype=np.float32)
    rng=np.random.default_rng(4027)
    # D minor, rhythmic 96 BPM; additive original synthesizer, no sampled commercial audio.
    for a,b,root,level in [(0,11.875,73.42,.035),(11.875,21.875,73.42,.075),(21.875,31.875,73.42,.035),(31.875,41.875,87.31,.065),(41.875,51.25,73.42,.09),(51.65,60,73.42,.035)]:
        p=(t>=a)&(t<b)
        x=t[p]-a
        pad=np.sin(2*np.pi*root*x)+.34*np.sin(2*np.pi*root*1.5*x)+.12*np.sin(2*np.pi*root*2*x)
        beat=np.maximum(0,1-np.mod(x/.625,1)*12)**3
        kick=np.sin(2*np.pi*(48*x+18*(1-np.mod(x/.625,1))))*beat
        music[p]+=level*(pad*.5+kick*.8)
    for hit in [3.1,9.4,11.875,21.875,31.875,41.875,46.8,51.65]:
        start=int(hit*SR); length=min(int(.75*SR),N-start)
        x=np.arange(length,dtype=np.float32)/SR
        music[start:start+length]+=.115*np.exp(-x*8)*(np.sin(2*np.pi*(45*x+70*x*x))+rng.standard_normal(length).astype('float32')*.13)
    voice=np.zeros(N,dtype=np.float32)
    board=json.loads((ROOT/'storyboard.json').read_text())
    for i,cue in enumerate(board['voice']):
        path=OUT/f'voice-{i}.wav'
        subprocess.run(['espeak-ng','-v','en-us+m3','-s','132','-p','32','-w',str(path),cue['text']],check=True)
        with wave.open(str(path)) as f:
            samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float32')/32768
            old=f.getframerate()
        samples=np.interp(np.arange(math.ceil(len(samples)*SR/old))*old/SR,np.arange(len(samples)),samples).astype('float32')
        start=round(cue['start']*SR); length=min(len(samples),N-start)
        voice[start:start+length]+=.45*samples[:length]
        # Broad duck beneath narration and decay; speech start timestamps remain unchanged.
        low=max(0,start-int(.12*SR)); high=min(N,start+length+int(.25*SR)); music[low:high]*=.42
    audio=np.clip(music+voice,-.9,.9)
    audio[int(51.25*SR):int(51.65*SR)]=0
    fade=int(.8*SR); audio[-fade:]*=np.linspace(1,0,fade,dtype='float32')
    # stereo; real WAV, no premade music or unlicensed samples.
    stereo=np.repeat(audio[:,None],2,axis=1)
    with wave.open(str(OUT/'sound.wav'),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR)
        f.writeframes((stereo*32767).astype('<i2').tobytes())
    print('generated original score and espeak-ng narration (Kokoro not used)')

if __name__=='__main__': main()
