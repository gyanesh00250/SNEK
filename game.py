from browser import document as doc, window as w
M=w.Math
canvas=doc['game']
c=canvas.getContext('2d')
c.scale(2,2)
music=doc['music']
music.volume=.28
rnd=M.random
pi=M.PI
modes=['Classic','Endless','Survival','Time Attack','Maze']
rules=['Avoid walls and your tail.','Cross edges to wrap around.','New blocks appear as you eat.','Collect apples in 60 seconds.','A new maze every five apples.']
colors=['#b4fa45','#39e4e8','#ffbf36','#ff86d6','#a59bff']
names=['Lime','Lagoon','Mango','Bubblegum','Iris']
targets=[0,5,15,30,60]
def read(k,default=0):
    try: return int(w.localStorage.getItem('snek1'+k) or default)
    except: return default
def save(k,v):
    try: w.localStorage.setItem('snek1'+k,str(v))
    except: pass
best=[read(x) for x in modes]
total=read('fruit')
skin=read('skin')
mode=read('mode')
opts=[read('o'+str(i),v) for i,v in enumerate([1,1,0,1])]
page='home'
hits=[]
audio=None
t=last=lag=0
touch=None
ink='#121610'
red='#ff5365'
def box(x,y,width,height,color,r=0):
    c.fillStyle=color
    if r:
        c.beginPath()
        c.roundRect(x,y,width,height,r)
        c.fill()
    else: c.fillRect(x,y,width,height)
def dot(x,y,r,color):
    c.fillStyle=color
    c.beginPath()
    c.arc(x,y,r,0,2*pi)
    c.fill()
def stroke(points,color,width):
    c.beginPath()
    c.strokeStyle=color
    c.lineWidth=width
    c.lineCap='round'
    c.lineJoin='round'
    c.moveTo(*points[0])
    for p in points[1:]: c.lineTo(*p)
    c.stroke()
def label(s,x,y,size=16,color=None,align='center',font='Arial'):
    c.font='bold '+str(size)+'px '+font
    c.fillStyle=color or fg
    c.textAlign=align
    c.textBaseline='middle'
    c.fillText(str(s),x,y)
def button(s,y,a,x=24,width=352,h=54,main=False):
    box(x,y+4,width,h,'#689c21' if main else edge,15)
    box(x,y,width,h,lime if main else panel,15)
    label(s,x+width/2,y+h/2+1,20 if main else 16,ink if main else fg)
    hits.append((x,y,width,h+4,a))
def apple(x,y,k):
    c.save()
    c.translate(x,y)
    c.scale(k,k)
    c.shadowColor=red
    c.shadowBlur=16
    box(-10,-7,20,17,red,7)
    c.shadowBlur=0
    stroke([(0,-6),(1,-11),(5,-13)],lime,3)
    dot(-5,-2,2,'#ffded0')
    c.restore()
def face(x,y,k,d=0):
    c.save()
    c.translate(x,y)
    c.rotate(d*pi/2)
    c.scale(k,k)
    if t%2000<550:
        stroke([(9,0),(16,0),(19,-2)],red,1.6)
        stroke([(16,0),(19,2)],red,1.6)
    box(-11,-11,23,22,col,8)
    for j in (-5,5):
        dot(3,j,3.8,'white')
        dot(4,j,2.4,ink)
    c.restore()
