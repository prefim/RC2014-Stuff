import re,sys
R="BCDEHLMA"; RP={"B":0,"D":1,"H":2,"SP":3,"PSW":3}
A0=dict(NOP=0,HLT=0x76,RLC=7,RRC=15,RAL=23,RAR=31,XCHG=0xEB,XTHL=0xE3,SPHL=0xF9,PCHL=0xE9,RET=0xC9,CMA=0x2F,STC=0x37,CMC=0x3F,DAA=0x27,EI=0xFB,DI=0xF3)
CC=["NZ","Z","NC","C","PO","PE","P","M"]
ALU=dict(ADD=0,ADC=1,SUB=2,SBB=3,ANA=4,XRA=5,ORA=6,CMP=7); IMM=dict(ADI=0,ACI=1,SUI=2,SBI=3,ANI=4,XRI=5,ORI=6,CPI=7)
D16=dict(JMP=0xC3,CALL=0xCD,LDA=0x3A,STA=0x32,LHLD=0x2A,SHLD=0x22)
for i,c in enumerate(CC): D16["J"+c]=0xC2+8*i; D16["C"+c]=0xC4+8*i; A0["R"+c]=0xC0+8*i
def spl(s):
    o=[];c="";q=0
    for ch in s:
        if ch=="'": q^=1
        if ch=="," and not q: o.append(c.strip());c=""
        else:c+=ch
    return [x for x in o+[c.strip()] if x!=""]
def cut(l):
    q=0
    for i,ch in enumerate(l):
        if ch=="'": q^=1
        if ch==";" and not q: return l[:i]
    return l
def lines(src):
    for n,l in enumerate(src.splitlines(),1):
        q=0;c="";l=cut(l)
        for ch in l:
            if ch=="'": q^=1
            if ch=="!" and not q: yield n,c; c="  "
            else: c+=ch
        yield n,c
def assemble(src):
    sym={}
    def val(e,pc,strict):
        out=""
        for t in re.findall(r"'(?:[^']|'')*'|\$|[A-Za-z@?][\w@?$]*|\d[\w$]*|\S",e):
            if t[0]=="'":
                s=t[1:-1].replace("''","'"); assert len(s)==1,e; out+=str(ord(s))
            elif t=="$": out+=str(pc)
            elif t[0].isdigit():
                t=t.upper().replace("$",""); out+=str(int(t[:-1],16) if t[-1]=="H" else int(t[:-1],2) if t[-1]=="B" else int(t.rstrip("D")))
            elif t[0].isalpha():
                u=t.upper()
                if u in("AND","OR","NOT","MOD"): out+={"AND":"&","OR":"|","NOT":"~","MOD":"%"}[u]
                elif u in sym: out+=str(sym[u])
                elif strict: raise Exception("undefined "+t)
                else: out+="0"
            else: out+={"/":"//"}.get(t,t)
        return eval(out)
    for ps in (0,1):
        pc=0;mem={}
        skip=[]
        for ln,l in lines(src):
            l=cut(l.replace("\x1a","").rstrip())
            w=l.split()
            if w and w[0].upper()=="IF": skip.append(not (val(w[1],pc,1)&0xffff)); continue
            if w and w[0].upper()=="ENDIF": skip.pop(); continue
            if any(skip): continue
            if not l.strip() or l[0]=="*": continue
            m=re.match(r"([A-Za-z@?][\w$]*)(?::|(?=\s|$))",l) if not l[0].isspace() else None
            lab=m[1].upper() if m else None
            p=(l[m.end():] if m else l).strip().split(None,1); op=p[0].upper() if p else ""; a=spl(p[1]) if len(p)>1 else []
            v=lambda e:val(e,pc,ps)
            if op=="EQU": sym[lab]=v(a[0]); continue
            if lab:
                assert ps or lab not in sym,("dup",lab); sym[lab]=pc
            if not op: continue
            if op=="END": break
            if op=="ORG": pc=v(a[0]); continue
            if op=="DS": pc+=v(a[0]); continue
            b=[]
            if op=="DB":
                for x in a:
                    if x[0]=="'" and x[-1]=="'" and len(x)!=3: b+=[ord(c) for c in x[1:-1].replace("''","'")]
                    else: b.append(v(x)&255)
            elif op=="DW":
                for x in a: b+=[v(x)&255,v(x)>>8&255]
            elif op in A0 and not a: b=[A0[op]]
            elif op=="MOV": b=[0x40+8*R.index(a[0].upper())+R.index(a[1].upper())]
            elif op=="MVI": b=[6+8*R.index(a[0].upper()),v(a[1])&255]
            elif op in ALU: b=[0x80+8*ALU[op]+R.index(a[0].upper())]
            elif op in IMM: b=[0xC6+8*IMM[op],v(a[0])&255]
            elif op in("INR","DCR"): b=[(4 if op=="INR" else 5)+8*R.index(a[0].upper())]
            elif op in D16: b=[D16[op],v(a[0])&255,v(a[0])>>8&255]
            elif op=="LXI": b=[1+16*RP[a[0].upper()],v(a[1])&255,v(a[1])>>8&255]
            elif op in("DAD","INX","DCX","PUSH","POP","LDAX","STAX"): b=[dict(DAD=9,INX=3,DCX=11,PUSH=0xC5,POP=0xC1,LDAX=10,STAX=2)[op]+16*RP[a[0].upper()]]
            elif op in("IN","OUT"): b=[0xDB if op=="IN" else 0xD3,v(a[0])]
            elif op=="RST": b=[0xC7+8*v(a[0])]
            else: raise Exception(f"line {ln}: {l}")
            for x in b: mem[pc]=x; pc+=1
    hi=max(mem); return bytes(mem.get(i,0) for i in range(0x100,hi+1)),sym
if __name__=="__main__":
    # python asm80.py PROG.ASM  ->  PROG.COM
    src=sys.argv[1]; b,_=assemble(open(src,encoding="latin1").read()); out=src.rsplit(".",1)[0]+".COM"; open(out,"wb").write(b); print(out,len(b),"bytes")
