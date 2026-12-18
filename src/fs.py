"""Firestore REST helper for the YKS web app.
usage: python3 fs.py list <collection> | get <path> | set <path> <json|@file> | delete <path> | import <file.json>
Reads fbconfig.json (projectId, apiKey) and .space_secret."""
import json,sys,urllib.request,urllib.parse,os
D=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(os.path.join(D,'fbconfig.json')));S=open(os.environ.get('YKS_SECRET_FILE','/home/user/yks-web/.space_secret')).read().strip()
ROOT=f"https://firestore.googleapis.com/v1/projects/{cfg['projectId']}/databases/(default)/documents/spaces/{S}/"
def enc(v):
  if v is None:return {'nullValue':None}
  if isinstance(v,bool):return {'booleanValue':v}
  if isinstance(v,int):return {'integerValue':str(v)}
  if isinstance(v,float):return {'doubleValue':v}
  if isinstance(v,str):return {'stringValue':v}
  if isinstance(v,list):return {'arrayValue':{'values':[enc(x) for x in v]}}
  if isinstance(v,dict):return {'mapValue':{'fields':{k:enc(x) for k,x in v.items()}}}
  raise TypeError(type(v))
def dec(v):
  (t,x),=v.items()
  if t=='integerValue':return int(x)
  if t=='arrayValue':return [dec(y) for y in x.get('values',[])]
  if t=='mapValue':return {k:dec(y) for k,y in x.get('fields',{}).items()}
  if t=='nullValue':return None
  return x
def req(method,path,body=None,q=''):
  u=ROOT+path+'?'+('key='+cfg['apiKey'] if cfg.get('apiKey') else '')+q
  r=urllib.request.Request(u,method=method,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
  with urllib.request.urlopen(r) as f:return json.loads(f.read() or b'{}')
def get(p):
  d=req('GET',p);return {k:dec(v) for k,v in d.get('fields',{}).items()}
def lst(c):
  out={};tok=''
  while True:
    d=req('GET',c,q='&pageSize=300'+('&pageToken='+tok if tok else ''))
    for doc in d.get('documents',[]):out[doc['name'].rsplit('/',1)[1]]={k:dec(v) for k,v in doc.get('fields',{}).items()}
    tok=d.get('nextPageToken')
    if not tok:return out
def put(p,data):return req('PATCH',p,{'fields':{k:enc(v) for k,v in data.items()}})
def delete(p):return req('DELETE',p)
if __name__=='__main__':
  a=sys.argv[1:]
  if a[0]=='list':print(json.dumps(lst(a[1]),ensure_ascii=False,indent=1))
  elif a[0]=='get':print(json.dumps(get(a[1]),ensure_ascii=False,indent=1))
  elif a[0]=='set':
    v=a[2];data=json.load(open(v[1:])) if v.startswith('@') else json.loads(v);put(a[1],data);print('ok')
  elif a[0]=='delete':delete(a[1]);print('ok')
  elif a[0]=='import':
    for p,data in json.load(open(a[1])).items():put(p,data);print('ok',p)