def logo():
    c.lineCap='round'
    letters=['11111 10000 11111 00001 11111','10001 11001 10101 10011 10001','11111 10000 11110 10000 11111','10001 10010 11100 10010 10001']
    for i,glyph in enumerate(letters):
        for y,line in enumerate(glyph.split()):
            for x,v in enumerate(line):
                if v=='1':
                    X=39+i*84+14*x
                    Y=111+14*y
                    box(X,Y+6,14.2,14.2,edge)
                    box(X,Y,14.2,14.2,fg)
    label('T H E   A R C A D E   C L A S S I C',200,211,12,muted)
    for x,y in [(42,267),(326,310),(218,256),(167,359),(357,241)]:
        a=4+2*M.sin(t/400+x)
        box(x-a,y-1,2*a,2,col)
        box(x-1,y-a,2,2*a,col)
    c.save()
    c.translate(0,4*M.sin(t/470))
    for offset,color in [(6,'#0004'),(0,col)]:
        c.beginPath()
        c.moveTo(56,340+offset)
        c.lineTo(94,340+offset)
        c.arcTo(126,340+offset,126,306+offset,29)
        c.arcTo(126,269+offset,168,269+offset,29)
        c.arcTo(195,269+offset,195,307+offset,29)
        c.arcTo(195,335+offset,235,335+offset,29)
        c.arcTo(258,335+offset,258,300+offset,29)
        c.lineTo(258,284+offset)
        c.lineWidth=31
        c.strokeStyle=color
        c.stroke()
    for x,y in [(82,340),(126,308),(160,269),(195,304),(226,335)]:
        dot(x,y,5,'#15230030')
    face(259,282,2,-1)
    c.restore()
    apple(301,243,1.4)
def tone(freq):
    global audio
    if not opts[0]: return
    try:
        if audio is None: audio=w.AudioContext.new()
        osc=audio.createOscillator()
        gain=audio.createGain()
        osc.frequency.value=freq
        osc.connect(gain)
        gain.connect(audio.destination)
        gain.gain.value=.065
        gain.gain.exponentialRampToValueAtTime(.0001,audio.currentTime+.19)
        osc.start()
        osc.stop(audio.currentTime+.2)
    except: pass
def soundtrack():
    if opts[1] and page=='play' and not doc.hidden: music.play()
    else: music.pause()
