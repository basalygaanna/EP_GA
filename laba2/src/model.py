"""Модель задачи выбора оборудования лаборатории."""
from dataclasses import dataclass
import csv
from pathlib import Path

@dataclass(frozen=True)
class Item:
    id: int
    name: str
    category: str
    cost: int
    power: int
    utility: int

class Problem:
    def __init__(self, items, incompatible, budget, power_limit):
        self.items = items
        self.incompatible = set(tuple(sorted(p)) for p in incompatible)
        self.budget = budget
        self.power_limit = power_limit
        self.n = len(items)

    @classmethod
    def from_csv(cls, data_dir, config):
        with open(Path(data_dir)/'equipment.csv', encoding='utf-8-sig', newline='') as f:
            items = [Item(int(r['id']), r['name'], r['category'], int(r['cost']), int(r['power']), int(r['utility'])) for r in csv.DictReader(f)]
        with open(Path(data_dir)/'compatibility.csv', encoding='utf-8-sig', newline='') as f:
            pairs = [(int(r['item_a']), int(r['item_b'])) for r in csv.DictReader(f)]
        return cls(items, pairs, config['budget'], config['power_limit'])

    def evaluate(self, bits):
        chosen = [i for i,b in enumerate(bits) if b]
        cost = sum(self.items[i].cost for i in chosen)
        power = sum(self.items[i].power for i in chosen)
        utility = sum(self.items[i].utility for i in chosen)
        ids = {self.items[i].id for i in chosen}
        conflicts = sum(a in ids and b in ids for a,b in self.incompatible)
        violations = max(0,cost-self.budget) + max(0,power-self.power_limit)
        feasible = cost <= self.budget and power <= self.power_limit and conflicts == 0
        return {'utility':utility,'cost':cost,'power':power,'conflicts':conflicts,'over_budget':max(0,cost-self.budget),'over_power':max(0,power-self.power_limit),'feasible':feasible,'count':len(chosen)}

    def fitness(self, bits, method='repair', penalty_budget=2, penalty_power=4, penalty_conflict=250):
        m=self.evaluate(bits)
        if method=='repair': return m['utility'] if m['feasible'] else m['utility']-10000
        return m['utility']-penalty_budget*m['over_budget']-penalty_power*m['over_power']-penalty_conflict*m['conflicts']

    def repair(self, bits):
        x=list(map(int,bits))
        while True:
            m=self.evaluate(x)
            if m['feasible']: return x
            chosen=[i for i,b in enumerate(x) if b]
            if not chosen: return x
            ids={self.items[i].id for i in chosen}
            conflicted=set()
            for a,b in self.incompatible:
                if a in ids and b in ids:
                    conflicted.update(i for i in chosen if self.items[i].id in (a,b))
            candidates=list(conflicted) if conflicted else chosen
            # Удаляем наименее выгодный объект с учётом потребления ресурсов.
            def score(i):
                it=self.items[i]
                return it.utility/(1+it.cost/self.budget+it.power/self.power_limit)
            x[min(candidates,key=score)]=0
