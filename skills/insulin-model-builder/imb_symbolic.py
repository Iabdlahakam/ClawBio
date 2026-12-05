"""imb_symbolic.py: symbolic regression for a short closed-form formula.

What "symbolic regression" means here, stated plainly: the search space is a fixed grammar, not free-form genetic
programming. Candidate terms are
    x, ln(x), 1/x, sqrt(x), x**2            for each continuous variable x (the log-type forms only if x > 0 throughout)
    x*y, x/y                                for each pair of continuous variables (a denominator must be > 0 throughout)
and a formula is `intercept + c1*term1 + ... + ck*termk` with k chosen by inner cross-validation (k = 0..4, smallest k
within one standard error of the best). The target is either M or ln(M); the latter makes products of powers (the
shape of SPISE) a straight line, and the formula is then `exp(intercept + ...)`. Terms are picked by beam search over subsets
followed by swap refinement, with coefficients fitted by least squares. When two subsets of the same size fit within
2 residual variances of each other the simpler expression wins (PARSIMONY_SIGMA2), so `BMI` is reported rather than
`sqrt(BMI)` when the data cannot tell them apart. This reaches the closed forms the published
indices have (sums of logs, ratios, power laws) and is exact and deterministic. It will not discover a nested or
oscillating form outside the grammar.

Public surface:
    build_library, select_terms, select_terms_path, eval_expr, SymbolicRegressor, SymbolicMethod, FittedSymbolic
"""

from __future__ import annotations

import ast
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_HERE = Path(__file__).resolve().parent


def _sibling(name: str):
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(_HERE / f"{name}.py"):
        return cached
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rt = _sibling("imb_runtime")
imb_folds = _sibling("imb_folds")

MAX_TERMS_GRID = (0, 1, 2, 3, 4)
_NP_FUNCS = {"ln": np.log, "log": np.log, "log10": np.log10, "sqrt": np.sqrt, "exp": np.exp}


# ---- vectorised evaluation of the same expression language the runtime accepts --------------------------------