dirs=[(1,0),(0,1),(-1,0),(0,-1)]
cells=[(x,y) for x in range(19) for y in range(19)]
def maze():
    global walls
    level=(score//5)%4
    walls=set()
    for i in range(3,16):
        for j in [4,14]:
            p=[(i,j),(j,i),(i,j+i%2),(j+i%2,i)][level]
            if i!=9 and p not in snake: walls.add(p)
def spawn():
    global fruit
    free=[p for p in cells if p not in walls and p not in snake]
    if not free: end('Board cleared!')
    else: fruit=free[int(rnd()*len(free))]
def start():
    global snake,walls,fruit,score,direction,turns,lag,left,page,sparks,old
    snake=[(x,9) for x in range(8,4,-1)]
    old=snake[:]
    walls=set()
    score=direction=lag=0
    left=60000
    turns=[]
    sparks=[]
    fruit=(13,9)
    if mode==4: maze()
    page='ready'
def end(reason):
    global page,result
    result=reason
    page='over'
    soundtrack()
    tone(110)
def step():
    global direction,old,score,total
    if turns: direction=turns.pop(0)
    x,y=snake[0]
    dx,dy=dirs[direction]
    p=(x+dx,y+dy)
    if mode in (1,3): p=(p[0]%19,p[1]%19)
    if p in walls or not (0<=p[0]<19 and 0<=p[1]<19): return end('Hit a wall')
    if p in snake[:-1]: return end('Tail bite')
    old=snake[:]
    snake.insert(0,p)
    if p!=fruit:
        snake.pop()
        return
    old.append(old[-1])
    score+=1
    total+=1
    save('fruit',total)
    if score>best[mode]:
        best[mode]=score
        save(modes[mode],score)
    tone(640+40*(score%7))
    for i in range(10): sparks.append((t,p,i*pi/5))
    if mode==2:
        free=[q for q in cells if q not in walls and q not in snake and abs(q[0]-p[0])+abs(q[1]-p[1])>4]
        if free: walls.add(free[int(rnd()*len(free))])
    if mode==4 and score%5==0: maze()
    spawn()
def speed(): return max(74,[235,178,130][opts[3]]-score*(6 if mode==2 else 3))
def board():
    label(modes[mode].upper(),24,46,18,fg,'left')
    button('‹' if page=='ready' else 'II',20,'pause',321,55,44)
    apple(37,106,1)
    label(str(score),58,107,26,fg,'left')
    label('BEST  '+str(best[mode]),372,108,16,muted,'right','monospace')
    if mode==3: label(str(M.ceil(left/1000))+'s',200,107,22,accent)
    if mode==4: label('LV '+str(score//5+1),200,107,15,accent)
    box(4,137,392,392,edge,14)
    box(10,143,380,380,panel,9)
    for i in range(1,19):
        box(10+i*20,143,1,380,edge)
        box(10,143+i*20,380,1,edge)
    for x,y in walls: box(11+20*x,144+20*y,18,18,muted,4)
    apple(20+fruit[0]*20,153+fruit[1]*20,.82+.07*M.sin(t/150))
    f=min(1,lag/speed())
    prev=None
    for i,(x,y) in enumerate(snake):
        a,b=old[i]
        if abs(a-x)+abs(b-y)>1: a,b=x,y
        pos=(20+20*(a+(x-a)*f),153+20*(b+(y-b)*f))
        if i==0: head=pos
        if prev and abs(prev[0]-pos[0])+abs(prev[1]-pos[1])<32: stroke([prev,pos],col,16)
        dot(*pos,8,col)
        prev=pos
    face(*head,.93,direction)
    for born,(x,y),angle in sparks[:]:
        r=(t-born)/9
        if r>40: sparks.pop(0)
        else: dot(20+20*x+r*M.cos(angle),153+20*y+r*M.sin(angle),3-r/14,red)
    if page in ('ready','play'):
        label('Swipe or tap an arrow to start' if page=='ready' else rules[mode],200,563,15,fg)
        for i,d in enumerate([2,3,1,0]): button(['→','↓','←','↑'][d],596,d,16+i*94,86,70)
    else:
        hits.clear()
        box(10,143,380,380,'#0008',10)
        box(39,216,322,235,bg,22)
        label('Paused' if page=='pause' else result,200,259,27)
        label('SCORE  '+str(score)+'    BEST  '+str(best[mode]),200,302,16,muted,'center','monospace')
        button('Resume' if page=='pause' else 'Play again',341,'resume' if page=='pause' else 'start',66,268,62,True)
        if page=='pause': button('Restart',551,'start')
        button('Main menu',627,'home')
def menu():
    if page=='home':
        dot(32,45,6,accent)
        label('BEST  '+str(best[mode]),48,46,15,fg,'left','monospace')
        button('?',20,'help',262,48,44)
        button('⛶',20,'full',324,52,44)
        logo()
        button('PLAY',397,'start',24,352,67,True)
        button('Mode    /    '+modes[mode]+'    ›',483,'modes')
        button('Skins',555,'skins',24,169)
        button('Records',555,'records',207,169)
        button('Settings',627,'settings')
        return
    title={'settings':'Settings','skins':'Snake skins','records':'Records','help':'How to play','modes':'Game modes'}[page]
    label(title,200,72,32)
    button('‹    Main menu',627,'home')
    if page=='modes':
        for i,name in enumerate(modes):
            button(name,126+i*97,'m'+str(i),24,352,51,i==mode)
            label(rules[i],200,201+i*97,14,muted)
    if page=='skins':
        label(str(total)+' apples collected',200,121,16,muted)
        for i,name in enumerate(names):
            y=163+i*86
            unlocked=total>=targets[i]
            button(name if unlocked else str(targets[i])+' apples',y,'s'+str(i))
            box(42,y+17,41,20,colors[i],9)
            if i==skin: label('✓',341,y+27,20,accent)
    if page=='settings':
        for i,name in enumerate(['Sound effects','Music','Light theme','Speed']):
            v=['Slow','Normal','Fast'][opts[i]] if i==3 else ['Off','On'][opts[i]]
            button(name+'    /    '+v,151+i*96,'o'+str(i))
        button('Fullscreen',535,'full')
    if page=='records':
        for i,name in enumerate(modes):
            label(name,39,147+i*48,19,fg,'left')
            label(best[i],357,147+i*48,20,accent,'right','monospace')
        label('ACHIEVEMENTS',200,417,16,muted)
        for i,(name,done) in enumerate([('First bite',total>0),('Ten in one run',max(best)>=10),('Score in all modes',min(best)>0),('All skins',total>=60)]):
            label(('✓   ' if done else '○   ')+name,47,460+i*39,17,accent if done else muted,'left')
    if page=='help':
        for i,line in enumerate(['Steer','Swipe, tap the arrows or use','WASD or the arrow keys.','Grow','Each apple adds one point.','Avoid your tail and solid blocks.','Pause','Tap II or press Space or Esc.','Unlock skins across all modes.']):
            label(line,200,153+i*49,22 if i%3==0 else 17,accent if i%3==0 else fg)
def action(a):
    global page,mode,skin
    if isinstance(a,int):
        if page not in ('ready','play'): return
        d=turns[-1] if turns else direction
        if (d-a)%4==2: return
        if a!=d and len(turns)<2: turns.append(a)
        if page=='ready':
            page='play'
            soundtrack()
        return
    if a=='start': start()
    elif a=='resume': page='play'
    elif a=='pause' and page=='ready': page='home'
    elif a=='full':
        try:
            if doc.fullscreenElement: doc.exitFullscreen()
            else: doc.documentElement.requestFullscreen()
        except: pass
    elif len(a)==2 and a[1].isdigit():
        i=int(a[1])
        if a[0]=='m':
            mode=i
            save('mode',i)
            page='home'
        elif a[0]=='s' and total>=targets[i]:
            skin=i
            save('skin',i)
        elif a[0]=='o':
            opts[i]=(opts[i]+1)%(3 if i==3 else 2)
            save(a,opts[i])
    else: page=a
    tone(410)
    soundtrack()
    hits.clear()
def key(e):
    k=e.key.lower()
    keys=['arrowright','arrowdown','arrowleft','arrowup','d','s','a','w']
    if k in keys: action(keys.index(k)%4)
    elif k in (' ','escape','enter','p') and not e.repeat:
        if page=='play': action('pause')
        elif page=='pause': action('resume')
        elif k=='escape': action('home')
        elif page in ('home','over'): action('start')
        elif page=='ready': action(0)
    else: return
    e.preventDefault()
def down(e):
    global touch
    canvas.setPointerCapture(e.pointerId)
    touch=(e.clientX,e.clientY)
def up(e):
    global touch
    if touch is None: return
    x,y=touch
    touch=None
    dx,dy=e.clientX-x,e.clientY-y
    if max(abs(dx),abs(dy))>12:
        if page in ('ready','play'): action((0 if dx>0 else 2) if abs(dx)>abs(dy) else (1 if dy>0 else 3))
        return
    r=canvas.getBoundingClientRect()
    x,y=(x-r.left)*400/r.width,(y-r.top)*720/r.height
    for X,Y,W,H,a in hits:
        if X<=x<=X+W and Y<=y<=Y+H:
            action(a)
            return
def blur(e):
    if page=='play': action('pause')
def frame(now):
    global t,last,lag,left,fg,bg,panel,muted,edge,lime,col,accent
    t=now
    dt=min(250,t-last)
    last=t
    hits.clear()
    lime=colors[0]
    col=colors[skin]
    bg,fg,panel,muted,edge,accent=('#edf2e6',ink,'#ffffff','#53624f','#d5decc','#417101') if opts[2] else ('#101310','#f6f8e9','#222822','#a6b1a5','#30382f',lime)
    if doc.body.style.backgroundColor!=bg and getattr(frame,'bg',None)!=bg:
        doc.body.style.backgroundColor=bg
        frame.bg=bg
    box(0,0,400,720,bg)
    if page=='play':
        left-=dt
        lag+=dt
        if mode==3 and left<=0: end("Time's up!")
        while page=='play' and lag>=speed():
            lag-=speed()
            step()
    if page in ('ready','play','over','pause'): board()
    else: menu()
    w.requestAnimationFrame(frame)
canvas.bind('pointerdown',down)
canvas.bind('pointerup',up)
doc.bind('keydown',key)
w.bind('blur',blur)
doc.bind('visibilitychange',blur)
w.requestAnimationFrame(frame)
