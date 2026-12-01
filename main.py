import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
STEP=[];JUMP=[]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2;st=[];jp=[]
 for dr,df in ((1,-1),(1,1),(-1,-1),(-1,1)):
  r1,f1=r+dr,f+df;r2,f2=r+2*dr,f+2*df
  st.append(r1*4+f1//2 if 0<=r1<8 and 0<=f1<8 else -1)
  jp.append((r1*4+f1//2 if 0<=r1<8 and 0<=f1<8 else -1, r2*4+f2//2 if 0<=r2<8 and 0<=f2<8 else -1))
 STEP.append(st);JUMP.append(jp)
DIRS={1:(0,1),-1:(2,3),2:(0,1,2,3),-2:(0,1,2,3)}
PM=[6,4,4,6, 2,2,2,2, 4,5,5,4, 8,10,10,8, 13,16,16,13, 22,26,26,22, 36,32,32,36, 0,0,0,0]
PK=[0,4,4,0, 4,8,8,4, 4,8,12,8, 6,12,16,12, 12,16,12,6, 8,12,8,4, 4,8,8,4, 0,4,4,0]
VAL={1:100,2:300,-1:-100,-2:-300}
def pval(p,i):
 if p==1: return 100+PM[i]
 if p==2: return 300+PK[i]
 if p==-1: return -100-PM[31-i]
 return -300-PK[31-i]
B=[0]*32;S=[0]
def caps_from(s,p,out,path,capt):
 # board currently has p at s (during recursion, intermediate squares vacated properly by caller)
 found=False
 for d in DIRS[p]:
  mid,land=JUMP[s][d]
  if mid<0 or land<0: continue
  mp=B[mid]
  if mp==0 or (mp>0)==(p>0) or B[land]!=0: continue
  # make jump
  B[s]=0;B[mid]=0
  crown=(p==1 and land>=28) or (p==-1 and land<4)
  np=2 if p==1 and crown else -2 if p==-1 and crown else p
  B[land]=np;S[0]+=pval(np,land)-pval(p,s)-pval(mp,mid)
  path.append(land);capt.append((mid,mp))
  if crown:
   out.append((tuple(path),tuple(capt)));found=True
  else:
   before=len(out)
   caps_from(land,np,out,path,capt)
   if len(out)==before: out.append((tuple(path),tuple(capt)))
   found=True
  path.pop();capt.pop()
  B[s]=p;B[mid]=mp;B[land]=0;S[0]-=pval(np,land)-pval(p,s)-pval(mp,mid)
 return found
def gen(side):
 out=[]
 for s in range(32):
  p=B[s]
  if p and (p>0)==(side>0):
   caps_from(s,p,out,[s],[])
 if out: return out
 for s in range(32):
  p=B[s]
  if p and (p>0)==(side>0):
   for d in DIRS[p]:
    n=STEP[s][d]
    if n>=0 and B[n]==0: out.append(((s,n),()))
 return out
def do(m):
 path,capt=m;p=B[path[0]]
 B[path[0]]=0
 for mid,mp in capt: B[mid]=0
 crown=(p==1 and path[-1]>=28) or (p==-1 and path[-1]<4)
 np=2 if p==1 and crown else -2 if p==-1 and crown else p
 B[path[-1]]=np
 delta=pval(np,path[-1])-pval(p,path[0])-sum(pval(mp,mid) for mid,mp in capt)
 S[0]+=delta
 return (p,capt,delta)
def undo(m,st):
 p,capt,delta=st;path=m[0]
 B[path[-1]]=0;B[path[0]]=p
 for mid,mp in capt: B[mid]=mp
 S[0]-=delta
TT={};N=[0];CAP=[9000];AB=[False]
def qs(side,alpha,beta,ply,ncap):
 if ncap>=40: return 0
 moves=gen(side)
 if not moves: return -100000+ply
 iscap=len(moves[0][1])>0
 stand=side*S[0]
 if not iscap: return stand
 N[0]+=1
 if N[0]>CAP[0]: AB[0]=True;return stand
 best=-10**9
 for m in sorted(moves,key=lambda m:-sum(abs(VAL[B[c[0]]]) for c in m[1])):
  st=do(m);v=-qs(-side,-beta,-alpha,ply+1,0 if m[1] else ncap+1);undo(m,st)
  if AB[0]: return best if best>-10**9 else stand
  if v>best: best=v
  if v>alpha: alpha=v
  if alpha>=beta: break
 return best
def search(side,depth,alpha,beta,ply,ncap):
 if ncap>=40: return 0
 if depth<=0: return qs(side,alpha,beta,ply,ncap)
 N[0]+=1
 if N[0]>CAP[0]: AB[0]=True;return side*S[0]
 key=(tuple(B),side,depth,ncap//10)
 hit=TT.get(key)
 moves=gen(side)
 if not moves: return -100000+ply
 if hit is not None:
  moves.sort(key=lambda m:0 if m==hit else 1)
 def mk(m): return sum(abs(VAL[B[c[0]]]) for c in m[1])+(5 if (B[m[0][0]] in (1,-1) and (m[0][-1]>=28 or m[0][-1]<4)) else 0)
 moves.sort(key=mk,reverse=True)
 best=-10**9;bm=None
 for m in moves:
  st=do(m);v=-search(-side,depth-1,-beta,-alpha,ply+1,0 if m[1] else ncap+1);undo(m,st)
  if AB[0]: return best if best>-10**9 else side*S[0]
  if v>best: best=v;bm=m
  if v>alpha: alpha=v
  if alpha>=beta: break
 if not AB[0]: TT[key]=bm
 return best
def choose(pos,legal):
 parts=pos.split();side=1 if parts[1]=="b" else -1;ncap=int(parts[2]) if len(parts)>2 else 0
 mp={'.':0,'b':1,'B':2,'w':-1,'W':-2}
 for i,c in enumerate(parts[0]): B[i]=mp[c]
 S[0]=sum(pval(B[i],i) for i in range(32) if B[i])
 TT.clear()
 moves=gen(side)
 if len(moves)==1: best=moves[0]
 else:
  pieces=sum(1 for x in B if x)
  CAP[0]=38000 if pieces<=6 else 14500 if pieces<=10 else 7200 if pieces<=16 else 5200
  best=moves[0]
  N[0]=0
  for depth in (2,4,6,8,10,12,14):
   AB[0]=False
   if N[0]>=CAP[0]: break
   cur=None;curv=-10**18;alpha=-10**9
   for m in sorted(moves,key=lambda m:-sum(abs(VAL[B[c[0]]]) for c in m[1])):
    st=do(m);v=-search(-side,depth-1,-10**9,-alpha,1,0 if m[1] else ncap+1);undo(m,st)
    if AB[0]: break
    if v>curv: curv=v;cur=m
    if v>alpha: alpha=v
   if cur is not None and not AB[0]: best=cur;moves.remove(cur);moves.insert(0,cur)
   else: break
 def name(s): return F[(s%4)*2+(s//4)%2]+str(s//4+1)
 mv="".join(name(s) for s in best[0])
 if mv not in legal:
  for L in legal:
   if L[:2]==mv[:2] and L[-2:]==mv[-2:]: return L
  return legal[0]
 return mv
def post(path,body):
 req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(req) as r: return json.load(r)
 except urllib.error.HTTPError as e: sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")
while True:
 g=post("/game",{})
 if g["status"]=="done": break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print("done",file=sys.stderr)
