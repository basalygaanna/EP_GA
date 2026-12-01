import numpy as np
import matplotlib.pyplot as plt
import csv

# ============ ПАРАМЕТРЫ ============
D = 10
BOUNDS = (-600, 600)
POP_SIZE = 50
GENERATIONS = 200
CROSSOVER_PROB = 0.8
MUTATION_PROB = 0.1
MUTATION_SIGMA = 50.0
TOURNAMENT_SIZE = 3
ELITE_SIZE = 2


# ============ ФУНКЦИЯ ГРИВАНКА ============
def griewank(x):
    sum_part = np.sum(x ** 2) / 4000.0
    prod_part = np.prod(np.cos(x / np.sqrt(np.arange(1, len(x) + 1))))
    return 1.0 + sum_part - prod_part


# ============ ИНИЦИАЛИЗАЦИЯ ============
def init_population(pop_size, d, bounds):
    low, high = bounds
    return np.random.uniform(low, high, size=(pop_size, d))


# ============ СЕЛЕКЦИЯ ============
def tournament_selection(pop, fitness, k=3):
    idx = np.random.choice(len(pop), size=k, replace=False)
    best = idx[np.argmin(fitness[idx])]
    return pop[best]


# ============ КРОССОВЕР ============
def arithmetic_crossover(p1, p2):
    alpha = np.random.rand()
    return alpha * p1 + (1 - alpha) * p2


# ============ МУТАЦИЯ ============
def gaussian_mutation(child, prob, sigma):
    mask = np.random.rand(len(child)) < prob
    child[mask] += np.random.normal(0, sigma, size=np.sum(mask))
    return child


# ============ ГРАНИЦЫ ============
def clip_bounds(x, bounds):
    return np.clip(x, bounds[0], bounds[1])


# ============ ГЕНЕТИЧЕСКИЙ АЛГОРИТМ ============
def genetic_algorithm(seed=None, pop_size=POP_SIZE, generations=GENERATIONS,
                      crossover_prob=CROSSOVER_PROB,
                      mutation_prob=MUTATION_PROB,
                      mutation_sigma=MUTATION_SIGMA, verbose=False):
    if seed is not None:
        np.random.seed(seed)

    pop = init_population(pop_size, D, BOUNDS)
    fitness = np.array([griewank(ind) for ind in pop])

    best_history = []
    mean_history = []

    for gen in range(generations):
        # Элитизм
        elite_idx = np.argsort(fitness)[:ELITE_SIZE]
        elites = pop[elite_idx].copy()

        new_pop = list(elites)

        # Пока не набрали популяцию
        while len(new_pop) < pop_size:
            # Селекция
            p1 = tournament_selection(pop, fitness, TOURNAMENT_SIZE)
            p2 = tournament_selection(pop, fitness, TOURNAMENT_SIZE)

            # Кроссовер
            if np.random.rand() < crossover_prob:
                child = arithmetic_crossover(p1, p2)
            else:
                child = p1.copy()

            # Мутация
            child = gaussian_mutation(child, mutation_prob, mutation_sigma)

            # Границы
            child = clip_bounds(child, BOUNDS)

            new_pop.append(child)

        pop = np.array(new_pop)
        fitness = np.array([griewank(ind) for ind in pop])

        best_history.append(np.min(fitness))
        mean_history.append(np.mean(fitness))

        if verbose and gen % 50 == 0:
            print(
                f"Gen {gen}: best={np.min(fitness):.6f}, mean={np.mean(fitness):.6f}")

    best_idx = np.argmin(fitness)
    return pop[best_idx], fitness[best_idx], best_history, mean_history


# ============ СЛУЧАЙНЫЙ ПОИСК ============
def random_search(seed=None, budget=10000):
    if seed is not None:
        np.random.seed(seed)

    best = None
    best_fit = np.inf

    for _ in range(budget):
        x = np.random.uniform(BOUNDS[0], BOUNDS[1], size=D)
        fit = griewank(x)
        if fit < best_fit:
            best_fit = fit
            best = x

    return best, best_fit


