import json,csv,random,statistics,sys
from pathlib import Path
from .model import Problem
from .ga import run_ga
ROOT=Path(__file__).resolve().parents[1]

def main():
 cfg=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
 problem=Problem.from_csv(ROOT/'data',cfg)
 rows=[]; best=None; histories={}
 methods=[('repair','uniform'),('repair','one_point'),('penalty','uniform'),('penalty','one_point')]
 for mi,(constraint,cross) in enumerate(methods):
  vals=[]
  for r in range(cfg['runs']):
   result=run_ga(problem,cfg,cfg['seed']+mi*1000+r,constraint,cross)
   histories[f'{constraint}_{cross}_{r+1}']=result.pop('history')
   vals.append(result); rows.append(result)
   if result['feasible'] and (best is None or result['utility']>best['utility']): best=result
  print(constraint,cross,'best/mean/median/std/worst',max(x['utility'] for x in vals),round(statistics.mean(x['utility'] for x in vals),2),statistics.median(x['utility'] for x in vals),round(statistics.pstdev(x['utility'] for x in vals),2),min(x['utility'] for x in vals))
 # Случайный допустимый поиск с тем же числом оценок, что population*generations.
 rr=random.Random(cfg['seed']+99999); feasible=[]
 for _ in range(cfg['population']*cfg['generations']):
  x=[rr.randrange(2) for _ in range(problem.n)]; x=problem.repair(x); m=problem.evaluate(x)
  if m['feasible']: feasible.append(m)
 if feasible:
  rows.append({'seed':cfg['seed']+99999,'constraint':'baseline','crossover':'random_repair','bits':'','history':[],**max(feasible,key=lambda z:z['utility'])})
 with open(ROOT/'results/runs.csv','w',newline='',encoding='utf-8-sig') as f:
  fields=['seed','constraint','crossover','bits','utility','cost','power','conflicts','over_budget','over_power','feasible','count']; w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows([{k:v for k,v in x.items() if k in fields} for x in rows])
 summary=[]
 for key in ['repair_uniform','repair_one_point','penalty_uniform','penalty_one_point']:
  a=[x['utility'] for x in rows if x['constraint']+'_'+x['crossover']==key]
  summary.append({'method':key,'best':max(a),'mean':statistics.mean(a),'median':statistics.median(a),'std':statistics.pstdev(a),'worst':min(a)})
 if feasible:
  a=[x['utility'] for x in feasible];summary.append({'method':'random_repair_baseline','best':max(a),'mean':statistics.mean(a),'median':statistics.median(a),'std':statistics.pstdev(a),'worst':min(a)})
 with open(ROOT/'results/summary.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=summary[0].keys());w.writeheader();w.writerows(summary)
 if best:
  selected=[it for it,b in zip(problem.items,map(int,best['bits'])) if b]
  with open(ROOT/'results/best_equipment.csv','w',newline='',encoding='utf-8-sig') as f:
   w=csv.writer(f);w.writerow(['id','name','category','cost','power','utility']);w.writerows([[i.id,i.name,i.category,i.cost,i.power,i.utility] for i in selected])
  (ROOT/'results/best_solution.json').write_text(json.dumps({k:v for k,v in best.items() if k!='history'},ensure_ascii=False,indent=2),encoding='utf-8')
 # convergence history
 try:
  import matplotlib.pyplot as plt
  plt.figure(figsize=(9,5))
  for name in ['repair_uniform_1','repair_one_point_1','penalty_uniform_1','penalty_one_point_1']:
   if name in histories: plt.plot(histories[name],label=name)
  plt.xlabel('Поколение');plt.ylabel('Fitness');plt.title('Сходимость генетического алгоритма');plt.legend();plt.tight_layout();plt.savefig(ROOT/'plots/convergence.png',dpi=160);plt.close()
  plt.figure(figsize=(9,5));plt.bar([x['method'] for x in summary],[x['mean'] for x in summary]);plt.ylabel('Средняя полезность');plt.xticks(rotation=20,ha='right');plt.tight_layout();plt.savefig(ROOT/'plots/comparison.png',dpi=160);plt.close()
 except ImportError: print('matplotlib не установлен: графики пропущены')
 print('Готово. Результаты: results/')
if __name__=='__main__': main()
