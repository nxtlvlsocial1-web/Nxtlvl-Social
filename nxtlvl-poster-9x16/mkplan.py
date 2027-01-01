import json
G="#007A43"
W=json.load(open('words.json'));T=lambda i:[round(w[1],2) for w in W if w[0]==i]
c='cut/'
im=lambda s,x,y,w,**k:dict(type='image',src=c+s+'.png',x=x,y=y,w=w,**k)
lab=lambda t,x,y,**k:dict(type='label',text=t,x=x,y=y,size=30,**k)
t0=T(0)
S=[
 dict(at=0.0,bg='paper',text=dict(x=90,y=390,lines=[dict(s='posting every day'),dict(s='is hard',key='bold',dx=-8)],t=[-.9,-.9,-.9,t0[3],t0[4]]),
  layers=[dict(type='ring',x=560,y=1130,r=455,held=True),im('head2',585,1140,800,held=True),dict(type='corner',pos='bl'),dict(type='barcode',x=640,y=1660,w=340,h=64)]),
 dict(at=T(1)[0],bg='sage',**{'in':'scroll'},text=dict(x=90,y=400,lines=[dict(s='you'),dict(s='film',key=True,size=210)],t=T(1)),
  layers=[dict(type='circle',id='o',x=760,y=900,r=300),im('camera2',540,1190,900),dict(type='handles',x=78,y=835,w=924,h=710),dict(type='badge',x=950,y=345,text='1')]),
 dict(at=T(2)[0],bg='paper',**{'in':'pan'},text=dict(x=90,y=400,lines=[dict(s='you'),dict(s='cut',key=True,size=210)],t=T(2)),
  layers=[dict(type='circle',id='o',x=250,y=1420,r=130),dict(type='line',x=0,y=1560,x2=1080,y2=640,lw=3),im('s42',600,1130,1560,rot=-52,**{'from':'right'}),dict(type='badge',x=950,y=345,text='2')]),
 dict(at=T(3)[0],bg='sage',**{'in':'swap'},text=dict(x=90,y=400,lines=[dict(s='you'),dict(s='write',key=True,size=210)],t=T(3)),
  layers=[dict(type='circle',id='o',x=590,y=1120,r=390),im('scribe2',610,1265,740),dict(type='badge',x=950,y=345,text='3')]),
 dict(at=T(4)[0],bg='paper',**{'in':'zoom'},text=dict(x=90,y=400,lines=[dict(s='you answer'),dict(s='everyone',key='bold',size=200,dx=-8)],t=T(4)),
  layers=[dict(type='ghost',text='how much? how much?',x=-40,size=170,rows=[760,930,1100,1270,1440,1610],alpha=.13),dict(type='circle',x=540,y=1170,r=330),im('mask2',540,1170,900),dict(type='badge',x=950,y=345,text='4')]),
 dict(at=T(5)[0],bg='sage',**{'in':'panback'},text=dict(x=90,y=400,lines=[dict(s='now picture'),dict(s='a team',key=True,size=210)],t=T(5)),
  layers=[dict(type='rect',id='r',x=0,y=980,w=1080,h=560),im('b72',185,1224,480,**{'from':'left'}),im('b32',905,1169,430,delay=.1,**{'from':'right'}),im('b12',700,1158,650,delay=.16,id='h'),im('b22',400,1203,540,delay=.24)]),
 dict(at=T(6)[0],bg='paper',**{'in':'lift'},text=dict(x=90,y=390,lines=[dict(s='inside the'),dict(s='AI',key='bold',size=290,dx=-10,gap=122),dict(s='you already use')],t=T(6)),
  layers=[dict(type='rect',id='r',x=130,y=970,w=820,h=560),dict(type='handles',x=130,y=970,w=820,h=560,delay=.72),im('b12',600,1201,560,id='h'),lab('Claude,\nfor example',162,1040)|{'size':40,'color':'#F4F4F2'}]),
 dict(at=T(7)[0],bg='sage',**{'in':'pan'},text=dict(x=90,y=400,lines=[dict(s='it makes the'),dict(s='first draft',key=True,size=190,dx=-6)],t=T(7)),
  layers=[dict(type='circle',id='o',x=800,y=840,r=210),im('tablet2',540,1160,860,rot=-5),dict(type='tag',x=110,y=1610,text='draft'),dict(type='dots',x=930,y=1636)]),
 dict(at=T(8)[0],bg='paper',**{'in':'swap'},text=dict(x=90,y=400,lines=[dict(s='you say'),dict(s='yes',key='bold',size=300,dx=-12)],t=T(8)),
  layers=[dict(type='ring',x=560,y=1160,r=470),dict(type='circle',id='o',x=560,y=1160,r=380),im('key2',565,1165,880,rot=90)]),
 dict(at=T(9)[0],bg='black',**{'in':'iris'},text=dict(x=90,y=390,lines=[dict(s='nothing goes out'),dict(s='until',key=True,size=210,dx=-6),dict(s='you do',key='bold',size=210,dx=-6)],t=T(9)),
  layers=[dict(type='ring',x=540,y=1310,r=440,alpha=.45),im('lock2',540,1310,600)]),
 dict(at=T(10)[0],bg='black',**{'in':'push'},text=dict(x=540,y=1180,align='center',lines=[dict(s='your AI'),dict(s='marketing team',key='bold',size=142)],t=T(10)),
  layers=[im('logo',540,680,470,bw=False,shadow=False),lab('nxtlvlsocial.ai',540,1425,align='center')|{'size':54,'color':'#F4F4F2'},lab('follow along for the launch',540,1495,align='center')|{'size':36,'color':'#ABABB4'}])]
S[0]['hits']=[[t0[4],'drop']];S[8]['hits']=[[T(8)[2],'drop']];S[10]['hits']=[[T(10)[2],'boom'],[T(10)[3]-.05,'chime']]
P=dict(source='voice.wav',out='out.mp4',accent=G,tail=1.7,anim=.7,fps=60,sfx_dir='fx',scenes=S)
json.dump(P,open('plan.json','w'),indent=1);print(len(S))
