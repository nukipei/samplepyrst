import itertools
import random
import time
from collections.abc import Callable

import pytest
from samplepyrst import solve

TIME_MATRIX = [
    [0, 2451, 713, 1018, 1631, 1374, 2408, 213, 2571, 875, 1420, 2145, 1972],
    [2451, 0, 1745, 1524, 831, 1240, 959, 2596, 403, 1589, 1374, 357, 579],
    [713, 1745, 0, 355, 920, 803, 1737, 851, 1858, 262, 940, 1453, 1260],
    [1018, 1524, 355, 0, 700, 862, 1395, 1123, 1584, 466, 1056, 1280, 987],
    [1631, 831, 920, 700, 0, 663, 1021, 1769, 949, 796, 879, 586, 371],
    [1374, 1240, 803, 862, 663, 0, 1681, 1551, 1765, 547, 225, 887, 999],
    [2408, 959, 1737, 1395, 1021, 1681, 0, 2493, 678, 1724, 1891, 1114, 701],
    [213, 2596, 851, 1123, 1769, 1551, 2493, 0, 2699, 1038, 1605, 2300, 2099],
    [2571, 403, 1858, 1584, 949, 1765, 678, 2699, 0, 1744, 1645, 653, 600],
    [875, 1589, 262, 466, 796, 547, 1724, 1038, 1744, 0, 679, 1272, 1162],
    [1420, 1374, 940, 1056, 879, 225, 1891, 1605, 1645, 679, 0, 1017, 1200],
    [2145, 357, 1453, 1280, 586, 887, 1114, 2300, 653, 1272, 1017, 0, 504],
    [1972, 579, 1260, 987, 371, 999, 701, 2099, 600, 1162, 1200, 504, 0],
]


def tour_cost(dist: list[list[int]], tour: list[int]) -> int:
    return sum(dist[a][b] for a, b in itertools.pairwise(tour))


def brute_force(dist: list[list[int]]) -> int:
    n = len(dist)
    return min(tour_cost(dist, [0, *perm, 0]) for perm in itertools.permutations(range(1, n)))


def solve_python(dist: list[list[int]]) -> tuple[int, list[int]]:
    """solve と同じ bitDP を Python だけで書いたもの（速度比較用）。"""
    n = len(dist)
    if n == 1:
        return 0, [0, 0]
    m = n - 1
    full = (1 << m) - 1
    inf = float("inf")
    dp: list[list[float]] = [[inf] * m for _ in range(full + 1)]
    parent = [[-1] * m for _ in range(full + 1)]
    for v in range(m):
        dp[1 << v][v] = dist[0][v + 1]
    for mask in range(1, full + 1):
        for v in range(m):
            cur = dp[mask][v]
            if cur == inf:
                continue
            row = dist[v + 1]
            for u in range(m):
                if mask & (1 << u):
                    continue
                nmask = mask | (1 << u)
                nxt = cur + row[u + 1]
                if nxt < dp[nmask][u]:
                    dp[nmask][u] = nxt
                    parent[nmask][u] = v
    cost, v = min((dp[full][v] + dist[v + 1][0], v) for v in range(m))
    tour = [0]
    mask = full
    while mask:
        tour.append(v + 1)
        p = parent[mask][v]
        mask &= ~(1 << v)
        v = p
    tour.append(0)
    tour.reverse()
    return int(cost), tour


def random_matrix(rng: random.Random, n: int, symmetric: bool) -> list[list[int]]:
    dist = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if symmetric and j < i:
                dist[i][j] = dist[j][i]
            else:
                dist[i][j] = rng.randint(1, 1000)
    return dist


def assert_valid_tour(dist: list[list[int]], cost: int, tour: list[int]) -> None:
    n = len(dist)
    assert len(tour) == n + 1
    assert tour[0] == 0
    assert tour[-1] == 0
    assert sorted(tour[:-1]) == list(range(n))
    assert tour_cost(dist, tour) == cost


@pytest.mark.parametrize("n", range(1, 9))
@pytest.mark.parametrize("symmetric", [True, False])
def test_matches_brute_force(n: int, symmetric: bool) -> None:
    rng = random.Random(n * 2 + symmetric)
    for _ in range(5):
        dist = random_matrix(rng, n, symmetric)
        cost, tour = solve(dist)
        assert cost == brute_force(dist)
        assert_valid_tour(dist, cost, tour)


def test_example() -> None:
    cost, tour = solve(TIME_MATRIX)
    assert cost == 7293
    assert_valid_tour(TIME_MATRIX, cost, tour)


def test_matches_python_implementation() -> None:
    assert solve(TIME_MATRIX)[0] == solve_python(TIME_MATRIX)[0]


def test_faster_than_python() -> None:
    def best_time(f: Callable[[list[list[int]]], tuple[int, list[int]]]) -> float:
        times = []
        for _ in range(3):
            start = time.perf_counter()
            f(TIME_MATRIX)
            times.append(time.perf_counter() - start)
        return min(times)

    rust = best_time(solve)
    python = best_time(solve_python)
    assert rust < python


@pytest.mark.parametrize(
    "dist",
    [
        [],
        [[0, 1], [1]],
        [[0, 1, 2], [1, 0, 3]],
    ],
)
def test_invalid_matrix(dist: list[list[int]]) -> None:
    with pytest.raises(ValueError):
        solve(dist)


def test_too_many_nodes() -> None:
    with pytest.raises(ValueError):
        solve([[0] * 21 for _ in range(21)])


def test_overflow() -> None:
    big = 2**62
    with pytest.raises(OverflowError):
        solve([[0, big, big], [big, 0, big], [big, big, 0]])
