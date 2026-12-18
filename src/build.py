"""Builds ../index.html from template.html + appdata.json + fbconfig.json. Run: python3 src/build.py"""
import os
D=os.path.dirname(os.path.abspath(__file__))
r=lambda f:open(os.path.join(D,f),encoding='utf-8').read()
html=r('template.html').replace('__DATA__',r('appdata.json').replace('<','\\u003c')).replace('__FBCONFIG__',r('fbconfig.json').strip())
open(os.path.join(D,'..','index.html'),'w',encoding='utf-8').write(html)
print('built index.html',len(html))
