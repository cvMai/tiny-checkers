import json,os,urllib.request as q
DD=((1,-1),(1,1),(-1,-1),(-1,1))
def nb(s,d):
 r=s//4;f=(s%4)*2+r%2;dr,df=DD[d];r1,f1=r+dr,f+df
 if r1&~7 or f1&~7:return (-1,-1)
 r2,f2=r+2*dr,f+2*df
 return (r1*4+f1//2,r2*4+f2//2 if 0<=r2<8 and 0<=f2<8 else -1)
R={1:(0,1),-1:(2,3),2:(0,1,2,3),-2:(0,1,2,3)}
PM=[x-40 for x in b".,,.****,--,02205885>BB>LHHL(((("]
PK=[x-40 for x in b"(,,(,00,,040.484484.040,,00,(,,("]
def pv(p,i):
 if p>0:return (100+PM[i]) if p==1 else 300+PK[i]
 return (-100-PM[31-i]) if p==-1 else -300-PK[31-i]
B=[0]*32;S=[0]
def crw(p,s):return 2 if p==1 and s>=28 else -2 if p==-1 and s<4 else p
def caps(s,p,out,path,capt):
 for d in R[p]:
  mid,land=nb(s,d)
  if land<0:continue
  mp=B[mid]
  if not mp or (mp>0)==(p>0) or B[land]:continue
  B[s]=0;B[mid]=0;np=crw(p,land)
  B[land]=np;d0=pv(np,land)-pv(p,s)-pv(mp,mid);S[0]+=d0
  path.append(land);capt.append((mid,mp))
  if np!=p:out.append((tuple(path),tuple(capt)))
  else:
   n0=len(out);caps(land,np,out,path,capt)
   if len(out)==n0:out.append((tuple(path),tuple(capt)))
  path.pop();capt.pop()
  B[s]=p;B[mid]=mp;B[land]=0;S[0]-=d0
def ck(m):return sum(50*abs(B[c[0]])+50 for c in m[1])
def gen(side):
 out=[]
 for s in range(32):
  p=B[s]
  if p and (p>0)==(side>0):caps(s,p,out,[s],[])
 if out:return out
 for s in range(32):
  p=B[s]
  if p and (p>0)==(side>0):
   for d in R[p]:
    n=nb(s,d)[0]
    if n>=0 and not B[n]:out.append(((s,n),()))
 return out
def do(m):
 path,capt=m;p=B[path[0]];B[path[0]]=0
 for mid,mp in capt:B[mid]=0
 np=crw(p,path[-1])
 B[path[-1]]=np
 dl=pv(np,path[-1])-pv(p,path[0])-sum(pv(mp,mid) for mid,mp in capt)
 S[0]+=dl
 return (p,capt,dl)
def undo(m,st):
 p,capt,dl=st;path=m[0]
 B[path[-1]]=0;B[path[0]]=p
 for mid,mp in capt:B[mid]=mp
 S[0]-=dl
TT={};N=[0];CAP=[0];AB=[False]
def qs(side,alpha,beta):
 moves=gen(side)
 if not moves:return -100000
 if not moves[0][1]:return side*S[0]
 N[0]+=1
 if N[0]>CAP[0]:AB[0]=True;return side*S[0]
 best=-9e9
 moves.sort(key=ck,reverse=True)
 for m in moves:
  st=do(m);v=-qs(-side,-beta,-alpha);undo(m,st)
  if AB[0]:return best if best>-10**9 else side*S[0]
  if v>best:best=v
  if v>alpha:alpha=v
  if alpha>=beta:break
 return best
def search(side,depth,alpha,beta,ncap):
 if ncap>=40:return 0
 if depth<=0:return qs(side,alpha,beta)
 N[0]+=1
 if N[0]>CAP[0]:AB[0]=True;return side*S[0]
 key=(tuple(B),side,depth)
 hit=TT.get(key)
 moves=gen(side)
 if not moves:return -100000
 moves.sort(key=ck,reverse=True)
 if hit in moves:moves.remove(hit);moves.insert(0,hit)
 best=-9e9;bm=None
 for m in moves:
  st=do(m);v=-search(-side,depth-1,-beta,-alpha,0 if m[1] else ncap+1);undo(m,st)
  if AB[0]:return best if best>-10**9 else side*S[0]
  if v>best:best=v;bm=m
  if v>alpha:alpha=v
  if alpha>=beta:break
 if not AB[0]:TT[key]=bm
 return best
def choose(pos,legal):
 a=pos.split();side=1 if a[1]=="b" else -1;ncap=int(a[2])
 B[:]=[{98:1,66:2,119:-1,87:-2}.get(c,0) for c in a[0].encode()]
 S[0]=sum(pv(p,i) for i,p in enumerate(B) if p)
 moves=gen(side)
 if len(moves)==1:best=moves[0]
 else:
  pieces=sum(x!=0 for x in B)
  CAP[0]=(26000,10000,5200,3800)[(pieces>6)+(pieces>10)+(pieces>16)]
  best=moves[0];N[0]=0
  for depth in range(2,15,2):
   AB[0]=False
   if N[0]>=CAP[0]:break
   cur=None;curv=-9e18;alpha=-9e9
   moves.sort(key=ck,reverse=True)
   for m in moves:
    st=do(m);v=-search(-side,depth-1,-9e9,-alpha,0 if m[1] else ncap+1);undo(m,st)
    if AB[0]:break
    if v>curv:curv=v;cur=m
    if v>alpha:alpha=v
   if cur is not None and not AB[0]:best=cur;moves.remove(cur);moves.insert(0,cur)
   else:break
 mv="".join(chr(97+(s%4)*2+(s//4)%2)+str(s//4+1) for s in best[0])
 return mv if mv in legal else next((L for L in legal if L[:2]==mv[:2] and L[-2:]==mv[-2:]),legal[0])
def post(p,b):
 with q.urlopen(q.Request(os.environ["MAKEFUN_ENV_URL"]+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})) as r:return json.load(r)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})