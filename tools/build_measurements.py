"""Обмерный план и фронтальные развёртки электрики, размеры в мм."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'planirovki'
INK = '#20262a'
GRAY = '#697178'
parts = []


def text(x, y, value, size=22, color=INK, anchor='start', weight=400, halo=False):
    extra = ' paint-order="stroke" stroke="white" stroke-width="7" stroke-linejoin="round"' if halo else ''
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}"{extra}>{html.escape(str(value))}</text>')


def line(x1, y1, x2, y2, color=INK, width=1, dash=''):
    parts.append(f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')


def rect(x, y, w, h, fill='none', stroke=INK, sw=1):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def dimh(x1, x2, y, o1, o2, value, size=13, tx=None):
    """Размерная линия с выносными от фактических точек и засечками 45°."""
    for x, origin in ((x1,o1),(x2,o2)):
        sign = 1 if y > origin else -1
        line(x,origin+sign*3,x,y+sign*5,GRAY,.65)
        line(x-3,y+3,x+3,y-3,INK,1.2)
    line(x1-5,y,x2+5,y,INK,.7)
    text((x1+x2)/2 if tx is None else tx,y-5,value,size,anchor='middle',halo=True)


def dimv(x, y1, y2, o1, o2, value, size=13):
    for y, origin in ((y1,o1),(y2,o2)):
        sign = 1 if x > origin else -1
        line(origin+sign*3,y,x+sign*5,y,GRAY,.65)
        line(x-3,y+3,x+3,y-3,INK,1.2)
    line(x,y1-5,x,y2+5,INK,.7)
    parts.append(f'<text transform="translate({x-5},{(y1+y2)/2}) rotate(-90)" text-anchor="middle" font-size="{size}" fill="{INK}" paint-order="stroke" stroke="white" stroke-width="5">{html.escape(str(value))}</text>')


def leader(points, label, x, y, size=12, anchor='start'):
    for a,b in zip(points,points[1:]):
        line(*a,*b,INK,.7)
    text(x,y,label,size,anchor=anchor,halo=True)


def sheet(title, number, subtitle, width=2200, height=1950):
    parts.clear()
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Arial, sans-serif">')
    rect(0,0,width,height,'white','none')
    rect(35,25,width-60,height-50,'none',INK,1.5)
    text(80,82,title,34,weight=600)
    text(80,120,subtitle,20,GRAY)
    rect(width-760,height-126,735,101,'white',INK,1.3)
    line(width-760,height-77,width-25,height-77)
    line(width-180,height-126,width-180,height-25)
    text(width-740,height-94,'Шишкина · обмеры 03.11.2026',23)
    text(width-740,height-45,title,20)
    text(width-103,height-94,'Лист',18,anchor='middle')
    text(width-103,height-44,number,28,anchor='middle')


def finish(name):
    parts.append('</svg>')
    (OUT/f'{name}.svg').write_text('\n'.join(parts),encoding='utf-8')


def plan_geometry():
    # Сохранена топология исходного плана; новые цепочки подписаны по обмерам.
    for x,y,w,h in [(340,443,42,325),(382,443,21,26.5)]:
        rect(x,y,w,h,'url(#hatch)',INK,1.2)
    walls=[(17,137,6,634),(17,137,180.6,6),(292.8,137,50.2,6),
           (188,137,6,67.6),(188,289.2,6,156.8),(17,376,177,6),
           (188,440,28.5,6),(314.4,440,188.6,6),(337,137,6,194),
           (337,325,456,6),(787,325,6,446),(17,765,99,6),
           (291,765,194,6),(619,765,174,6)]
    for r in walls:
        rect(*r,INK,'none')
    rect(116,763,175,10,'white',INK,.8)
    line(116,768,291,768,INK,.65)
    rect(485,763,130.6,10,'white',INK,.8)
    # Балконный блок зеркально относительно предыдущей версии.
    line(558,763,558,773,INK,.8)
    line(485,768,485,695,INK,1.1)
    parts.append('<path d="M558,768 A73,73 0 0 0 485,695" fill="none" stroke="#697178" stroke-width=".7"/>')
    line(292.8,140,292.8,44.8,INK,1.1)
    parts.append('<path d="M197.6,140 A95.2,95.2 0 0 1 292.8,44.8" fill="none" stroke="#697178" stroke-width=".7"/>')
    line(191,204.6,272,204.6,INK,1.1)
    parts.append('<path d="M191,285 A80.4,80.4 0 0 0 272,204.6" fill="none" stroke="#697178" stroke-width=".7"/>')
    line(314.4,443,314.4,540.9,INK,1.1)
    parts.append('<path d="M216.5,443 A97.9,97.9 0 0 0 314.4,540.9" fill="none" stroke="#697178" stroke-width=".7"/>')
    rect(140,755.5,125,9.5,'white',INK,.8)
    rect(661.4,755.5,110,9.5,'white',INK,.8)
    for x1,x2,y in [(140,265,760),(661.4,771.4,760)]:
        for x in range(int(x1)+5,int(x2),5):
            line(x,y-4,x,y+4,GRAY,.4)


def main_plan():
    sheet('План помещения с размерами','08','Размеры в мм · высота потолка 2600 · электрика — на листе 10')
    parts.append('<defs><pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0,0 V5" stroke="#999" stroke-width="1"/></pattern></defs>')
    parts.append('<g transform="translate(235,120) scale(1.95)">')
    plan_geometry()
    text(99,274,'САНУЗЕЛ',12,anchor='middle')
    text(270,350,'ПРИХОЖАЯ',10,anchor='middle')
    text(175,617,'СПАЛЬНЯ',14,anchor='middle')
    text(600,520,'КУХНЯ-ГОСТИНАЯ',14,anchor='middle')
    dimh(191,197.6,102,140,140,'',13)
    leader([(194.3,102),(168,83),(143,83)],'76',143,78,13)
    dimh(197.6,292.8,102,140,140,'952')
    dimh(292.8,340,102,140,140,'340')
    dimh(191,340,71,140,140,'1368')
    dimv(-24,140,204.6,191,191,'646')
    dimv(-24,204.6,289.2,191,191,'846')
    dimv(-24,289.2,443,191,191,'1520')
    dimv(-57,140,443,191,191,'3012')
    dimv(360,140,328,340,340,'1900')
    dimh(340,790,285,328,328,'4500*')
    dimv(827,328,768,790,790,'4400*')
    dimv(-24,443,768,20,20,'3250*')
    dimh(20,191,400,379,379,'1680')
    dimv(165,379,443,191,191,'637')
    text(88,428,'шкаф на заказ',10,anchor='middle')
    # От правого наличника спальни до края входа в кухню, с выносными.
    dimh(314.4,503,394,443,443,'1845')
    dimv(563,328,443,503,503,'1020')
    dimh(191,216.5,470,443,443,'',13)
    leader([(203.75,470),(187,487),(157,487)],'255',157,482,13)
    dimh(216.5,314.4,470,443,443,'979')
    dimh(314.4,340,470,443,443,'',13)
    leader([(327.2,470),(346,492),(376,492)],'344',376,487,13)
    line(499,443,499,768,GRAY,.7,'7 4')
    dimh(382,499,628,443,443,'1170')
    dimh(499,790,628,443,443,'2875')
    text(499,652,'граница плитки',10,GRAY,anchor='middle',halo=True)
    dimh(20,116,802,768,768,'960')
    dimh(116,291,802,768,768,'1750')
    dimh(291,340,802,768,768,'482')
    dimh(20,340,834,768,768,'3192')
    dimh(140,265,719,755.5,755.5,'1250')
    leader([(260,755),(277,683),(333,683)],'выступ 95',333,678,11,anchor='end')
    text(200,694,'подоконник h=790',11,anchor='middle',halo=True)
    dimh(485,558,802,768,768,'730')
    dimh(558,615.6,802,768,768,'576')
    dimh(624.7,661.4,802,768,755.5,'397')
    dimh(661.4,771.4,802,755.5,755.5,'1100')
    dimh(771.4,790,802,755.5,768,'',13)
    leader([(780.7,802),(809,835),(838,835)],'186',838,830,13)
    dimh(624.7,790,854,768,768,'1683')
    leader([(615.6,768),(603,844),(542,844)],'до откоса 30¹',542,839,11,anchor='middle')
    leader([(717,755.5),(717,699),(781,699)],'верх h=615; выступ 95',781,694,11,anchor='end')
    parts.append('</g>')
    text(80,1858,'* Размер прежнего чертежа. Новые размеры — по обмерам; контур сохраняет исходную компоновку.',20,GRAY)
    text(80,1890,'Проёмы санузла и спальни даны с наличниками. ¹ Сторона участка 30 до откоса не уточнена.',20,GRAY)
    finish('08-obmery')


def wall(title, x, y, length, height=2600, scale=.14):
    text(x,y-42,title,24,weight=600)
    w,h=length*scale,height*scale
    rect(x,y,w,h,'white',INK,1.5)
    line(x-10,y+h,x+w+10,y+h,INK,2)
    return x,y,w,h,scale


def socket_at(wall, offset, bottom, label, left=True):
    x,y,w,h,s=wall
    px=x+offset*s if left else x+w-offset*s-70*s
    py=y+h-bottom*s
    rect(px,py-70*s,70*s,70*s,'white',INK,1.2)
    parts.append(f'<circle cx="{px+35*s}" cy="{py-35*s}" r="{17*s}" fill="none" stroke="{INK}"/>')
    text(px+35*s,py-70*s-16,label,20,anchor='middle',halo=True)
    return px,py


def sockets():
    sheet('Развёртки стен · розетки и электрооборудование','10','Вид из комнаты на стену · размеры до края блока, высоты до низа · все размеры в мм',2400,2180)
    a=wall('1 · Спальня — стена у кровати',135,245,3250)
    x,y,w,h,s=a
    p1=socket_at(a,380,130,'Р1')
    p2=socket_at(a,3090,130,'Р2')
    text(x,y-14,'Оконная стена',18,GRAY)
    text(x+w,y-14,'К нише →',18,GRAY,anchor='end')
    dimh(x,p1[0],y+h+47,y+h,p1[1],'380',20)
    dimh(p1[0],p2[0],y+h+47,p1[1],p2[1],'2710',20)
    dimv(x-42,y,y+h,x,x,'2600',20)
    dimv(p1[0]+48,p1[1],y+h,p1[0],p1[0],'130',20)
    text(x,y+h+92,'Р2: высота не замерена; показана условно.',19,GRAY)
    a=wall('2 · Спальня — рабочее место',925,245,3250)
    x,y,w,h,s=a
    p=socket_at(a,1510,140,'Р3')
    text(x,y-14,'От оконной стены →',18,GRAY)
    dimh(x,p[0],y+h+47,y+h,p[1],'1510',20)
    dimv(p[0]+72,p[1],y+h,p[0],p[0],'140',20)
    dimv(x-42,y,y+h,x,x,'2600',20)
    a=wall('3 · Гостиная — стена напротив кухни',1715,245,4400)
    x,y,w,h,s=a
    p1=socket_at(a,362,145,'Р4')
    p2=socket_at(a,2180,135,'Р5')
    text(x,y-14,'От балконной стены →',18,GRAY)
    dimh(x,p1[0],y+h+47,y+h,p1[1],'362',20)
    dimh(p1[0],p2[0],y+h+47,p1[1],p2[1],'1818',20)
    dimv(p1[0]+62,p1[1],y+h,p1[0],p1[0],'145',20)
    dimv(p2[0]+62,p2[1],y+h,p2[0],p2[0],'135',20)
    dimv(x-42,y,y+h,x,x,'2600',20)
    a=wall('4 · Гостиная — стена под телевизор',135,1050,4500)
    x,y,w,h,s=a
    p=socket_at(a,1230,145,'Р6',left=False)
    dimh(p[0]+70*s,x+w,y+h+47,p[1],y+h,'1230',20)
    dimv(p[0]-38,p[1],y+h,p[0],p[0],'145',20)
    dimv(x-42,y,y+h,x,x,'2600',20)
    text(x+w,y-14,'Правая стена',18,GRAY,anchor='end')
    a=wall('5 · Прихожая — выключатель',970,1050,1520)
    x,y,w,h,s=a
    px=x+1360*s
    py=y+h-1000*s
    rect(px,py-70*s,70*s,70*s,'white',INK,1.2)
    text(px+35*s,py-70*s-15,'В1',20,anchor='middle')
    text(x,y-14,'От спальни →',18,GRAY)
    text(x+w+18,y+31,'Наличник',18,GRAY)
    text(x+w+18,y+55,'санузла',18,GRAY)
    dimh(x,px,y+h+47,y+h,py,'1360',20)
    dimv(px-45,py,y+h,px,px,'1000',20)
    dimv(x-42,y,y+h,x,x,'2600',20)
    a=wall('6 · Прихожая — щиток',1740,1050,1900)
    x,y,w,h,s=a
    px=x+486*s
    py=y+h-1560*s
    rect(px,py-390*s,290*s,390*s,'white',INK,1.5)
    text(px+145*s,py-390*s-15,'Щ1',20,anchor='middle')
    line(px+12,py-195*s,px+290*s-12,py-195*s,INK,1)
    line(px+290*s-20,py-195*s-6,px+290*s-12,py-195*s,INK,1)
    line(px+290*s-20,py-195*s+6,px+290*s-12,py-195*s,INK,1)
    dimh(x,px,y+h+47,y+h,py,'486',20)
    dimh(px,px+290*s,py-390*s-48,py-390*s,py-390*s,'290',20)
    dimv(px+290*s+42,py-390*s,py,px+290*s,px+290*s,'390',20)
    dimv(px-38,py,y+h,px,px,'1560',20)
    dimv(x-42,y,y+h,x,x,'2600',20)
    text(x,y+h+92,'Край со стороны коридора; дверца направо.',18,GRAY)
    text(x,y+h+121,'Исходный угол для 486 требует уточнения.',18,GRAY)
    text(95,1950,'Р1–Р6 — существующие розетки; В1 — выключатель; Щ1 — ящик учёта.',21)
    text(95,1985,'Размеры 2710 и 1818 — от начала одного блока до начала следующего. Ширина блоков показана условно.',20,GRAY)
    text(95,2020,'Для Р3–Р6 принят замер до края / низа, как в чате. Кухонные выводы и розетки в новый обмер не входили.',20,GRAY)
    text(95,2055,'Длины стен без общего размера служат основой развёртки; замеренные привязки подписаны на размерных линиях.',20,GRAY)
    finish('10-rozetki')


def canvas(name, svg_name, title):
    (ROOT/'plans'/'canvas'/name).write_text(
        f'<!doctype html><html lang="ru"><meta charset="utf-8"><title>{title}</title>'
        '<style>body{margin:0;background:white}img{display:block;width:100%;height:auto}</style>'
        f'<img src="../../planirovki/{svg_name}.svg" alt="{title}"></html>',encoding='utf-8')


def main():
    OUT.mkdir(exist_ok=True)
    main_plan()
    sockets()
    canvas('BasePlan.dc.html','08-obmery','План помещения с размерами')
    canvas('Sockets.dc.html','10-rozetki','Развёртки стен · электрика')
    p=ROOT/'plans'/'canvas'/'canvas.json'
    data=json.loads(p.read_text(encoding='utf-8'))
    data['boards']['BasePlan.dc.html'].update(x=5800,y=2300,w=2200,h=1950,title='План помещения · обмеры 03.11.2026')
    data['boards']['Sockets.dc.html']={'x':5800,'y':0,'w':2400,'h':2180,'title':'Развёртки стен · электрика'}
    if 'Sockets.dc.html' not in data['order']:
        data['order'].append('Sockets.dc.html')
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