def eval_expr(expression: str, X: pd.DataFrame) -> np.ndarray:
    """Evaluate an expression over the columns of X. Raises ValueError if any result is not finite."""
    rt.expression_names(expression)                       # validates the grammar with the runtime's own parser
    body = ast.parse(expression, mode="eval").body

    def ev(node):
        if isinstance(node, ast.Constant):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in X.columns:
                raise ValueError(f"unknown variable {node.id!r}")
            return X[node.id].to_numpy(dtype=float)
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
            return a ** b
        if isinstance(node, ast.UnaryOp):
            v = ev(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        return _NP_FUNCS[node.func.id](ev(node.args[0]))

    with np.errstate(all="ignore"):
        out = np.asarray(ev(body), dtype=float)
    if out.ndim == 0:
        out = np.full(len(X), float(out))
    if not np.isfinite(out).all():
        raise ValueError(f"expression {expression!r} is not finite for every row")
    return out


# ---- the term library --------------------------------------------------------------------------------------

def build_library(X: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    """Candidate-term matrix (rows x terms) and the term expressions. Depends on X only through which terms are valid."""
    cols = list(X.columns)
    arr = {c: X[c].to_numpy(dtype=float) for c in cols}
    cont = [c for c in cols if np.isfinite(arr[c]).all() and np.nanstd(arr[c]) > 1e-12 and len(np.unique(arr[c])) > 2]
    binary = [c for c in cols if np.isfinite(arr[c]).all() and np.nanstd(arr[c]) > 1e-12 and len(np.unique(arr[c])) == 2]
    pos = {c: bool((arr[c] > 0).all()) for c in cols}
    terms: list[tuple[str, np.ndarray]] = []
    with np.errstate(all="ignore"):
        for c in cols:
            if c in binary:
                terms.append((c, arr[c]))
            elif c in cont:
                v = arr[c]
                terms.append((c, v))
                if pos[c]:
                    terms += [(f"ln({c})", np.log(v)), (f"1/{c}", 1.0 / v), (f"sqrt({c})", np.sqrt(v))]
                terms.append((f"{c}**2", v ** 2))
        for i, u in enumerate(cont):
            for v in cont[i + 1:]:
                terms.append((f"{u}*{v}", arr[u] * arr[v]))
                if pos[v]:
                    terms.append((f"{u}/{v}", arr[u] / arr[v]))
                if pos[u]:
                    terms.append((f"{v}/{u}", arr[v] / arr[u]))
    keep_names, keep_cols, seen = [], [], set()
    for name, col in terms:
        if not np.isfinite(col).all() or np.std(col) < 1e-12:
            continue
        key = np.round((col - col.mean()) / col.std(), 9).tobytes()
        if key in seen:                                        # an exact duplicate of an earlier term
            continue
        seen.add(key)
        keep_names.append(name)
        keep_cols.append(col)
    if not keep_cols:
        return np.empty((len(X), 0)), []
    return np.column_stack(keep_cols), keep_names


def _standardise(L: np.ndarray):
    mu = L.mean(axis=0)
    sd = L.std(axis=0)
    ok = sd > 1e-12
    Z = np.where(ok, (L - mu) / np.where(ok, sd, 1.0), 0.0)
    return Z, mu, sd


def term_complexity(name: str) -> int:
    """1 for a bare variable, 2 for one transform of a variable, 3 for a product or ratio of two variables."""
    if "*" in name.replace("**", "^") or "/" in name.replace("1/", ""):
        return 3
    if name.startswith(("ln(", "sqrt(", "1/")) or name.endswith("**2"):
        return 2
    return 1


# Two formulas whose residual sums of squares differ by less than this many residual variances (about two standard
# errors on one parameter) are not distinguishable from the data, so the simpler one is reported.
PARSIMONY_SIGMA2 = 2.0


class _Gram:
    """Sufficient statistics of a standardised library: every subset's residual sum of squares and the gain of
    adding any further term come from G = Z'Z and c = Z'y, so searching subsets never touches the rows again."""

    def __init__(self, L: np.ndarray, y: np.ndarray):
        self.Z, _, _ = _standardise(L)
        self.yc = np.asarray(y, dtype=float) - np.mean(y)
        self.n, self.p = self.Z.shape
        self.G = self.Z.T @ self.Z
        self.c = self.Z.T @ self.yc
        self.yy = float(self.yc @ self.yc)
        self.diag = np.diag(self.G).copy()

    def rss(self, S: tuple[int, ...]) -> float:
        if not S:
            return self.yy
        w = np.linalg.solve(self.G[np.ix_(S, S)], self.c[list(S)])
        return self.yy - float(self.c[list(S)] @ w)

    def gains(self, S: tuple[int, ...]) -> np.ndarray:
        """RSS reduction from adding each column to S (-1 where the column is collinear with S or already in S)."""
        if S:
            idx = list(S)
            GSS = self.G[np.ix_(idx, idx)]
            w = np.linalg.solve(GSS, self.c[idx])
            num = self.c - self.G[:, idx] @ w
            B = np.linalg.solve(GSS, self.G[idx, :])
            den = self.diag - np.einsum("kp,kp->p", self.G[idx, :], B)
        else:
            num, den = self.c, self.diag
        ok = den > 1e-9 * self.n
        g = np.where(ok, num ** 2 / np.where(ok, den, 1.0), -1.0)
        for j in S:
            g[j] = -1.0
        return g


def _swap_refine(gram: _Gram, S: tuple[int, ...], passes: int) -> tuple[int, ...]:
    S = list(S)
    for _ in range(passes):
        changed = False
        for pos in range(len(S)):
            others = tuple(S[:pos] + S[pos + 1:])
            g = gram.gains(others)
            j = int(np.argmax(g))
            if g[j] > 0 and j != S[pos]:
                cand = tuple(S[:pos] + [j] + S[pos + 1:])
                if gram.rss(cand) < gram.rss(tuple(S)) * (1 - 1e-12):
                    S = list(cand)
                    changed = True
        if not changed:
            break
    return tuple(S)


def select_terms_path(L: np.ndarray, y: np.ndarray, kmax: int, *, beam: int = 20, swap_passes: int = 3,
                      complexity: np.ndarray | None = None) -> dict[int, list[int]]:
    """Best subset of each size 1..kmax, by beam search over the library followed by swap refinement.

    A greedy search is not enough here: a single ratio such as I0/HDL_C soaks up two true log terms at once and then
    blocks the right pair. Keeping `beam` partial subsets per level removes that trap. Deterministic.
    """
    out: dict[int, list[int]] = {0: []}
    if kmax <= 0 or L.shape[1] == 0:
        return out
    gram = _Gram(L, y)
    current: list[tuple[tuple[int, ...], float]] = [((), gram.yy)]
    for level in range(1, min(kmax, gram.p) + 1):
        found: dict[tuple[int, ...], float] = {}
        for S, rss in current:
            g = gram.gains(S)
            for j in np.argsort(-g, kind="stable")[: 3 * beam]:
                if g[j] <= 0:
                    break
                S2 = tuple(sorted(S + (int(j),)))
                if S2 not in found:
                    found[S2] = rss - float(g[j])
        if not found:
            break
        ranked = sorted(found.items(), key=lambda kv: (round(kv[1] / max(gram.yy, 1e-300), 9), kv[0]))[:beam]
        current = ranked
        best = _swap_refine(gram, ranked[0][0], swap_passes)
        if complexity is not None:
            best_rss = gram.rss(best)
            slack = PARSIMONY_SIGMA2 * best_rss / max(gram.n - level - 1, 1)
            pool = {tuple(sorted(best)): best_rss}
            for S, r in ranked:                      # unrefined on purpose: refinement would undo the tie-break
                pool.setdefault(S, r)
            for pos in range(len(best)):             # every one-term substitution that the data cannot rule out
                others = tuple(best[:pos] + best[pos + 1:])
                r_others, g = gram.rss(others), gram.gains(others)
                for j in np.flatnonzero(g > 0):
                    pool.setdefault(tuple(sorted(others + (int(j),))), r_others - float(g[j]))
            near = [(sum(int(complexity[j]) for j in S), r, S) for S, r in pool.items() if r <= best_rss + slack]
            best = min(near)[2]
        out[level] = list(best)
    return out


def select_terms(L: np.ndarray, y: np.ndarray, k: int, *, beam: int = 20, swap_passes: int = 3,
                 complexity: np.ndarray | None = None) -> list[int]:
    """Indices of at most k library columns (the best subset of size k found by `select_terms_path`)."""
    path = select_terms_path(L, y, k, beam=beam, swap_passes=swap_passes, complexity=complexity)
    return path[max(path)] if k > 0 else []


def _fit_coefficients(L: np.ndarray, y: np.ndarray, sel: list[int]) -> tuple[float, np.ndarray]:
    """Least-squares intercept and raw-scale coefficients for the selected columns."""
    if not sel:
        return float(np.mean(y)), np.zeros(0)
    Z, mu, sd = _standardise(L[:, sel])
    yc = y - y.mean()
    beta, *_ = np.linalg.lstsq(Z, yc, rcond=None)
    coef = beta / sd
    return float(y.mean() - coef @ mu), coef


class SymbolicRegressor:
    """intercept + sum(coef * term), terms from the grammar; `target="log"` fits ln(y) and predicts exp(...)."""

    def __init__(self, max_terms: int = 3, target: str = "raw"):
        if target not in ("raw", "log"):
            raise ValueError("target must be 'raw' or 'log'")
        self.max_terms, self.target = max_terms, target

    def fit(self, X: pd.DataFrame, y, library: tuple[np.ndarray, list[str]] | None = None) -> "SymbolicRegressor":
        y = np.asarray(y, dtype=float)
        if not np.isfinite(y).all():
            raise ValueError("y must be finite")
        if self.target == "log":
            if (y <= 0).any():
                raise ValueError("log target needs every y > 0")
            yt = np.log(y)
        else:
            yt = y
        L, names = library if library is not None else build_library(X)
        sel = select_terms(L, yt, self.max_terms, complexity=np.array([term_complexity(n) for n in names]))
        self.intercept_, coef = _fit_coefficients(L, yt, sel)
        self.terms_ = [(float(c), names[j]) for c, j in zip(coef, sel)]
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        out = np.full(len(X), self.intercept_, dtype=float)
        for c, e in self.terms_:
            out = out + c * eval_expr(e, X)
        if self.target == "log":
            with np.errstate(over="ignore"):
                out = np.exp(out)
        if not np.isfinite(out).all():
            raise ValueError("prediction is not finite")
        return out

    def expression(self) -> str:
        body = f"{self.intercept_:.6g}" + "".join(f" {'+' if c >= 0 else '-'} {abs(c):.6g}*{e}" for c, e in self.terms_)
        return f"exp({body})" if self.target == "log" else body


class FittedSymbolic:
    def __init__(self, reg: SymbolicRegressor, info: dict):
        self.reg, self.info = reg, info

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.reg.predict(X)

    def describe(self) -> dict:
        return {"method": "symbolic", "target_transform": "log" if self.reg.target == "log" else "identity",
                "intercept": float(self.reg.intercept_),
                "terms": [{"coef": float(c), "expr": e} for c, e in self.reg.terms_],
                "formula": self.reg.expression(), **self.info}


class SymbolicMethod:
    """Method API used by the nested cross-validation: fit() tunes the number of terms and the target on its own
    training rows only, by inner cross-validation with the one-standard-error rule (fewest terms within 1 SE)."""

    name = "symbolic"
    exportable = True

    def fit(self, X: pd.DataFrame, y, *, groups=None, seed: int = 0, inner_folds: int = 3) -> FittedSymbolic:
        y = np.asarray(y, dtype=float)
        if not np.isfinite(X.to_numpy(dtype=float)).all() or not np.isfinite(y).all():
            raise ValueError("training data must be finite: remove or impute missing values before fitting")
        lib = build_library(X)
        L, names = lib
        cx = np.array([term_complexity(n) for n in names])
        folds = imb_folds.make_folds(len(y), inner_folds, seed, groups)
        targets = ["raw"] + (["log"] if (y > 0).all() else [])
        table = {}
        for target in targets:
            yt = np.log(y) if target == "log" else y
            rm = {k: [] for k in MAX_TERMS_GRID}
            for tr, te in folds:
                path = select_terms_path(L[tr], yt[tr], max(MAX_TERMS_GRID), complexity=cx)
                for k in MAX_TERMS_GRID:
                    sel = path.get(min(k, max(path)), [])
                    b0, coef = _fit_coefficients(L[tr], yt[tr], sel)
                    z = b0 + (L[np.ix_(te, sel)] @ coef if sel else 0.0)
                    pred = np.exp(np.clip(z, -50, 50)) if target == "log" else z
                    rm[k].append(float(np.sqrt(np.mean((pred - y[te]) ** 2))))
            for k in MAX_TERMS_GRID:
                table[(target, k)] = (float(np.mean(rm[k])), float(np.std(rm[k], ddof=1) / math.sqrt(len(rm[k]))))
        best_key = min(table, key=lambda t: (table[t][0], t[1]))
        limit = table[best_key][0] + table[best_key][1]
        ok = [t for t in table if table[t][0] <= limit]
        choice = min(ok, key=lambda t: (t[1], t[0] != "raw", table[t][0]))
        reg = SymbolicRegressor(max_terms=choice[1], target=choice[0]).fit(X, y, library=lib)
        info = {"max_terms_chosen": choice[1], "target_chosen": choice[0], "inner_folds": inner_folds,
                "inner_cv_rmse": {f"{t}:{k}": round(v[0], 6) for (t, k), v in table.items()}}
        return FittedSymbolic(reg, info)
