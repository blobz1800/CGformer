# CGformer - run this file
# needs cgf1.py cgf2.py cgf3.py cgformerw.py
import math
import random
from cgf1 import tokenize,detok,cap
from cgf2 import tool
from cgf3 import *
A=w.ANS
NA=len(A)
PROP=" "+w.PROP+" "

def aid(s,p):
  p+=p
  return (ord(s[p])-35)*50+ord(s[p+1])-35

def pick(sc,temp):
  best=sc[0]
  for v in sc:
    if v[0]>best[0]:
      best=v
  if temp<=0:
    return best[1]
  ps=[]
  tot=0.0
  for a,j in sc:
    e=math.exp((a-best[0])/temp)
    ps.append(e)
    tot+=e
  r=random.random()*tot
  for i in range(len(sc)):
    r-=ps[i]
    if r<=0:
      return sc[i][1]
  return best[1]

def clip(text):
  s=text.strip()
  while len(s)>0 and s[-1] in "?.!":
    s=s[:-1]
  if s=="":
    return text
  return s

def answer(m,text,temp):
  toks,nums=tokenize(clip(text),False)
  ids=[BOS]
  for t in toks:
    ids.append(wid(t))
  ids.append(SEP)
  if len(ids)>CTX-24:
    ids=[BOS]+ids[len(ids)-(CTX-25):]
  m.reset()
  for i in range(len(ids)-1):
    m.step(ids[i],None)
  pend=[ids[-1]]
  cand=list(range(NA))
  pos=0
  out=[]
  while True:
    nx=[]
    for i in cand:
      c=aid(A[i],pos)
      if not c in nx:
        nx.append(c)
    if len(nx)==1 or m.t+len(pend)>=CTX:
      k=nx[0]
    else:
      for t in pend[:-1]:
        m.step(t,None)
      k=pick(m.step(pend[-1],nx),temp)
      pend=[]
    pend.append(k)
    keep=[]
    for i in cand:
      if aid(A[i],pos)==k:
        keep.append(i)
    cand=keep
    pos+=1
    if k==EOS:
      break
    t=word(k)
    if t[0]=="@":
      out.append(tool(t,nums,text))
    elif not (t in ("<bos>","<sep>","<eos>","<unk>","<n>")):
      out.append(t)
  m.reset()
  s=cap(detok(out).replace("fx - cg100","fx-cg100"))
  res=[]
  for wd in s.split(" "):
    a=0
    b=len(wd)
    while a<b and not wd[a].isalpha():
      a+=1
    while b>a and not wd[b-1].isalpha():
      b-=1
    if a<b and (" "+wd[a:b].lower()+" ") in " uk usa ai dna nhs bbc tv pc ok ":
      wd=wd[:a]+wd[a:b].upper()+wd[b:]
    elif a<b and (" "+wd[a:b]+" ") in PROP:
      wd=wd[:a]+wd[a].upper()+wd[a+1:]
    res.append(wd)
  return " ".join(res)

def show(s,width):
  line=""
  for wd in s.split(" "):
    if line!="" and len(line)+1+len(wd)>width:
      print(line)
      line=wd
    elif line=="":
      line=wd
    else:
      line+=" "+wd
  if line!="":
    print(line)

def main():
  m=Model()
  clean()
  if gc and hasattr(gc,"mem_free"):
    print("free memory: "+str(gc.mem_free()//1024)+" KB")
  print("CGformer ready. q to quit")
  while True:
    p=input("> ")
    if p=="q" or p=="Q":
      break
    if p.strip()=="":
      continue
    print("...")
    try:
      show(answer(m,p,0.25),30)
    except MemoryError:
      m.reset()
      print("out of memory, try a shorter question")

main()
