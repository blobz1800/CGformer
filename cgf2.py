# CGformer part 2: calculator tools
import math
from cgf1 import *
def tool(t,nums,raw):
  if t=="@calc":
    return calc(raw)
  if t=="@topic":
    return topic(raw,0)
  if t=="@rest":
    return topic(raw,1)
  if t=="@name":
    return topic(raw,2)
  L=[]
  for v in nums:
    L.append(float(v))
  k=len(L)
  try:
    if t=="@ncrs":
      return nums[0]+"c"+nums[2]
    if t=="@ncrx":
      return str(ncr(int(L[0]),int(L[1])))
    if t=="@bpdswap":
      return fmt(bpd(int(L[1]),L[0],int(L[2])))
    if t[:2]=="@n" and t[2:].isdigit():
      return nums[int(t[2:])-1]
    if t=="@count":
      return str(k)
    if t=="@sum":
      return fmt(sum(L))
    if t=="@mean":
      return fmt(sum(L)/k)
    S=sorted(L)
    if t=="@sorted":
      o=[]
      for v in S:
        o.append(fmt(v))
      return ", ".join(o)
    if t=="@median":
      if k%2:
        return fmt(S[k//2])
      return fmt((S[k//2-1]+S[k//2])/2)
    if t=="@mode":
      best=None
      bc=1
      for v in S:
        c=S.count(v)
        if c>bc:
          bc=c
          best=v
      if best is None:
        return "none (no value repeats)"
      return fmt(best)
    if t=="@min":
      return fmt(S[0])
    if t=="@max":
      return fmt(S[-1])
    if t=="@range":
      return fmt(S[-1]-S[0])
    if t=="@var" or t=="@sd":
      m=sum(L)/k
      v=0.0
      for x in L:
        v+=x*x
      v=v/k-m*m
      if t=="@sd":
        return fmt(math.sqrt(max(v,0)))
      return fmt(v)
    if t=="@smean":
      return fmt(L[1]/L[0])
    if t=="@svar" or t=="@ssd":
      v=L[2]/L[0]-(L[1]/L[0])**2
      if t=="@ssd":
        return fmt(math.sqrt(max(v,0)))
      return fmt(v)
    if t[:2]=="@b":
      n=int(L[0])
      p=L[1]
      if t=="@bmean":
        return fmt(n*p)
      if t=="@bvar":
        return fmt(n*p*(1-p))
      if t=="@bsd":
        return fmt(math.sqrt(n*p*(1-p)))
      r=int(L[2])
      if t=="@bpd":
        return fmt(bpd(n,p,r))
      if t=="@bcd":
        return fmt(bcd(n,p,r))
      if t=="@blt":
        return fmt(bcd(n,p,r-1))
      if t=="@bge":
        return fmt(1-bcd(n,p,r-1))
      if t=="@bgt":
        return fmt(1-bcd(n,p,r))
      if t=="@bncr":
        return str(ncr(n,r))
    if t[:2]=="@z" or t[:3]=="@nl" or t[:3]=="@ng" or t[:3]=="@nb":
      mu=L[0]
      sd=L[1]
      if t[-1]=="v":
        sd=math.sqrt(sd)
        t=t[:-1]
      if t=="@z":
        return fmt((L[2]-mu)/sd)
      if t=="@nlt":
        return fmt(phi((L[2]-mu)/sd))
      if t=="@ngt":
        return fmt(1-phi((L[2]-mu)/sd))
      if t=="@nbtw":
        return fmt(phi((L[3]-mu)/sd)-phi((L[2]-mu)/sd))
    if t=="@iqr":
      return fmt(L[1]-L[0])
    if t=="@lof":
      return fmt(L[0]-1.5*(L[1]-L[0]))
    if t=="@uof":
      return fmt(L[1]+1.5*(L[1]-L[0]))
    if t=="@strat1" or t=="@strat2":
      a=int(round(L[2]*L[0]/(L[0]+L[1])))
      if t=="@strat1":
        return str(a)
      return str(int(L[2])-a)
    if t=="@div12":
      return fmt(L[0]/L[1])
    if t=="@div21":
      return fmt(L[1]/L[0])
    if t=="@mul12":
      return fmt(L[0]*L[1])
    if t=="@add12":
      return fmt(L[0]+L[1])
    if t=="@sub12":
      return fmt(L[0]-L[1])
    if t=="@sub21":
      return fmt(L[1]-L[0])
    if t=="@union":
      return fmt(L[0]+L[1]-L[2])
    if t=="@reg":
      return fmt(L[0]+L[1]*L[2])
    if t=="@indep":
      if abs(L[0]*L[1]-L[2])<1e-6:
        return "which equals p(a and b), so a and b are independent"
      return "which is not "+fmt(L[2])+", so a and b are not independent"
    if t=="@pmcc":
      r=L[0]
      if abs(r)>1:
        return "impossible, r must be between -1 and 1"
      a=abs(r)
      if a<0.1:
        return "no linear correlation"
      w="weak"
      if a>=0.7:
        w="strong"
      elif a>=0.4:
        w="moderate"
      if r>0:
        return w+" positive correlation: as x increases, y tends to increase"
      return w+" negative correlation: as x increases, y tends to decrease"
    if t=="@hyp":
      pv=L[0]
      sg=L[1]
      if sg>=1:
        sg=sg/100
      if pv<sg:
        return fmt(pv)+" < "+fmt(sg)+", so reject h0. there is evidence to support h1"
      return fmt(pv)+" > "+fmt(sg)+", so do not reject h0. there is not enough evidence to support h1"
  except:
    return "?"
  return "?"

