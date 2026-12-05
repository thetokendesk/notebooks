import functools,threading,json
import comfy_kitchen as ck
from aiohttp import web
from server import PromptServer
COUNTS={};LOCK=threading.Lock()
def wrap(name,fn):
 @functools.wraps(fn)
 def call(*a,**kw):
  with LOCK:
   c=COUNTS.setdefault(name,{'calls':0,'success':0,'errors':0,'coarse_gate_calls':0})
   c['calls']+=1
   if kw.get('coarse_gate') is not None:c['coarse_gate_calls']+=1
  try:
   r=fn(*a,**kw)
   with LOCK:c['success']+=1
   return r
  except Exception:
   with LOCK:c['errors']+=1
   raise
 return call
PATCHED=[]
for name in ['int8_attention','int8_attention_from_prequantized','sol_attn','sol_attn_chunked']:
 fn=getattr(ck,name,None)
 if callable(fn):setattr(ck,name,wrap(name,fn));PATCHED.append(name)
@PromptServer.instance.routes.get('/h3_trial_audit')
async def audit(request):
 with LOCK:data=json.loads(json.dumps(COUNTS))
 return web.json_response({'patched':PATCHED,'counts':data,'note':'Kernel-entry counters; errors remain errors, not silent relabeling.'})
@PromptServer.instance.routes.post('/h3_trial_audit/reset')
async def reset(request):
 with LOCK:COUNTS.clear()
 return web.json_response({'reset':True})
NODE_CLASS_MAPPINGS={}
