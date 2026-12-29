"""Builds CFFIX and CFTEST, and their paste files in the folder above. Needs Python 3 and nothing else"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from asm80 import assemble
from cpmpack import package
src=open('CFFIX-BLOCK.ASM').read()
a,y=assemble(src.replace('@ORG@','100H')); b,_=assemble(src.replace('@ORG@','1211H')); y={k:v-0x100 for k,v in y.items()}; n=y['BEND']; a=bytearray(a[:n]); b=b[-n:] if len(b)>n else b; assert len(a)==len(b)==n,(len(a),len(b),n)
rel=[];i=0
while i<n:
    if a[i]!=b[i]:
        assert ((b[i]|b[i+1]<<8)-(a[i]|a[i+1]<<8))&0xffff==0x1111,i; rel.append(i); v=(a[i]|a[i+1]<<8)-0x100; a[i]=v&255; a[i+1]=v>>8; i+=2
    else: i+=1
P=dict(PRD="f5 c5 e5 cd .. .. cd .. .. 3e 20 d3 17 cd .. .. 0e 04 21 .. .. 06 80 db 10 77 23 05 20 f9 0d 20 f4 e1 c1 f1 af 32 .. .. c9",
 PWR="f5 c5 e5 cd .. .. cd .. .. 3e 30 d3 17 cd .. .. 0e 04 21 .. .. 06 80 7e d3 10 23 05 20 f9 0d 20 f4 e1 c1 f1 af 32 .. .. c9",
 PWB="3e 20 d3 17 cd .. .. 0e 04 06 80 db 10", PGO="10 .. af 32 .. .. 32 .. .. 21")
db=lambda l:'\n\tDB\t'.join(','.join(map(str,l[k:k+20])) for k in range(0,len(l),20))
pats='\n'.join(k+':\tDB\t'+db([z for x in v.split() for z in ((2,0) if x=='..' else (1,int(x,16)))]+[0]) for k,v in P.items())
eq='BLEN\tEQU\t%d\nOLBA\tEQU\t%d\nOHST\tEQU\t%d\nOACT\tEQU\t%d\nOERR\tEQU\t%d\nORD\tEQU\t%d\nOWR\tEQU\t%d\nOWD\tEQU\t%d\n'%(n,y['XLBA']+1,y['XHST']+1,y['XACT']+1,y['XERR']+1,y['NEWRD'],y['NEWWR'],y['WDRQ'])
s=eq+open('CFFIX.SRC').read().replace('@PATS@',pats).replace('@RELS@',db(rel)).replace('@BLOCK@',db(list(a)))
s=s.replace('BLEN\t','; (MADE BY build.py)\nBLEN\t',1)
c,z=assemble(s); c=c[:z['OLDSP']-0x100]; open('../cffix.txt','w',newline='').write(package('CFFIX.COM',c,0))
print('block',n,'program',len(c),'fixups',rel)
t,z=assemble(open('CFTEST.ASM').read()); t=t[:z['BASE']-0x100]; open('../cftest.txt','w',newline='').write(package('CFTEST.COM',t,0)); print('CFTEST',len(t))
