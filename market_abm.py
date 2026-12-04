"""
信息不对称的简单市场模型（agent-based model）

市场里有三类角色：
- 知情交易者：知道资产的"真实价值"。价格比价值低就买，越便宜买得越多；比价值高就卖
- 不知情交易者：看不到真实价值。一部分人追涨杀跌（昨天涨了今天买，跌了今天卖），其余人随机买卖
- 做市商：当天买的人多就把价格调高，卖的人多就调低
真实价值每天随新闻随机变动。

实验：改变知情交易者的占比、以及不知情者里追涨杀跌的比例，看价格离真实价值有多远。
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def run(informed_share, chase_share=0.5, n_agents=200, days=1000, price_impact=3.0, seed=0):
    """跑一次模拟，返回 真实价值序列、价格序列、平均定价偏差"""
    rng = np.random.default_rng(seed)
    n_inf = int(n_agents * informed_share)
    n_uninf = n_agents - n_inf
    value = np.zeros(days)
    price = np.zeros(days)
    value[0] = price[0] = 100.0

    for t in range(1, days):
        # 1. 新闻让真实价值随机变动
        value[t] = value[t - 1] + rng.normal(0, 1)

        # 2. 知情交易者：价格偏离价值越多，下单越多（最多每人1单位）
        informed_orders = n_inf * np.tanh((value[t] - price[t - 1]) / 2)

        # 3. 不知情交易者：一部分追涨杀跌，其余随机
        trend = np.sign(price[t - 1] - price[t - 2]) if t > 1 else 0
        is_chaser = rng.random(n_uninf) < chase_share
        uninformed_orders = np.where(is_chaser, trend, rng.choice([-1, 1], n_uninf)).sum()

        # 4. 做市商按净买单调整价格
        net_demand = (informed_orders + uninformed_orders) / n_agents
        price[t] = price[t - 1] + price_impact * net_demand

    avg_gap = np.mean(np.abs(price - value))
    return value, price, avg_gap


if __name__ == "__main__":
    os.makedirs("figures", exist_ok=True)
    # 图1：知情者少 vs 多 时的价格走势
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, share in zip(axes, [0.2, 0.5]):
        value, price, gap = run(share, days=300, seed=1)
        ax.plot(value, color="gray", label="true value")
        ax.plot(price, label="market price")
        ax.set_title(f"Informed traders: {int(share * 100)}%  (avg gap {gap:.1f})")
        ax.set_xlabel("day")
    axes[0].set_ylabel("price")
    axes[0].legend()
    plt.tight_layout()
    plt.savefig("figures/fig1_price_paths.png", dpi=130)

    # 图2：知情占比 vs 平均定价偏差，两种追涨程度对比（每个点重复20次取平均）
    shares = np.linspace(0, 1, 21)
    plt.figure(figsize=(6.5, 4.2))
    for chase in [0.3, 0.5]:
        gaps = [np.mean([run(s, chase_share=chase, seed=k)[2] for k in range(20)]) for s in shares]
        plt.plot(shares * 100, gaps, "o-", ms=4, label=f"{int(chase * 100)}% of uninformed chase trends")
        print(f"chase {chase:.0%}:", ", ".join(f"{s:.0%}->{g:.1f}" for s, g in zip(shares[::2], gaps[::2])))
    plt.yscale("log")
    plt.xlabel("informed traders (%)")
    plt.ylabel("avg |price - true value| (log scale)")
    plt.title("How much information does a market need?")
    plt.legend()
    plt.tight_layout()
    plt.savefig("figures/fig2_tipping_point.png", dpi=130)
