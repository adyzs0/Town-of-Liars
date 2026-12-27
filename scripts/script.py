"""The whole film as data: scenes, shots, lines and lies. Everything else (voices, nose ledger, timing) is derived from this.
Line: (id, who, text, lies)  lies=1 -> nose +5 cm.   Action: ('*', seconds, description)"""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # voice models go in ROOT/models (see github.com/thewh1teagle/kokoro-onnx)
START=dict(Youness=8.5,Mia=7.5,Johnny=400,Jenny=6,OldMan=4.2,Boss=2.6,Vendor=9,HatMan=12,Neighbour=5.5,Keeper=7)
VOICE=dict(Youness=('am_puck',.93),Mia=('af_heart',.97),Johnny=('am_onyx',1.02),Jenny=('af_sarah',1.0),OldMan=('bm_george',.84),Boss=('am_michael',.92),Vendor=('am_adam',1.05),HatMan=('am_eric',.98),Neighbour=('af_sky',1.0),Keeper=('am_fenrir',1.0))
SCENES=[
('1','A town of liars','Evening, town street',[
 ('*',7,'Wide shot over the rooftops, lanterns lighting up. Camera sinks into the busy street.'),
 ('a1','Vendor','Fresh fish! Caught this morning!',1),('*',3,'The fish drips off the hook. His nose grows. Nobody is surprised.'),
 ('a2','HatMan','Do you like my new hat?',0),('a3','Neighbour','I love it.',1),('*',2.5,'Her nose grows and lifts the brim of the hat.'),
 ('*',4,'The town boss walks through. Tiny nose. People step aside politely.'),
 ('a4','Boss','Good evening. The bridge is broken, the soup is cold, and I forgot your name.',0),('a5','HatMan',"Now that's an honest man.",0),
 ('*',7,'A nose tip slides round a corner. And keeps coming. People duck one after another. Four metres later: Johnny.'),
 ('a6','Johnny','Nothing to see here! Perfectly normal nose!',1),('*',7,'He walks into his house. The tip goes through the door, across the room and out of the back window.'),
 ('a7','Johnny','I meant to do that.',1),('*',2.5,'Growth sound. A flowerpot falls from the window sill.'),
 ('*',23,'THE NOODLE BOWL (finished preview scene): Mia lies twice, then tells the truth.')]),
('2','Late-night noodle shop','Night, noodle shop',[
 ('*',6,'Quiet street, crickets, footsteps. Youness walks alone towards the warm light.'),
 ('b1','Youness',"One bowl. And this time, I'm watching it.",0),('*',3,'He turns. An old man is suddenly standing next to him.'),
 ('b2','OldMan',"What's your name?",0),('b3','Youness','Youness.',0),
 ('b4','OldMan',"Look, son. If you complete three tasks for me, I'll give you three doses of medicine. Each one can reduce the length of someone's nose.",0),
 ('*',2.5,'Youness touches the tip of his nose and thinks.'),('b5','Youness','What do I have to do?',0),
 ('b6','OldMan','First, visit your neighbor Jenny. Warn her. If her father\'s nose grows another meter, it could kill him.',0),
 ('b7','Youness',"That's a strange first task.",0),('b8','OldMan','It is a strange town.',0),('*',2.5,'Youness looks at his noodles. Looks up. The old man is gone.')]),
('3','Warn Jenny',"Day, Johnny and Jenny's house",[
 ('*',4,"Morning. Johnny's nose sticks out of a side window with washing hanging on it. Youness ducks under it and knocks."),
 ('c1','Youness',"Jenny, it's about your father's nose.",0),('c2','Jenny','What did he do now?',0),
 ('c3','Youness','If it grows another meter, it could kill him.',0),('*',2.5,'Her smile disappears.'),
 ('c4','Jenny',"One meter. That's only twenty lies. He does that before breakfast.",0),('c5','Jenny','I asked him to stop. He promised. His nose grew.',0),
 ('c6','Johnny','I heard that! I never lie!',1),('*',3.5,'Growth sound. The washing slides along the nose. Jenny and Youness look at each other.'),
 ('c7','Jenny','Nineteen.',0),('c8','Jenny','Thank you for telling me. Really.',0)]),
('4','Five buckets of water','Afternoon, the well',[
 ('d1','OldMan','Second task. Five buckets of water, from the well.',0),('d2','Youness','Only five?',0),('*',6,'Rope creaks, bucket drops, big splash. Residents watch from a bench.'),
 ('d3','Youness','One.',0),('*',5,'He carries it with both hands, water jumping out at every step.'),('d4','Youness','Two.',0),('*',6,'He slips. The bucket lands on his head.'),
 ('d5','Youness','Still two.',0),('*',7,'Quick cuts: three, four, five. The sun moves. Five full buckets stand in a row.'),
 ('d6','OldMan','I count five. Well done.',0),('d7','Youness','My arms disagree.',0)]),
('5','One week without lying','Seven days around town',[
 ('e1','OldMan','The last task is the hardest. One whole week, without a single lie.',0),('*',3,'Youness swallows. A wooden sign flips to DAY 1.'),
 ('e2','Keeper','Good soup?',0),('*',2.5,'DAY 1. Youness fights with himself. His nose trembles, but does not grow.'),('e3','Youness',"It's very hot.",0),
 ('e4','HatMan','And my hat?',0),('*',2,'DAY 2.'),('e5','Youness',"It is definitely a hat.",0),
 ('e6','Mia','Did you miss me?',0),('e7','Youness','Yes.',0),('e8','Mia','That was fast.',0),('*',2,'DAY 3. He smiles: that one was easy.'),
 ('e9','Johnny','Am I a good singer?',0),('*',2.5,'DAY 4. A long pause. A dog runs away.'),('e10','Youness','You are very loud.',0),
 ('e11','Keeper','Who broke this bowl?',0),('*',2,'DAY 5. Everyone in the shop points at someone else. Noses grow all over the room.'),('e12','Youness','I did. Sorry.',0),
 ('*',5,'DAY 6. Rain, night, Youness awake in bed, hand on his nose, checking it.'),
 ('*',3,'DAY 7. Evening light at the noodle shop. The old man is waiting.'),('e13','OldMan',"Seven days. Your nose hasn't moved.",0),('e14','Youness','It wanted to.',0)]),
('6','Three doses','Evening, then Youness\'s bedroom',[
 ('*',3,'Three small glowing bottles in the old man\'s hand.'),
 ('f1','OldMan','Be careful, my son. You only have three. Each dose works on one person. You can use one on yourself, or give them to three different people.',0),
 ('f2','Youness','Thank you. I mean it.',0),('*',7,'He walks home happy, puts the bottles on a shelf by the window and lies down.'),
 ('f3','Youness',"Tomorrow, I'll decide.",0),('*',4,'The bottles glow softly in the dark.')]),
('7','Youness and Mia','Morning',[
 ('*',5,'Sunrise. Youness stands at the mirror and drinks the first dose.'),('*',5,'His nose shrinks from 8.5 cm to 3 cm, the size it had when he was born.'),
 ('g1','Youness',"Oh. There's my face.",0),('*',3,"Mia opens her door. She stares."),('g2','Mia','Your nose! Where did it go?',0),
 ('g3','Youness','I told the truth for a week.',0),('g4','Mia','How was it?',0),('g5','Youness','Strange. Then quiet. I stopped having to remember things.',0),
 ('*',2.5,'Mia looks at the ground.'),('g6','Mia','I ate your noodles. All of them.',0),('g7','Youness','I know.',0),('g8','Youness','This is for you.',0),
 ('*',6,'She drinks the second dose. Her nose shrinks from 17.5 cm to 3 cm.'),('g9','Mia','I can see my feet!',0),
 ('g10','Youness',"There's one left.",0),('*',4,"Behind them, Johnny's nose slowly passes through the whole picture."),('g11','Mia','Johnny.',0)]),
('8',"Johnny's door","Midday, Johnny's house",[
 ('*',4,'They knock. The door opens and four metres of nose come out. They duck.'),('h1','Johnny',"Medicine? I don't need medicine. I'm completely fine.",1),
 ('*',3.5,'Growth sound. The tip knocks over a chair far behind them. Silence.'),
 ('h2','Johnny',"I'm not fine. I haven't turned around indoors since spring.",0),('h3','Johnny','Please. Help me.',0),
 ('*',9,'He drinks the last dose. Wide shot: the enormous nose slides back across the whole street until it is just a nose.'),
 ('h4','Johnny','I can touch my own face.',0),('h5','Johnny','Thank you. Both of you.',0),('*',2.5,'He pulls out an endless knitted nose-warmer.'),
 ('h6','Johnny','Does anyone need a four meter scarf?',0)]),
('9','Ending','Evening, the street and the noodle shop',[
 ('i1','Johnny','Jenny. I burned dinner.',0),('*',3.5,'Jenny watches his nose. Nothing happens. She smiles.'),('i2','Jenny','You really did.',0),('*',3,'She hugs him.'),
 ('*',5,'Youness and Mia walk past the town boss. He looks at both noses and nods.'),('i3','Boss','Good evening.',0),
 ('*',3,'The noodle shop. Two bowls this time.'),('i4','Mia','Can I have a bite of yours?',0),('i5','Youness','No.',0),('*',2.5,'They both look at his nose. It does not move.'),
 ('i6','Mia',"Well, that's honest.",0),('*',2.5,'He laughs and slides the bowl over to her.'),('i7','Youness','Turns out, the truth is shorter.',0),
 ('*',8,'Camera rises over the glowing town. Title and credits.')])]
