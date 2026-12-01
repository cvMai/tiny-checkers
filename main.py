import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
STEP=[];JUMP=[]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2
 st=[];jp=[]
 for dr,df in ((1,-1),(1,1),(-1,-1),(-1,1)):
  r1,f1=r+dr,f+df;r2,f2=r+2*dr,f+2*df
  n1=r1*4+f1//2 if 0<=r1<8 and 0<=f1<8 else -1
  n2=r2*4+f2//2 if 0<=r2<8 and 0<=f2<8 else -1
  st.append(n1);jp.append((n1,n2))
 STEP.append(st);JUMP.append(jp)
DIRS={1:(0,1),-1:(2,3),2:(0,1,2,3),-2:(0,1,2,3)}
# PST for black man by square index (rank0..7), white mirrored by 31-s
PM=[0,0,0,0, 2,2,2,2, 4,4,4,4, 7,9,9,7, 12,14,14,12, 20,24,24,20, 34,30,30,34, 0,0,0,0]
PK=[0,2,2,0, 2,6,6,2, 2,6,10,6, 4,10,14,10, 10,14,10,4, 6,10,6,2, 2,6,6,2, 0,2,2,0]
def gen(b,side):
 # returns list of moves: each move is (path tuple, captured tuple, new board list, crowned bool)
 caps=[]
 for s in range(32):
  p=b[s]
  if p==0 or (p>0)!=(side>0): continue
  stack=[(s,s,b,p,(),())]  # cur, start, board, piece, path, captured
  # DFS captures
  def dfs(cur,board,piece,path,capt):
   found=False
   for d in DIRS[piece]:
    mid,land=JUMP[cur][d]
    if mid<0 or land<0: continue
    mp=board[mid]
    if mp==0 or (mp>0)==(piece>0) or board[land]!=0: continue
    nb=board[:];nb[cur]=0;nb[mid]=0
    npiece=piece;crown=False
    if piece==1 and land>=28: npiece=2;crown=True
    elif piece==-1 and land<4: npiece=-2;crown=True
    nb[land]=npiece
    npath=path+(land,);ncapt=capt+(mid,)
    if crown:
     caps.append(( (s,)+npath, ncapt, nb));found=True
    else:
     before=len(caps)
     dfs(land,nb,npiece,npath,ncapt)
     if len(caps)==before:
      caps.append(((s,)+npath,ncapt,nb))
     found=True
   return found
  dfs(s,b,p,(s,),())
 if caps: return caps
 moves=[]
 for s in range(32):
  p=b[s]
  if p==0 or (p>0)!=(side>0): continue
  for d in DIRS[p]:
   n=STEP[s][d]
   if n<0 or b[n]!=0: continue
   nb=b[:];nb[s]=0;np=p
   if p==1 and n>=28: np=2
   elif p==-1 and n<4: np=-2
   nb[n]=np
   moves.append(((s,n),(),nb))
 return moves
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p==1: s+=100+PM[i]
  elif p==2: s+=290+PK[i]
  elif p==-1: s-=100+PM[31-i]
  elif p==-2: s-=290+PK[31-i]
 return s
TT={}
NODES=[0];CAP=[15000];ABORT=[False]
def qs(b,side,alpha,beta,ply):
 NODES[0]+=1
 if NODES[0]>CAP[0]: ABORT[0]=True; return side*ev(b)
 moves=gen(b,side)
 # if captures exist gen returns only captures; detect capture by path jump
 if not moves: return -100000+ply
 if abs(moves[0][0][1]-moves[0][0][0]) in (7,9) or (len(moves[0][0])>1 and abs((moves[0][0][1]//4)-(moves[0][0][0]//4))==2):
  pass
 else:
  return side*ev(b)
 best=-10**9
 for path,capt,nb in sorted(moves,key=lambda m:-len(m[1])):
  v=-qs(nb,-side,-beta,-alpha,ply+1)
  if ABORT[0]: return side*ev(b)
  if v>best: best=v
  if v>alpha: alpha=v
  if alpha>=beta: break
 return best
def search(b,side,depth,alpha,beta,ply):
 if ABORT[0]: return side*ev(b)
 if depth<=0: return qs(b,side,alpha,beta,ply)
 NODES[0]+=1
 if NODES[0]>CAP[0]: ABORT[0]=True; return side*ev(b)
 key=(bytes([x+2 for x in b]),side,depth)
 hit=TT.get(key)
 if hit is not None: return hit
 moves=gen(b,side)
 if not moves:
  v=-100000+ply; return v
 # order: captures first by captured value, then promotions
 def mk(m):
  return (len(m[1]), sum(3 if abs(b[c])==2 else 1 for c in m[1]))
 moves.sort(key=mk,reverse=True)
 best=-10**9
 for path,capt,nb in moves:
  v=-search(nb,-side,depth-1,-beta,-alpha,ply+1)
  if ABORT[0]: return best if best>-10**9 else side*ev(b)
  if v>best: best=v
  if v>alpha: alpha=v
  if alpha>=beta: break
 if not ABORT[0] and ply>0: TT[key]=best
 return best
def choose(pos,legal):
 parts=pos.split();chars=parts[0];side=1 if parts[1]=="b" else -1
 mp={'.':0,'b':1,'B':2,'w':-1,'W':-2}
 b=[mp[c] for c in chars]
 moves=gen(b,side)
 if len(moves)==1: cand=moves
 else:
  pieces=sum(1 for x in b if x)
  CAP[0]=60000 if pieces<=6 else 20000 if pieces<=10 else 14000
  best=None;bestv=-10**18
  # iterative deepening
  result=None
  for depth in (4,6,8,10,12):
   NODES[0]=0;ABORT[0]=False
   cur=None;curv=-10**18;alpha=-10**9
   for m in moves:
    v=-search(m[2],-side,depth-1,-10**9,-alpha,1) if False else None
   # simpler: full window per move
   cur=None;curv=-10**18
   for m in moves:
    NODES[0]=0 if False else NODES[0]
    v=-search(m[2],-side,depth-1,-10**9,10**9,1)
    if ABORT[0]: break
    if v>curv: curv=v;cur=m
   if not ABORT[0] and cur is not None:
    result=cur
   else:
    break
   if depth>=10 and pieces>10: break
  cand=[result] if result else moves
 m=cand[0]
 def name(s): return F[(s%4)*2+(s//4)%2]+str(s//4+1)
 mv="".join(name(s) for s in m[0])
 if mv not in legal:
  # fallback: match by start/end in legal with same first/last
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
