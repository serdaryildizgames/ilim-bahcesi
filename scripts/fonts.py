# Derlemede Google Fonts dosyalarını uygulamanın içine indirir (internet olmadan çalışsın, dışarıya istek gitmesin)
import re, urllib.request, os
HTML='www/index.html'
s=open(HTML,encoding='utf-8').read()
m=re.search(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)" rel="stylesheet">',s)
if not m: print('font bağlantısı yok'); raise SystemExit
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
css=urllib.request.urlopen(urllib.request.Request(m.group(1).replace('&amp;','&'),headers=UA)).read().decode()
os.makedirs('www/fonts',exist_ok=True)
def get(mm):
    url=mm.group(1);name='f%d.woff2'%get.n;get.n+=1
    open('www/fonts/'+name,'wb').write(urllib.request.urlopen(urllib.request.Request(url,headers=UA)).read())
    return 'url(fonts/%s)'%name
get.n=0
css=re.sub(r'url\((https://fonts\.gstatic\.com/[^)]+)\)',get,css)
open('www/fonts/fonts.css','w').write(css)
s=s.replace(m.group(0),'<link href="fonts/fonts.css" rel="stylesheet">')
s=re.sub(r'<link rel="preconnect"[^>]*>','',s)
open(HTML,'w',encoding='utf-8').write(s)
print('fontlar indirildi:',get.n)