if __name__=='__main__':
    import json,soundfile as sf,numpy as np,os
    from kokoro_onnx import Kokoro
    k=Kokoro(ROOT+'/models/kokoro-v1.0.int8.onnx',ROOT+'/models/voices-v1.0.bin'); D=ROOT+'/audio/film_dialogue/'; os.makedirs(D,exist_ok=True); info={}; tot=0
    nose=dict(START); led=[]
    for sid,title,_,items in SCENES:
        t=0
        for it in items:
            if it[0]=='*': t+=it[1]; continue
            i,who,text,lie=it; v,sp=VOICE[who]; p=D+f'{i}_{who}.wav'
            if not os.path.exists(p):
                a,sr=k.create(text,voice=v,speed=sp,lang='en-gb' if v[0]=='b' else 'en-us'); e=np.flatnonzero(np.abs(a)>.012); a=a[max(0,e[0]-600):e[-1]+1800]; sf.write(p,a/np.abs(a).max()*.8,sr)
            d=sf.info(p).duration; info[i]=dict(who=who,text=text,dur=round(d,2),ph=k.tokenizer.phonemize(text,'en-us')); t+=d+.55
            if lie: nose[who]=round(nose[who]+5,1); led.append((sid,i,who,nose[who])); t+=.4
        if sid=='1': nose['Mia']+=10; led.append(('1','preview','Mia',nose['Mia']))
        tot+=t; print('SCENE',sid,title,'%.0f s'%t)
    print('TOTAL %.0f s = %d:%02d'%(tot,tot//60,tot%60),'lines',len(info)); print('LEDGER',led); json.dump(info,open(D+'lines.json','w'),indent=1)
