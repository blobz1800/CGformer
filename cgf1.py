# CGformer part 1: tokenizer + maths helpers
# CGformer - tiny transformer chatbot for the Casio fx-CG100
# Copy this file AND cgformerw.py to the calculator, then run this one.
import math
import random

# ---------- tokenizer (shared with training) ----------
def tokenize(s, lit):
  s=s.lower()
  toks=[]
  nums=[]
  i=0
  n=len(s)
  while i<n:
    c=s[i]
    if c==" " or c=="\t" or c=="\n" or c=="\r":
      i+=1
      continue
    nx=""
    if i+1<n:
      nx=s[i+1]
    pv=""
    if i>0:
      pv=s[i-1]
    isnum=False
    if c.isdigit():
      isnum=True
    elif c=="." and nx.isdigit():
      isnum=True
    elif c=="-" and (nx.isdigit() or nx==".") and not (pv.isalpha() or pv.isdigit() or pv==")" or pv=="."):
      isnum=True
    if isnum:
      j=i+1
      while j<n and (s[j].isdigit() or (s[j]=="." and j+1<n and s[j+1].isdigit())):
        j+=1
      t=s[i:j]
      if lit:
        toks.append(t)
      else:
        toks.append("<n>")
        nums.append(t)
      i=j
      continue
    if c=="^":
      j=i+1
      while j<n and s[j].isdigit():
        j+=1
      toks.append(s[i:j])
      i=j
      continue
    if c.isalpha() or c=="@" or c=="'":
      j=i+1
      while j<n and (s[j].isalpha() or s[j].isdigit() or s[j]=="'"):
        j+=1
      toks.append(s[i:j])
      i=j
      continue
    if (c=="<" or c==">" or c=="!") and nx=="=":
      toks.append(c+"=")
      i+=2
      continue
    toks.append(c)
    i+=1
  return toks,nums

def detok(toks):
  out=""
  for t in toks:
    if out=="":
      out=t
    elif t in (".",",","?","!",":",";",")","%") or t[0]=="^":
      out+=t
    elif out[-1]=="(" or out[-1]=="^" or (out[-1]=="," and len(out)>1 and out[-2].isdigit() and t.isdigit() and len(t)==3):
      out+=t
    elif t=="(" and len(out)>0 and out[-1] in "pbne" and (len(out)<2 or not out[-2].isalpha()):
      out+=t
    else:
      out+=" "+t
  return out

# ---------- calculator tools ----------
def fmt(x):
  if x!=x:
    return "?"
  r=round(x)
  if abs(x-r)<1e-6*max(1.0,abs(x)) and abs(x)<1e9:
    return str(int(r))
  if abs(x)<0.001:
    return "%.3g"%x
  s="%.4f"%x
  s=s.rstrip("0").rstrip(".")
  if s=="-0":
    s="0"
  return s

def ncr(n,r):
  if r<0 or r>n:
    return 0
  r=min(r,n-r)
  v=1
  for i in range(r):
    v=v*(n-i)//(i+1)
  return v

def bpd(n,p,r):
  if r<0 or r>n:
    return 0.0
  return ncr(n,r)*(p**r)*((1-p)**(n-r))

def bcd(n,p,r):
  t=0.0
  for i in range(0,int(r)+1):
    t+=bpd(n,p,i)
  return min(1.0,t)

def phi(z):
  # normal cdf (Abramowitz-Stegun 7.1.26)
  x=abs(z)/math.sqrt(2)
  t=1/(1+0.3275911*x)
  y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-0.284496736)*t+0.254829592)*t*math.exp(-x*x)
  if z<0:
    return (1-y)/2
  return (1+y)/2

def calc(raw):
  s=" "+raw.lower()+" "
  for a,b in (("divided by","/"),(" times ","*"),(" x ","*"),(" plus ","+"),(" minus ","-"),(" squared","^2"),(" cubed","^3"),("square root of","r"),("sqrt","r"),("root","r"),(" over ","/")):
    s=s.replace(a,b)
  best=""
  e=""
  for c in s+"#":
    if c in "0123456789.+-*/()^r ":
      e+=c
    else:
      hasd=False
      for d in e:
        if d.isdigit():
          hasd=True
      if hasd and len(e.strip())>len(best):
        best=e.strip()
      e=""
  e=best.replace(" ","")
  pos=[0]
  def pk():
    if pos[0]<len(e):
      return e[pos[0]]
    return ""
  def atom():
    c=pk()
    if c=="(":
      pos[0]+=1
      v=addx()
      if pk()==")":
        pos[0]+=1
      return v
    if c=="-":
      pos[0]+=1
      return -powx()
    if c=="r":
      pos[0]+=1
      return math.sqrt(powx())
    j=pos[0]
    while pk()!="" and (pk().isdigit() or pk()=="."):
      pos[0]+=1
    return float(e[j:pos[0]])
  def powx():
    b=atom()
    if pk()=="^":
      pos[0]+=1
      return b**powx()
    return b
  def mulx():
    v=powx()
    while pk()=="*" or pk()=="/":
      o=pk()
      pos[0]+=1
      w=powx()
      if o=="*":
        v=v*w
      else:
        v=v/w
    return v
  def addx():
    v=mulx()
    while pk()=="+" or pk()=="-":
      o=pk()
      pos[0]+=1
      w=mulx()
      if o=="+":
        v=v+w
      else:
        v=v-w
    return v
  try:
    return fmt(addx())
  except:
    return "?"

def cap(s):
  out=""
  up=True
  n=len(s)
  for i in range(n):
    c=s[i]
    if up and c.isalpha():
      out+=c.upper()
      up=False
    else:
      out+=c
    if c in ".?!" and i+1<n and s[i+1]==" ":
      up=True
  out=" "+out+" "
  for a,b in ((" i "," I "),(" i'm "," I'm "),(" i'd "," I'd "),(" i'll "," I'll "),(" i've "," I've ")):
    out=out.replace(a,b)
  return out.strip()

LEADW=(" "
  +"to what whats what's who whos who's where wheres where's when why how "
  +"is are was were does do did can could would should will you u your "
  +"know tell me hey hi um so please really just i i'm im am into enjoy "
  +"love like hate explain describe define give info information on think "
  +"thoughts opinion heard ever feel feeling fan of my name call ")
TRAILW=" is are was were mean means happen happened work works start started end ended begin please now today then too though lol good bad "
REFL=(("i","you"),("me","you"),("my","your"),("am","are"),("i'm","you're"),("im","you're"),("mine","yours"),("myself","yourself"),("your","my"),("yours","mine"),("you're","I'm"))

def topic(raw,mode):
  s=" "+raw.lower()+" "
  for c in "?!.,;:()":
    s=s.replace(c," ")
  if mode==0:
    i=s.find(" favourite ")
    if i>=0:
      s=s[i:]
    for k in (" about "," think of "," fan of "," heard of "," capital of "," opinion on "," thoughts on "," opinion of "):
      i=s.rfind(k)
      if i>=0:
        s=s[i+len(k)-1:]
        break
  ws=s.split()
  while len(ws)>0 and (" "+ws[0]+" ") in LEADW:
    ws.pop(0)
  while len(ws)>0 and (" "+ws[-1]+" ") in TRAILW:
    ws.pop()
  ws=ws[:6]
  out=[]
  for x in ws:
    y=x
    for a,b in REFL:
      if x==a:
        y=b
    out.append(y)
  if len(out)==0:
    return "that"
  if mode==2:
    o2=[]
    for x in out:
      o2.append(x[0].upper()+x[1:])
    return " ".join(o2)
  return " ".join(out)

