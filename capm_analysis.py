"""
CAPM & portfolio simulation
===========================

Does the CAPM explain the returns we actually observe? This script:

1. loads daily prices for 10 stocks and the SPY (S&P 500) benchmark,
2. computes daily returns, betas and CAPM expected returns,
3. compares CAPM returns with observed returns (Security Market Line),
4. simulates 1,000 random portfolios (Markowitz efficient frontier, max-Sharpe
   portfolio, Capital Market Line),
5. runs a Monte Carlo simulation (bootstrap of historical daily returns) to
   compare four strategies: passive, active, mixed and optimal (Markowitz).

Usage
-----
    python capm_analysis.py                     # 1,000 EUR, passive strategy
    python capm_analysis.py --capital 5000 --strategy optimal

Data: one CSV per ticker in ``data/`` (Investing.com daily export, French
format: columns "Date" and "Dernier", decimal comma). See README.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save figures to files, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
FIG_DIR = Path(__file__).parent / "figures"

STOCKS = ["AAPL", "MSFT", "TSLA", "AIR", "LVMH", "TTE", "AIRP", "BABA", "META", "PHAR"]
MARKET = "SPY"

RISK_FREE_ANNUAL = 0.0351  # French 10-year government bond yield (Trading Economics)
RF = RISK_FREE_ANNUAL / 252  # daily risk-free rate

N_PORTFOLIOS = 1000
N_SIMULATIONS = 1000
TARGETS = {"+5%": 1.05, "+10%": 1.10, "+15%": 1.15}
SEED = 42


# ---------------------------------------------------------------------------
# 1. Data
# ---------------------------------------------------------------------------
def load_prices(ticker: str) -> pd.DataFrame:
    """Load one Investing.com export and keep the date and closing price."""
    df = pd.read_csv(DATA_DIR / f"{ticker}.csv")
    df = df[["Date", "Dernier"]].rename(columns={"Dernier": ticker})
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
    df[ticker] = df[ticker].astype(str).str.replace(",", ".").astype(float)  # decimal comma
    return df.sort_values("Date")


def build_returns() -> pd.DataFrame:
    """Merge all prices on the date and compute daily returns."""
    prices = load_prices(MARKET)
    for ticker in STOCKS:
        prices = prices.merge(load_prices(ticker), on="Date", how="outer")
    prices = prices.sort_values("Date").set_index("Date")
    returns = prices.pct_change(fill_method=None)
    # The market is the CAPM reference: keep only days where it is available.
    return returns.dropna(subset=[MARKET])


# ---------------------------------------------------------------------------
# 2. CAPM
# ---------------------------------------------------------------------------
def compute_beta(stock: pd.Series, market: pd.Series) -> float:
    """Beta = Cov(stock, market) / Var(market), on common dates."""
    pair = pd.concat([stock, market], axis=1).dropna()
    cov = np.cov(pair.iloc[:, 0], pair.iloc[:, 1], ddof=1)[0, 1]
    var = np.var(pair.iloc[:, 1], ddof=1)
    return cov / var


def capm_table(returns: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    market_return = returns[MARKET].mean()
    rows = []
    for ticker in STOCKS:
        beta = compute_beta(returns[ticker], returns[MARKET])
        rows.append(
            {
                "Stock": ticker,
                "Beta": beta,
                "Real return": returns[ticker].mean(),
                "CAPM return": RF + beta * (market_return - RF),
            }
        )
    table = pd.DataFrame(rows)
    table["Alpha"] = table["Real return"] - table["CAPM return"]
    return table, market_return


def plot_sml(table: pd.DataFrame, market_return: float) -> None:
    beta_range = np.linspace(0, table["Beta"].max() * 1.2, 100)
    plt.figure(figsize=(10, 7))
    plt.plot(beta_range, RF + beta_range * (market_return - RF), color="red", label="SML (CAPM)")
    plt.scatter(table["Beta"], table["Real return"], label="Stocks")
    for _, row in table.iterrows():
        plt.text(row["Beta"], row["Real return"], row["Stock"])
    plt.scatter(1, market_return, color="green", label="Market (beta = 1)")
    plt.scatter(0, RF, color="black", label="Risk-free rate")
    plt.xlabel("Beta")
    plt.ylabel("Average daily return")
    plt.title("Security Market Line: CAPM vs observed returns")
    plt.legend()
    plt.grid()
    plt.savefig(FIG_DIR / "security_market_line.png", dpi=150, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 3. Markowitz
# ---------------------------------------------------------------------------
def simulate_portfolios(stock_returns: pd.DataFrame, rng: np.random.Generator):
    """Random long-only portfolios: risk, return and Sharpe ratio of each."""
    mean_returns = stock_returns.mean().values
    cov_matrix = stock_returns.cov().values
    weights = rng.random((N_PORTFOLIOS, len(mean_returns)))
    weights /= weights.sum(axis=1, keepdims=True)
    port_returns = weights @ mean_returns
    port_risks = np.sqrt(np.einsum("ij,jk,ik->i", weights, cov_matrix, weights))
    sharpe = (port_returns - RF) / port_risks
    return weights, port_risks, port_returns, sharpe


def plot_frontier(risks, rets, sharpe) -> int:
    best = int(np.argmax(sharpe))
    safest = int(np.argmin(risks))
    risk_range = np.linspace(0, risks.max(), 100)
    cml = RF + (rets[best] - RF) * risk_range / risks[best]

    plt.figure(figsize=(10, 7))
    plt.scatter(risks, rets, c=sharpe, cmap="viridis", s=12)
    plt.colorbar(label="Sharpe ratio")
    plt.plot(risk_range, cml, color="red", label="Capital Market Line")
    plt.scatter(risks[best], rets[best], color="red", s=100, label="Max-Sharpe portfolio")
    plt.scatter(risks[safest], rets[safest], color="blue", s=100, label="Minimum-risk portfolio")
    plt.xlabel("Risk (daily volatility)")
    plt.ylabel("Expected daily return")
    plt.title("Efficient frontier (Markowitz) and CML")
    plt.legend()
    plt.grid()
    plt.savefig(FIG_DIR / "efficient_frontier.png", dpi=150, bbox_inches="tight")
    plt.close()
    return best


# ---------------------------------------------------------------------------
# 4. Monte Carlo
# ---------------------------------------------------------------------------
def simulate_strategy(daily_returns: np.ndarray, capital: float, rng: np.random.Generator) -> np.ndarray:
    """Bootstrap historical daily returns: one wealth path per simulation."""
    draws = rng.choice(daily_returns, size=(N_SIMULATIONS, len(daily_returns)))
    paths = capital * np.cumprod(1 + draws, axis=1)
    return np.hstack([np.full((N_SIMULATIONS, 1), capital), paths])


def analyse_paths(paths: np.ndarray, capital: float) -> dict:
    final = paths[:, -1]
    stats = {
        "Mean final wealth": final.mean(),
        "Median final wealth": np.median(final),
        "P(gain)": (final > capital).mean(),
        "P(loss)": (final < capital).mean(),
    }
    for label, factor in TARGETS.items():
        reached = paths >= factor * capital
        hit = reached.any(axis=1)
        first_day = reached.argmax(axis=1)[hit]
        stats[f"P({label})"] = hit.mean()
        stats[f"Mean days to {label}"] = first_day.mean() if hit.any() else np.nan
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--capital", type=float, default=1000.0, help="initial investment (EUR)")
    parser.add_argument(
        "--strategy",
        choices=["passive", "active", "mixed", "optimal"],
        default="passive",
        help="strategy to highlight against the optimal portfolio",
    )
    args = parser.parse_args()
    FIG_DIR.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)

    returns = build_returns()

    table, market_return = capm_table(returns)
    print("\n=== CAPM: observed vs expected daily returns ===")
    print(table.round(5).to_string(index=False))
    plot_sml(table, market_return)

    stock_returns = returns[STOCKS].dropna()
    weights, risks, rets, sharpe = simulate_portfolios(stock_returns, rng)
    best = plot_frontier(risks, rets, sharpe)
    optimal_weights = pd.Series(weights[best], index=STOCKS)
    print("\n=== Max-Sharpe portfolio weights ===")
    print(optimal_weights.sort_values(ascending=False).round(3).to_string())

    market = returns[MARKET].dropna().values
    equal_weight = stock_returns.mean(axis=1).values
    n = min(len(market), len(equal_weight))
    strategies = {
        "passive": market,
        "active": equal_weight,
        "mixed": 0.5 * market[:n] + 0.5 * equal_weight[:n],
        "optimal": stock_returns.values @ weights[best],
    }
    summary, paths = {}, {}
    for name, series in strategies.items():
        paths[name] = simulate_strategy(series, args.capital, rng)
        summary[name] = analyse_paths(paths[name], args.capital)
    print(f"\n=== Monte Carlo ({N_SIMULATIONS} simulations, capital {args.capital:,.0f} EUR) ===")
    print(pd.DataFrame(summary).round(3).to_string())

    plt.figure(figsize=(10, 6))
    plt.plot(paths[args.strategy].mean(axis=0), label=f"{args.strategy.capitalize()} strategy")
    plt.plot(paths["optimal"].mean(axis=0), label="Optimal portfolio (Markowitz)", color="red")
    plt.axhline(args.capital, linestyle="--", color="gray", label="Initial investment")
    plt.xlabel("Trading days")
    plt.ylabel("Average portfolio value (EUR)")
    plt.title("Average wealth path: chosen strategy vs optimal portfolio")
    plt.legend()
    plt.grid()
    plt.savefig(FIG_DIR / "strategy_vs_optimal.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\nFigures saved in {FIG_DIR}/")


if __name__ == "__main__":
    main()
