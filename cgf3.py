# CGformer part 3: the transformer
import math
import cgformerw as w
try:
  import gc
except:
  gc=None

def clean():
  if gc:
    gc.collect()

D=w.D
NH=w.NH
DH=D//NH
F=w.F
CTX=w.CTX
VS=" "+" ".join(w.VOCAB)+" "
w.VOCAB=None
OFFS=[]
i=0
while True:
  OFFS.append(i+1)
  i=VS.find(" ",i+1)
  if i<0 or i>=len(VS)-1:
    break
OFFS.append(len(VS))
V=len(OFFS)-1
BOS=0
SEP=1
EOS=2
UNK=3
POW=[]
for k in range(-40,41):
  POW.append(2**(k/4))
HD=[]
for d in range(D):
  HD.append(d//DH)
SQ=1/math.sqrt(DH)

def word(k):
  return VS[OFFS[k]:OFFS[k+1]-1]

def wid(t):
  i=VS.find(" "+t+" ")
  if i<0:
    return UNK
  i+=1
  lo=0
  hi=V-1
  while lo<hi:
    m=(lo+hi)//2
    if OFFS[m]<i:
      lo=m+1
    else:
      hi=m
  return lo

def quant(x):
  # floats -> small ints (-127..127) + scale; ints never allocate memory
  m=1e-9
  for v in x:
    if v>m:
      m=v
    elif -v>m:
      m=-v
  s=m/127
  q=[]
  t=0
  for v in x:
    k=int(round(v/s))
    q.append(k)
    t+=k
  return q,s,t

def row(M,j,n):
  K=M[3]
  o=(j%K)*n
  r=M[0][j//K][o:o+n]
  sc=M[2]*POW[ord(M[1][j])-35]
  out=[]
  for ch in r:
    out.append((ord(ch)-63)*sc)
  return out

def mv(M,qx,nout,nin):
  q,s,t=qx
  off=63*t
  sc=M[1]
  base=M[2]*s
  out=[]
  j=0
  for chunk in M[0]:
    i=0
    a=0
    for ch in chunk:
      a+=q[i]*ord(ch)
      i+=1
      if i==nin:
        out.append((a-off)*base*POW[ord(sc[j])-35])
        j+=1
        i=0
        a=0
  return out

def norm(x):
  m=0.0
  for v in x:
    m+=v*v
  r=1/math.sqrt(m/len(x)+1e-5)
  out=[]
  for v in x:
    out.append(v*r)
  return out

def pack(v):
  # one char per value (-60..60), plus a scale
  m=1e-9
  for a in v:
    if a>m:
      m=a
    elif -a>m:
      m=-a
  sc=m/60
  cs=[]
  for a in v:
    cs.append(chr(64+int(round(a/sc))))
  return ("".join(cs),sc)

class Model:
  def __init__(self):
    self.reset()
  def reset(self):
    self.K=[]
    self.Vv=[]
    for l in w.LAY:
      self.K.append([])
      self.Vv.append([])
    self.t=0
    clean()
  def step(self,tok,want):
    clean()
    e=row(w.E,tok,D)
    p=row(w.P,self.t,D)
    x=[]
    for i in range(D):
      x.append(e[i]+p[i])
    NL=len(w.LAY)
    for li in range(NL):
      Wq,Wk,Wv,Wo,W1,W2=w.LAY[li]
      a=quant(norm(x))
      self.K[li].append(pack(mv(Wk,a,D,D)))
      self.Vv[li].append(pack(mv(Wv,a,D,D)))
      if li==NL-1 and want is None:
        break
      qf=mv(Wq,a,D,D)
      Ks=self.K[li]
      Vs=self.Vv[li]
      T=len(Ks)
      q,qs,qt=quant(qf)
      qh=[0]*NH
      for d in range(D):
        qh[HD[d]]+=q[d]
      # scores for every head at once, one pass over each key string
      S=[]
      for t in range(T):
        ks,kc=Ks[t]
        hs=[0]*NH
        d=0
        for ch in ks:
          hs[HD[d]]+=q[d]*ord(ch)
          d+=1
        f=kc*qs*SQ
        for h in range(NH):
          hs[h]=(hs[h]-64*qh[h])*f
        S.append(hs)
      att=[0]*D
      vmax=1e-9
      for t in range(T):
        if Vs[t][1]>vmax:
          vmax=Vs[t][1]
      for h in range(NH):
        mx=-1e30
        for t in range(T):
          if S[t][h]>mx:
            mx=S[t][h]
        tot=0.0
        for t in range(T):
          S[t][h]=math.exp(S[t][h]-mx)
          tot+=S[t][h]
        for t in range(T):
          S[t][h]=int(round(S[t][h]/tot*Vs[t][1]/vmax*4096))
      wsum=[0]*NH
      for t in range(T):
        vs=Vs[t][0]
        wt=S[t]
        for h in range(NH):
          wsum[h]+=wt[h]
        d=0
        for ch in vs:
          att[d]+=wt[HD[d]]*ord(ch)
          d+=1
      g=vmax/4096
      for d in range(D):
        att[d]=(att[d]-64*wsum[HD[d]])*g
      S=None
      o=mv(Wo,quant(att),D,D)
      for i in range(D):
        x[i]+=o[i]
      hdn=mv(W1,quant(norm(x)),F,D)
      for i in range(F):
        if hdn[i]<0:
          hdn[i]=0.0
      o=mv(W2,quant(hdn),D,F)
      for i in range(D):
        x[i]+=o[i]
      hdn=None
    self.t+=1
    if not want:
      return None
    f=norm(x)
    for i in range(D):
      f[i]*=w.GF[i]
    # score only the candidate words
    q,s,t=quant(f)
    off=63*t
    E=w.E
    K=E[3]
    base=E[2]*s
    res=[]
    for j in want:
      o=(j%K)*D
      r=E[0][j//K][o:o+D]
      a=0
      i=0
      for ch in r:
        a+=q[i]*ord(ch)
        i+=1
      res.append(((a-off)*base*POW[ord(E[1][j])-35],j))
    return res

