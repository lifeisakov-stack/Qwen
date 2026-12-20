# Рендер кадров без Chrome: python stills_png.py svgs.json OUTDIR /abs/brand/avatar.jpg /abs/Montserrat-Black.ttf
# svgs.json делает: node stills_svg.js /abs/episodes/<тема>/anim.html svgs.json КАДР1 КАДР2 ...
# Шрифт Montserrat Black должен быть установлен в системе (fontconfig), путь к .ttf нужен для раскладки субтитров.
import json,re,sys,cairosvg
data=json.load(open(sys.argv[1])); outdir=sys.argv[2]; avatar=sys.argv[3]
INK='#1F1D2B'
from fontTools.ttLib import TTFont
_F=TTFont(sys.argv[4]); _cmap=_F.getBestCmap(); _hm=_F['hmtx']; _upm=_F['head'].unitsPerEm
def tw(txt,fs):
    return sum(_hm[_cmap.get(ord(c),_cmap[32])][0] for c in txt)*fs/_upm
def fixcap_old(m):
    attrs,inner=m.group(1),m.group(2)
    a2=attrs.replace(' paint-order="stroke"','')
    stroke_inner=re.sub(r'fill="[^"]*"',f'fill="{INK}"',inner)
    fill_attrs=re.sub(r' stroke="[^"]*"| stroke-width="[^"]*"| stroke-linejoin="[^"]*"','',a2)
    return f'<text{a2}>{stroke_inner}</text><text{fill_attrs}>{inner}</text>'
def fixcap(m):
    attrs,inner=m.group(1),m.group(2)
    x=float(re.search(r' x="([^"]+)"',attrs).group(1)); fs=float(re.search(r'font-size="([^"]+)"',attrs).group(1))
    words=re.findall(r'<tspan fill="([^"]*)">(.*?)</tspan>',inner)
    sp=tw(' ',fs); total=sum(tw(w,fs) for _,w in words)+sp*(len(words)-1)
    cx=x-total/2; base=re.sub(r' x="[^"]+"| text-anchor="[^"]+"| paint-order="[^"]+"','',attrs)
    nost=re.sub(r' stroke="[^"]*"| stroke-width="[^"]*"| stroke-linejoin="[^"]*"','',base)
    a=b=''
    for col,w in words:
        a+=f'<text x="{cx:.1f}"{base} fill="{INK}">{w}</text>'
        b+=f'<text x="{cx:.1f}"{nost} fill="{col}">{w}</text>'
        cx+=tw(w,fs)+sp
    return a+b
for d in data:
    s=d['svg'].replace('../../brand/avatar.jpg','file://'+avatar)
    s=re.sub(r'<text([^>]*paint-order="stroke"[^>]*)>(.*?)</text>',fixcap,s,flags=re.S)
    s=s.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" ',1)
    cairosvg.svg2png(bytestring=s.encode(),write_to=f"{outdir}/f{d['f']:05d}.png",unsafe=True)
    print('ok',d['f'])
