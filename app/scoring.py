import statistics

def evaluate_telemetry(t):
 typed=int(t.get('typed_chars',0)); ime=int(t.get('ime_chars',0)); pasted=int(t.get('pasted_chars',0)); manual=typed+ime; total=max(1,manual+pasted)
 small=int(t.get('small_pastes',0)); large=int(t.get('large_pastes',0)); critical=int(t.get('critical_pastes',0))
 original=max(0,min(35,round(35*manual/total - large*3-critical*8 + small*0.1)))
 intervals=[x for x in t.get('intervals',[]) if x>0]
 cv=(statistics.pstdev(intervals)/statistics.mean(intervals)) if len(intervals)>1 and statistics.mean(intervals) else 0
 pauses=int(t.get('short_pauses',0))+int(t.get('medium_pauses',0))+int(t.get('long_pauses',0))
 rhythm=14 if cv>=.25 else (5 if cv<.12 and len(intervals)>=20 else 10)
 if pauses>=2: rhythm+=4
 if ime and not intervals: rhythm=18
 rhythm=min(20,rhythm)
 corrections=min(11,int(t.get('backspaces',0))+int(t.get('deletes',0))+int(t.get('local_edits',0)))
 revision=min(25,corrections+min(8,int(t.get('cursor_returns',0))*2)+min(6,int(t.get('major_deletes',0))*3))
 active=max(1,float(t.get('active_seconds',0))); cpm=manual/(active/60)
 time=10 if 20<=cpm<=600 else (7 if cpm<20 else 4)
 if ime and cpm<20: time=8
 burst=int(t.get('burst_anomalies',0)); mono=bool(t.get('is_monotonic_bot',False))
 integrity=max(0,10-burst*4-(5 if mono else 0))
 score=min(100,max(0,original+rhythm+revision+time+integrity))
 if mono and int(t.get('backspaces',0))+int(t.get('deletes',0))<=1: score=min(score,39)
 verdict='VERIFIED_HUMAN' if score>=80 else ('HYBRID_PROCESS' if score>=45 else 'HIGH_ANOMALY')
 label={'VERIFIED_HUMAN':'Высокое доверие','HYBRID_PROCESS':'Смешанный процесс','HIGH_ANOMALY':'Высокая аномальность'}[verdict]
 flags=[]
 if ime: flags.append({'level':'positive','text':'CJK IME-сессии учтены как ручной ввод'})
 if small: flags.append({'level':'info','text':f'Малых вставок: {small}'})
 if large or critical: flags.append({'level':'warning','text':'Крупные вставки снизили долю ручного ввода'})
 if burst or mono: flags.append({'level':'danger','text':'Обнаружены признаки автоматизированного ввода'})
 breakdown=[('Доля ручного ввода',original,35,'Ручные символы и вставки'),('Ритм и паузы',rhythm,20,f'CV={cv:.2f}, пауз: {pauses}'),('Редакционная активность',revision,25,'Исправления, возвраты и удаления'),('Скорость и время',time,10,f'{cpm:.0f} зн/мин'),('Целостность и анти-бот',integrity,10,'Всплески и монотонность')]
 return {'total_score':score,'verdict_code':verdict,'verdict_label':label,'breakdown':[{'name':n,'score':s,'max':m,'explanation':e} for n,s,m,e in breakdown],'flags':flags,'metrics':{'manual_chars':manual,'pasted_chars':pasted,'cpm':round(cpm,1),'cv':round(cv,3),'pauses':pauses,'ime_sessions':int(t.get('ime_sessions',0))}}
