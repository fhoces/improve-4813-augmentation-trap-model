"""The model of "The Augmentation Trap" (Caosun and Aral, 2026, arXiv 2604.03501v7).

Solver A solves the decision problem numerically. It uses the production function (Equation 1), the skill law
(Equation 3) and the objective (Equation 4), and none of the authors' solutions.
Solver B is the set of formulas the authors derive (Section 3, the lemma of Appendix EC.1.1, and the switching
rules of the appendix).
"""
import numpy as np
from scipy.linalg import solve_banded


class Params:
    def __init__(self, alpha, beta, gamma, kappa, delta, Sbar=1.0):
        self.alpha, self.beta, self.gamma = alpha, beta, gamma
        self.kappa, self.delta, self.Sbar = kappa, delta, Sbar


def output(m, S, u):
    """Equation 1."""
    return (1 - u) * S + (m.alpha + m.beta * S - m.gamma * u) * u


def drift(m, S, u):
    """Equation 3: change of skill per unit of time."""
    return m.kappa * (m.Sbar * (1 - u) - S)


# ---------------------------------------------------------------- solver A

class SolverA:
    """Dynamic programming on a grid of skill: policy iteration on an upwind difference scheme."""

    def __init__(self, m, n=2000, max_iter=200):
        self.m, self.n = m, n
        S = self.S = np.linspace(0, m.Sbar, n + 1)
        h = m.Sbar / n
        V = S / (m.delta + m.kappa) + m.kappa * m.Sbar / (m.delta * (m.delta + m.kappa))   # value of never using AI
        hold = 1 - S / m.Sbar                                                               # usage that keeps skill still
        last = None
        for it in range(max_iter):
            dV = np.diff(V) / h
            best_u, best_H = hold.copy(), output(m, S, hold)
            for slope, up in ((np.append(dV, dV[-1]), True), (np.insert(dV, 0, dV[0]), False)):
                u = (m.alpha + (m.beta - 1) * S - m.kappa * m.Sbar * slope) / (2 * m.gamma)
                # skill rises when usage is below the holding level, falls when above
                u = np.clip(u, 0, hold) if up else np.clip(u, hold, 1)
                H = output(m, S, u) + slope * drift(m, S, u)
                take = H > best_H + 1e-14
                best_u[take], best_H[take] = u[take], H[take]
            f = drift(m, S, best_u)
            up, down = np.maximum(f, 0) / h, np.maximum(-f, 0) / h
            up[-1] = down[0] = 0
            band = np.zeros((3, n + 1))
            band[1] = m.delta + up + down
            band[0, 1:] = -up[:-1]
            band[2, :-1] = -down[1:]
            V_new = solve_banded((1, 1), band, output(m, S, best_u))
            change = np.max(np.abs(V_new - V)) / np.max(np.abs(V_new))
            V = V_new
            if last is not None and change < 1e-12:
                break
            last = change
        self.V, self.u, self.iterations, self.converged = V, best_u, it + 1, change < 1e-9

    def usage(self, S):
        return np.interp(S, self.S, self.u)

    def value(self, S):
        return np.interp(S, self.S, self.V)

    def path(self, S0, T, dt=0.01):
        m, k = self.m, int(round(T / dt))
        S = np.empty(k + 1)
        S[0] = S0
        f = lambda s: drift(m, s, self.usage(s))
        for i in range(k):
            s = S[i]
            a = f(s); b = f(s + dt * a / 2); c = f(s + dt * b / 2); d = f(s + dt * c)
            S[i + 1] = min(max(s + dt * (a + 2 * b + 2 * c + d) / 6, 0), m.Sbar)
        t = np.arange(k + 1) * dt
        u = self.usage(S)
        return t, S, u, output(m, S, u)

    def long_run(self, S0):
        """Skill and usage where skill stops moving when it starts at S0."""
        m, S = self.m, self.S
        f = drift(m, S, self.u)
        tol = 1e-12 * m.kappa * m.Sbar
        i = int(round(S0 / m.Sbar * self.n))
        step = 0 if abs(f[i]) <= tol else int(np.sign(f[i]))
        while step and 0 <= i + step <= self.n:
            j = i + step
            if f[j] * step <= tol:
                w = f[i] / (f[i] - f[j])
                s = S[i] + w * (S[j] - S[i])
                return s, 1 - s / m.Sbar
            i = j
        return S[i], 1 - S[i] / m.Sbar


