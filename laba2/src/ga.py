import random
from .model import Problem

def crossover(a,b,kind,rng):
    n=len(a)
    if kind=='one_point':
        p=rng.randrange(1,n); return a[:p]+b[p:], b[:p]+a[p:]
    mask=[rng.randrange(2) for _ in range(n)]
    c=[a[i] if mask[i] else b[i] for i in range(n)]
    d=[b[i] if mask[i] else a[i] for i in range(n)]
    return c,d

def mutate(x,rate,rng):
    y=x[:]
    for i in range(len(y)):
        if rng.random()<rate: y[i]=1-y[i]
    return y

def run_ga(problem, cfg, seed, constraint='repair', cross='uniform'):
    rng=random.Random(seed); n=problem.n
    pop=[[rng.randrange(2) for _ in range(n)] for _ in range(cfg['population'])]
    if constraint=='repair': pop=[problem.repair(x) for x in pop]
    cache={}
    def fit(x):
        key=tuple(x)
        if key not in cache: cache[key]=problem.fitness(x,constraint,cfg['penalty_budget'],cfg['penalty_power'],cfg['penalty_conflict'])
        return cache[key]
    best=max(pop,key=fit); history=[]
    for _ in range(cfg['generations']):
        ranked=sorted(pop,key=fit,reverse=True); history.append(fit(ranked[0]))
        nxt=ranked[:cfg['elite']]
        while len(nxt)<cfg['population']:
            def select(): return max(rng.sample(pop,cfg['tournament']),key=fit)
            p1,p2=select(),select()
            if rng.random()<cfg['crossover_probability']: c1,c2=crossover(p1,p2,cross,rng)
            else: c1,c2=p1[:],p2[:]
            for child in (c1,c2):
                child=mutate(child,cfg['mutation_rate'],rng)
                if constraint=='repair': child=problem.repair(child)
                nxt.append(child)
                if len(nxt)>=cfg['population']: break
        pop=nxt
        cand=max(pop,key=fit)
        if fit(cand)>fit(best): best=cand
    m=problem.evaluate(best)
    return {'seed':seed,'constraint':constraint,'crossover':cross,'bits':''.join(map(str,best)),**m,'history':history}
