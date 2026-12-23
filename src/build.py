"""Builds ../index.html from template.html + appdata.json + fbconfig.json. Run: python3 src/build.py"""
import os
D=os.path.dirname(os.path.abspath(__file__))
r=lambda f:open(os.path.join(D,f),encoding='utf-8').read()
import time,json
B=str(int(time.time()))
html=r('template.html').replace('__BUILD__',B).replace('__DATA__',r('appdata.json').replace('<','\\u003c')).replace('__CIKMIS__',r('cikmis/cikmis.json').replace('<','\\u003c')).replace('__FBCONFIG__',r('fbconfig.json').strip())
open(os.path.join(D,'..','index.html'),'w',encoding='utf-8').write(html)
open(os.path.join(D,'..','version.json'),'w').write(json.dumps({'build':B}))
print('built index.html',len(html),B)
