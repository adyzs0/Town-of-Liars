"""Writes docs/Shot_List.md: every shot of the film with its time, length, who is seen and what is said"""
import json,os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=json.load(open(ROOT+'/audio/film_dialogue/lines.json'))
ORDER=['1','preview','2','3','4','5a','5b','5c','5d','6a','6b','7a','7b','8','9']
NAME={'1':'A town of liars','preview':'Scene 1: the noodle bowl','2':'The old man','3':'Task one','4':'Task two: five buckets','5a':'The last task, day 1','5b':'Days 2 to 4','5c':'Day 5: the broken bowl','5d':'Day 6: awake','6a':'Day 7: three doses','6b':"Tomorrow, I'll decide",'7a':'The first dose','7b':'Youness and Mia','8':'Johnny','9':'The town at night'}
m=lambda t:f'{int(t//60)}:{t%60:04.1f}'; T=0; out=['# Youness and the Town of Liars','','**Shot list with dialogue**','']; n=0
for sid in ORDER:
    head=f'## {NAME[sid]}' if sid=='preview' else f'## Scene {sid}: {NAME[sid]}'
    out+=[head,'',f'*Starts at {m(T)}*','','| Shot | Time | Length | Dialogue |','|---|---|---|---|']
    if sid=='preview':
        sys.path.insert(0,ROOT+'/scripts'); import comp
    if sid=='preview': PL=dict(S2_youness=('y1',),S3_mia_lie1=('m1',),S4_reaction=('y2',),S5_two_shot_lie2=('m2','y3'),S6_mia_truth=('m3',)); D=json.load(open(ROOT+'/audio/dialogue/lines.json')); rows=[(a.split('_',1)[1].replace('_',' '),(s1-1)/24,(s2-s1+1)/24,'<br>'.join(f"**{'Mia' if i[0]=='m' else 'Youness'}:** {D[i]['text']}" for i in PL.get(a,()))) for a,s1,s2 in comp.SHOTS]; end=23.
    else:
        I=json.load(open(f'{ROOT}/scenes/scene_{sid}.json')); end=(I['end']-1)/24; rows=[]
        for sh in I['shots']:
            a,b=(sh['a']-1)/24,(sh['b']-1)/24; rows.append((sh['name'].split('_',2)[2].replace('_',' '),a,b-a,'<br>'.join(f"**{L[i]['who']}:** {L[i]['text']}" for i,w,t in I['lines'] if a-.05<=t<b-.05)))
    for k,(a,t,d,x) in enumerate(rows): n+=1; out.append(f'| {a} | {m(T+t)} | {d:.1f} s | {x} |')
    out.append(''); T+=end
out[4:4]=[f'{n} shots, {m(T)[:-2]} minutes','']; open(ROOT+'/docs/Shot_List.md','w').write('\n'.join(out)); print(n,'shots',m(T))
