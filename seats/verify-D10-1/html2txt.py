"""Strip a rule page to text. Run: python3 html2txt.py <file.html>"""
import re,sys,html
t=open(sys.argv[1],encoding='utf8').read()
m=re.search(r'<article.*?</article>',t,re.S); t=m.group(0) if m else t
t=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)
t=re.sub(r'<br\s*/?>|</(p|li|h\d|div|tr)>','\n',t); t=html.unescape(re.sub(r'<[^>]+>','',t))
print(re.sub(r'\n\s*\n+','\n',t))
