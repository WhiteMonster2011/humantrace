from .scoring import evaluate_telemetry

def scenario(name):
 if name=='human': t={'typed_chars':900,'pasted_chars':30,'small_pastes':1,'intervals':[120,300,450,180,800,250,600]*8,'short_pauses':3,'medium_pauses':2,'backspaces':8,'local_edits':5,'cursor_returns':2,'major_deletes':1,'active_seconds':500}
 elif name=='cjk': t={'typed_chars':100,'ime_chars':800,'ime_sessions':20,'intervals':[],'short_pauses':3,'medium_pauses':2,'backspaces':6,'local_edits':4,'cursor_returns':2,'major_deletes':1,'active_seconds':600}
 elif name=='hybrid': t={'typed_chars':450,'pasted_chars':150,'large_pastes':2,'intervals':[150,200,180,190]*10,'short_pauses':2,'medium_pauses':1,'backspaces':6,'local_edits':4,'active_seconds':240}
 elif name=='anomaly': t={'typed_chars':100,'pasted_chars':900,'critical_pastes':2,'intervals':[20]*20,'burst_anomalies':2,'active_seconds':15}
 else: t={'typed_chars':400,'intervals':[110]*30,'is_monotonic_bot':True,'active_seconds':80}
 t['snapshots']=[{'text':'demo','event':'input','ts':i} for i in range(3)]; t['timeline']=[]
 return t,evaluate_telemetry(t)
