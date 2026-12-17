import os,sys
sys.setrecursionlimit(10000)

def greedy_ub(adj,m):
    best=m
    for trial in range(6):
        alive=(1<<m)-1; cnt=0
        while True:
            ch=True
            while ch:
                ch=False; mm=alive
                while mm:
                    l=mm&-mm; v=l.bit_length()-1; mm^=l
                    if (alive>>v)&1 and not (adj[v]&alive): alive&=~l; ch=True
            if not alive: break
            bv=-1;bs=-10**9; mm=alive
            while mm:
                l=mm&-mm; v=l.bit_length()-1; mm^=l
                dg=bin(adj[v]&alive).count('1')
                if trial==0: s=dg*1000000-v
                elif trial==1: s=dg*1000000+v
                elif trial==2: s=dg*1000000+((v*2654435761>>7)&0xfffff)
                elif trial==3: s=dg*1000000+((v*40503)&0xfffff)
                elif trial==4: s=dg*1000000-((v*97)%1000)
                else: s=dg*1000000+((v*31)%997)
                if s>bs: bs=s;bv=v
            cnt+=1; alive&=~(1<<bv)
        if cnt<best: best=cnt
    mm=(1<<m)-1; cnt=0
    while mm:
        l=mm&-mm; v=l.bit_length()-1; nb=adj[v]&mm
        if not nb: mm&=~l; continue
        w=(nb&-nb).bit_length()-1; cnt+=2; mm&=~(1<<v); mm&=~(1<<w)
    return min(best,cnt)

def matching_lb(adj,alive):
    cnt=0; a=alive
    while a:
        l=a&-a; v=l.bit_length()-1; nb=adj[v]&a
        if not nb: a^=l; continue
        w=(nb&-nb).bit_length()-1; cnt+=1; a&=~(1<<v); a&=~(1<<w)
    return cnt

def solve_g(adj,m):
    best=[greedy_ub(adj,m)]
    def rec(alive,cost):
        while True:
            if cost>=best[0]: return
            applied=False; mm=alive
            while mm:
                l=mm&-mm; v=l.bit_length()-1; mm^=l
                if not ((alive>>v)&1): continue
                nb=adj[v]&alive; d=bin(nb).count('1')
                if d==0: alive&=~l
                elif d==1:
                    u=(nb&-nb).bit_length()-1
                    cost+=1; alive&=~(1<<u); alive&=~l; applied=True; break
            if applied:
                if cost>=best[0]: return
                continue
            if not alive:
                if cost<best[0]: best[0]=cost
                return
            break
        if cost+matching_lb(adj,alive)>=best[0]: return
        bv=-1;bd=-1;mm=alive
        while mm:
            l=mm&-mm; v=l.bit_length()-1; mm^=l
            d=bin(adj[v]&alive).count('1')
            if d>bd: bd=d;bv=v
        nb=adj[bv]&alive
        rec(alive&~(1<<bv),cost+1)
        rec(alive&~(1<<bv)&~nb,cost+bd)
    rec((1<<m)-1,0)
    return best[0]

def mvc_comp(adj,comp):
    m=len(comp)
    if m<=1: return 0
    idx={v:i for i,v in enumerate(comp)}
    g=[0]*m
    for i,v in enumerate(comp):
        nb=adj[v]; mm=0
        for u in comp:
            if nb>>u &1: mm|=1<<idx[u]
        g[i]=mm&~(1<<i)
    color=[-1]*m; color[0]=0; stack=[0]; bip=True
    while stack and bip:
        v=stack.pop(); nb=g[v]
        for u in range(m):
            if not (nb>>u &1): continue
            if color[u]==-1: color[u]=color[v]^1; stack.append(u)
            elif color[u]==color[v]: bip=False; break
    if bip and all(c>=0 for c in color):
        left=[i for i in range(m) if color[i]==0]; right=[i for i in range(m) if color[i]==1]
        ridx={v:i for i,v in enumerate(right)}
        match_r=[-1]*len(right)
        def try_k(u,vis):
            nb=g[u]
            for rv in right:
                if not (nb>>rv &1): continue
                ri=ridx[rv]
                if vis[ri]: continue
                vis[ri]=True
                if match_r[ri]==-1 or try_k(match_r[ri],vis):
                    match_r[ri]=u; return True
            return False
        left.sort(key=lambda u: bin(g[u]).count('1'))
        matching=0
        for u in left:
            if try_k(u,[False]*len(right)): matching+=1
        return matching
    return solve_g(g,m)

def solve_one(adj,n):
    verts=[v for v in range(n) if adj[v]]
    if not verts: return 0
    seen=[False]*n; total=0
    for s0 in verts:
        if seen[s0]: continue
        comp=[]; stack=[s0]; seen[s0]=True
        while stack:
            v=stack.pop(); comp.append(v); nb=adj[v]
            for u in verts:
                if not seen[u] and (nb>>u &1):
                    seen[u]=True; stack.append(u)
        total+=mvc_comp(adj,comp)
    return total

def main():
    d=os.listdir("/input"); fn=d[0]
    data=open("/input/"+fn,"rb").read().split()
    it=iter(data)
    try: T=int(next(it))
    except StopIteration: return
    out=[]
    for _ in range(T):
        try: n=int(next(it)); m=int(next(it))
        except StopIteration: break
        adj=[0]*n
        for _i in range(m):
            try: u=int(next(it)); v=int(next(it))
            except StopIteration: break
            if 0<=u<n and 0<=v<n and u!=v:
                adj[u]|=1<<v; adj[v]|=1<<u
        out.append(str(solve_one(adj,n)))
    open("/output/"+(fn[:-3]+".out" if fn.endswith(".in") else fn+".out"),"w").write("\n".join(out)+("\n" if out else ""))

if __name__=="__main__": main()