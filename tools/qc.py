#!/usr/bin/env python3
"""qc.py VIDEO [--profile short|reel|duo|long] [--script TEXT_FILE]
Автопроверка перед публикацией. Код выхода 0 = ОК, 1 = критическая ошибка (публикацию остановить), 2 = предупреждения.
Проверяет: кодек/разрешение/fps, длительность, громкость (−14 LUFS ±1.5, пик ≤ −1 dBTP), наличие звука,
чёрные кадры >0.5 с, застывшую картинку >3 с (кроме последних 2 с), обрыв звука в конце, сверку речи с текстом (Whisper, если есть --script)."""
import json,subprocess,sys,re,os
P={'short':dict(w=1080,h=1920,max=60),'reel':dict(w=1080,h=None,max=90),'duo':dict(w=1080,h=1350,max=90),'long':dict(w=1920,h=1080,max=3600)}
a=sys.argv[1:]; f=a[0]; prof=a[a.index('--profile')+1] if '--profile' in a else 'short'; spec=P[prof]
crit=[];warn=[];info={}
pr=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout or '{}')
vs=[s for s in pr.get('streams',[]) if s['codec_type']=='video']; au=[s for s in pr.get('streams',[]) if s['codec_type']=='audio']
if not vs: crit.append('нет видеопотока')
else:
    v=vs[0]; info.update(codec=v['codec_name'],w=v['width'],h=v['height'],fps=v.get('avg_frame_rate'))
    if v['codec_name']!='h264': warn.append(f"кодек {v['codec_name']} (ожидался h264)")
    if v['width']!=spec['w'] or (spec['h'] and v['height']!=spec['h']): crit.append(f"разрешение {v['width']}x{v['height']}, нужно {spec['w']}x{spec['h'] or '*'}")
    if v.get('pix_fmt')!='yuv420p': warn.append(f"pix_fmt {v.get('pix_fmt')}")
dur=float(pr.get('format',{}).get('duration',0)); info['dur']=round(dur,2)
if dur>spec['max']: crit.append(f"длительность {dur:.1f} с > {spec['max']} с")
if dur<5: crit.append('слишком короткое')
if not au: crit.append('нет звука')
else:
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]); TP=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1]); info.update(lufs=I,tp=TP)
    if abs(I+14)>3: crit.append(f'громкость {I} LUFS (нужно −14)')
    elif abs(I+14)>1.5: warn.append(f'громкость {I} LUFS')
    if TP>-0.5: crit.append(f'пик {TP} dBTP (клиппинг)')
    elif TP>-1.0: warn.append(f'пик {TP} dBTP')
    tail=subprocess.run(['ffmpeg','-hide_banner','-sseof','-0.15','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    m=re.findall(r'mean_volume:\s+(-?[\d.]+)',tail)
    if m and float(m[-1])>-20: warn.append(f'громкий звук в последних 0.15 с ({m[-1]} dB) — возможен обрыв')
bd=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','blackdetect=d=0.5:pix_th=0.08','-an','-f','null','-'],capture_output=True,text=True).stderr
bl=re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',bd)
if bl: crit.append('чёрные кадры: '+', '.join(f'{float(s):.1f}–{float(e):.1f} с' for s,e in bl[:3]))
fd=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','freezedetect=n=0.0008:d=3','-an','-f','null','-'],capture_output=True,text=True).stderr
fz=[float(x) for x in re.findall(r'freeze_start: ([\d.]+)',fd)]; fz=[x for x in fz if x<dur-5]
if fz: warn.append('застывшая картинка >3 с с: '+', '.join(f'{x:.1f}' for x in fz[:3]))
if '--script' in a and au:
    try:
        import numpy as np,difflib
        from faster_whisper import WhisperModel
        txt=open(a[a.index('--script')+1]).read()
        pcm=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
        lang='ru' if re.search('[а-яА-Я]',txt) else 'en'
        segs,_=WhisperModel('small',device='cpu',compute_type='int8').transcribe(np.frombuffer(pcm,np.float32),language=lang)
        norm=lambda s:re.sub(r'[^\w ]','',s.lower()).split()
        acc=difflib.SequenceMatcher(None,norm(txt),norm(' '.join(s.text for s in segs))).ratio(); info['speech_match']=round(acc,3)
        if acc<0.75: crit.append(f'речь не совпадает с текстом ({acc:.0%})')
        elif acc<0.88: warn.append(f'речь совпадает с текстом на {acc:.0%}')
    except Exception as ex: warn.append(f'Whisper не запустился: {ex}')
res={'file':os.path.basename(f),'profile':prof,'info':info,'critical':crit,'warnings':warn,'verdict':'FAIL' if crit else ('WARN' if warn else 'OK')}
print(json.dumps(res,ensure_ascii=False,indent=1)); sys.exit(1 if crit else (2 if warn else 0))