# ============ ЭКСПЕРИМЕНТ 1: 20 ЗАПУСКОВ ============
def run_experiment_1():
    print("=" * 60)
    print("ЭКСПЕРИМЕНТ 1: 20 независимых запусков ГА")
    print("=" * 60)

    results = []
    all_histories = []

    for seed in range(20):
        best_x, best_fit, best_hist, mean_hist = genetic_algorithm(seed=seed)
        results.append(best_fit)
        all_histories.append(best_hist)
        print(f"Seed {seed:2d}: best = {best_fit:.6f}")

    results = np.array(results)
    all_histories = np.array(all_histories)

    print("\n--- Статистика ---")
    print(f"Лучшее:   {np.min(results):.6f}")
    print(f"Среднее:  {np.mean(results):.6f}")
    print(f"Медиана:  {np.median(results):.6f}")
    print(f"Ст. откл: {np.std(results):.6f}")
    print(f"Худшее:   {np.max(results):.6f}")

    # Сохранение в CSV
    with open('results_ga.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['seed', 'best_fitness'])
        for i, r in enumerate(results):
            writer.writerow([i, r])

    # График сходимости
    plt.figure(figsize=(10, 6))
    mean_curve = np.mean(all_histories, axis=0)
    min_curve = np.min(all_histories, axis=0)
    max_curve = np.max(all_histories, axis=0)

    plt.plot(mean_curve, 'b-', label='Среднее по запускам')
    plt.fill_between(range(len(mean_curve)), min_curve, max_curve, alpha=0.3,
                     color='blue', label='Диапазон min-max')
    plt.xlabel('Поколение')
    plt.ylabel('Лучшее значение f(x)')
    plt.title('Сходимость ГА для функции Гриванка (d=10)')
    plt.legend()
    plt.grid(True)
    plt.yscale('log')
    plt.tight_layout()
    plt.savefig('convergence.png', dpi=150)
    plt.show()

    return results, all_histories


# ============ ЭКСПЕРИМЕНТ 2: СРАВНЕНИЕ КОНФИГУРАЦИЙ ============
def run_experiment_2():
    print("\n" + "=" * 60)
    print("ЭКСПЕРИМЕНТ 2: Сравнение конфигураций (меняем размер популяции)")
    print("=" * 60)
    print(
        f"{'Конфигурация':<20}{'Best':>12}{'Mean':>12}{'Median':>12}{'Std':>12}{'Worst':>12}")
    print("-" * 60)

    configs = [
        {"name": "Популяция 30", "pop_size": 30},
        {"name": "Популяция 50", "pop_size": 50},
        {"name": "Популяция 100", "pop_size": 100},
    ]

    for cfg in configs:
        results = []
        for seed in range(20):
            _, best_fit, _, _ = genetic_algorithm(seed=seed,
                                                  pop_size=cfg["pop_size"])
            results.append(best_fit)
        results = np.array(results)
        print(
            f"{cfg['name']:<20}{np.min(results):>12.6f}{np.mean(results):>12.6f}"
            f"{np.median(results):>12.6f}{np.std(results):>12.6f}{np.max(results):>12.6f}")


# ============ ЭКСПЕРИМЕНТ 3: СРАВНЕНИЕ С СЛУЧАЙНЫМ ПОИСКОМ ============
def run_experiment_3():
    print("\n" + "=" * 60)
    print("ЭКСПЕРИМЕНТ 3: Сравнение с случайным поиском")
    print("=" * 60)

    budget = 10000  # одинаковый бюджет для всех методов

    # --- ГА, популяция 50 ---
    ga50_results = []
    for seed in range(20):
        _, best_fit, _, _ = genetic_algorithm(seed=seed, pop_size=50)
        ga50_results.append(best_fit)
    ga50_results = np.array(ga50_results)

    # --- ГА, популяция 100 ---
    ga100_results = []
    for seed in range(20):
        _, best_fit, _, _ = genetic_algorithm(seed=seed, pop_size=100)
        ga100_results.append(best_fit)
    ga100_results = np.array(ga100_results)

    # --- Случайный поиск ---
    rs_results = []
    for seed in range(20):
        _, best_fit = random_search(seed=seed, budget=budget)
        rs_results.append(best_fit)
    rs_results = np.array(rs_results)

    # --- Сводная таблица ---
    print(
        f"\n{'Метод':<25}{'Best':>12}{'Mean':>12}{'Median':>12}{'Std':>12}{'Worst':>12}")
    print("-" * 85)

    def row(name, arr):
        print(f"{name:<25}{np.min(arr):>12.6f}{np.mean(arr):>12.6f}"
              f"{np.median(arr):>12.6f}{np.std(arr):>12.6f}{np.max(arr):>12.6f}")

    row("ГА (N=50)", ga50_results)
    row("ГА (N=100)", ga100_results)
    row("Случайный поиск", rs_results)

    # --- Относительное сравнение ---
    print("\n--- Относительное сравнение ---")
    print(
        f"Среднее ГА(N=50) / Среднее RS  = {np.mean(ga50_results) / np.mean(rs_results):.4f}")
    print(
        f"Среднее ГА(N=100) / Среднее RS = {np.mean(ga100_results) / np.mean(rs_results):.4f}")
    print(
        f"Во сколько раз ГА(N=50) лучше RS:  {np.mean(rs_results) / np.mean(ga50_results):.1f}x")
    print(
        f"Во сколько раз ГА(N=100) лучше RS: {np.mean(rs_results) / np.mean(ga100_results):.1f}x")


# ============ ЗАПУСК ============
if __name__ == "__main__":
    results_ga, histories = run_experiment_1()
    run_experiment_2()
    run_experiment_3()