# ---------------------------------------------------------------- solver B

def thresholds(m):
    """Proposition 1 and the full-automation case (beta = 1)."""
    a0 = m.kappa * m.Sbar / (m.delta + m.kappa)
    return dict(a0=a0, a1=(2 * m.delta + m.kappa) * m.Sbar / (m.delta + m.kappa), a2=2 * m.gamma + a0, a3=m.gamma + m.Sbar)


def stationary(m):
    """Long-run usage and skill when skill converges (K > 0); also K, N and, for K < N < 0, the threshold T."""
    chi = m.kappa / (m.delta + m.kappa)
    K = 2 * m.gamma + (1 + chi) * (m.beta - 1) * m.Sbar
    N = m.alpha + (m.beta - 1) * m.Sbar - chi * m.Sbar
    out = dict(K=K, N=N)
    if K > 0:
        u = min(1.0, max(0.0, N / K))
        out.update(u=u, S=m.Sbar * (1 - u))
    elif K < N < 0:
        out["T"] = m.Sbar * (1 - N / K)
    return out


def lemma(m):
    """Coefficients of the quadratic value function and the linear usage rule."""
    g, k, d, B = m.gamma, m.kappa, m.delta, m.Sbar
    D = g * (d + 2 * k) * (g * (d + 2 * k) + 2 * k * B * (m.beta - 1))
    r = np.sqrt(D)
    a = (g * (d + 2 * k) + k * B * (m.beta - 1) - r) / (2 * (k * B) ** 2)
    u1 = (r - g * (d + 2 * k)) / (2 * g * k * B)
    khat = (r / g - d) / 2
    b = (1 + 2 * a * k * B + m.alpha * u1) / (d + khat)
    u0 = (m.alpha - k * B * b) / (2 * g)
    c = (k * B * b + (m.alpha - k * B * b) ** 2 / (4 * g)) / d
    return dict(a=a, b=b, c=c, u0=u0, u1=u1, khat=khat, D=D)


def path_b(m, S0, t):
    """Skill, usage and output over time from the formulas: linear rule inside [0, 1], switching at the bounds."""
    st = stationary(m)
    t = np.asarray(t, float)
    if not 0 < st["u"] < 1:                                  # no use, or full use from the first day
        S = m.Sbar * (1 - st["u"]) + (S0 - m.Sbar * (1 - st["u"])) * np.exp(-m.kappa * t)
        u = np.full_like(t, st["u"])
        return S, u, output(m, S, u)
    q = lemma(m)
    start = q["u0"] + q["u1"] * S0
    tau, Ssw = 0.0, S0
    S = np.empty_like(t)
    if start < 0:                                            # works unaided until skill reaches S_A
        Ssw = -q["u0"] / q["u1"]
        tau = np.log((m.Sbar - S0) / (m.Sbar - Ssw)) / m.kappa
        S[:] = m.Sbar + (S0 - m.Sbar) * np.exp(-m.kappa * t)
    elif start > 1:                                          # full use until skill falls to S_B
        Ssw = (1 - q["u0"]) / q["u1"]
        tau = np.log(S0 / Ssw) / m.kappa
        S[:] = S0 * np.exp(-m.kappa * t)
    late = t >= tau
    S[late] = st["S"] + (Ssw - st["S"]) * np.exp(-q["khat"] * (t[late] - tau))
    u = np.clip(q["u0"] + q["u1"] * S, 0, 1)
    return S, u, output(m, S, u)
