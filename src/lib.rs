use pyo3::prelude::*;

/// A Python module implemented in Rust. The name of this module must match
/// the `lib.name` setting in the `Cargo.toml`, else Python will not be able to
/// import the module.
#[pymodule]
mod _core {
    use pyo3::exceptions::{PyOverflowError, PyValueError};
    use pyo3::prelude::*;

    /// bitDP で扱えるノード数の上限。DP テーブルは `2^(n-1) * (n-1)` 要素になる。
    const MAX_NODES: usize = 20;

    #[pyfunction]
    fn hello_from_bin() -> String {
        "Hello from samplepyrst!".to_string()
    }

    /// 巡回セールスマン問題を bitDP で解く。
    ///
    /// `dist[i][j]` はノード i から j への距離。戻り値は (最短距離, 巡回順) で、
    /// 巡回順はノード0から出発して0に戻る（長さ n + 1）。
    #[pyfunction]
    fn solve(py: Python<'_>, dist: Vec<Vec<i64>>) -> PyResult<(i64, Vec<usize>)> {
        let n = dist.len();
        if n == 0 {
            return Err(PyValueError::new_err("distance matrix must not be empty"));
        }
        if n > MAX_NODES {
            return Err(PyValueError::new_err(format!(
                "too many nodes: {n} (at most {MAX_NODES})"
            )));
        }
        if let Some(i) = dist.iter().position(|row| row.len() != n) {
            return Err(PyValueError::new_err(format!(
                "distance matrix must be square: row {i} has {} elements, expected {n}",
                dist[i].len()
            )));
        }
        py.detach(|| solve_impl(&dist))
            .ok_or_else(|| PyOverflowError::new_err("total distance overflowed i64"))
    }

    /// 合計距離が i64 に収まらなかった場合は `None` を返す。
    fn solve_impl(dist: &[Vec<i64>]) -> Option<(i64, Vec<usize>)> {
        let n = dist.len();
        if n == 1 {
            return Some((0, vec![0, 0]));
        }

        // ノード0は常に始点なので、ノード 1..n を 0..m のビットで表す。
        // dp[mask * m + v]: 0 から出発して mask のノードをすべて訪れ、ノード v + 1 にいるときの最短距離
        let m = n - 1;
        let full = (1usize << m) - 1;
        let mut dp: Vec<Option<i64>> = vec![None; (full + 1) * m];
        let mut parent = vec![u8::MAX; (full + 1) * m];
        for v in 0..m {
            dp[(1 << v) * m + v] = Some(dist[0][v + 1]);
        }

        for mask in 1..=full {
            for v in 0..m {
                let Some(cur) = dp[mask * m + v] else {
                    continue;
                };
                let row = &dist[v + 1];
                let mut rest = full & !mask;
                while rest != 0 {
                    let u = rest.trailing_zeros() as usize;
                    rest &= rest - 1;
                    let next = cur.checked_add(row[u + 1])?;
                    let idx = (mask | (1 << u)) * m + u;
                    if dp[idx].is_none_or(|best| next < best) {
                        dp[idx] = Some(next);
                        parent[idx] = v as u8;
                    }
                }
            }
        }

        let mut best: Option<(i64, usize)> = None;
        for v in 0..m {
            let total = dp[full * m + v]?.checked_add(dist[v + 1][0])?;
            if best.is_none_or(|(b, _)| total < b) {
                best = Some((total, v));
            }
        }
        let (cost, mut v) = best?;

        let mut tour = Vec::with_capacity(n + 1);
        tour.push(0);
        let mut mask = full;
        loop {
            tour.push(v + 1);
            let p = parent[mask * m + v];
            mask &= !(1 << v);
            if mask == 0 {
                break;
            }
            v = usize::from(p);
        }
        tour.push(0);
        tour.reverse();
        Some((cost, tour))
    }
}
