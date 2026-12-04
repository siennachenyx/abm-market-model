"""
信息不对称的简单市场模型（agent-based model）v2：加入"恐慌反转"

市场里有三类角色：
- 知情交易者：知道资产的"真实价值"。价格比价值低就买，越便宜买得越多；比价值高就卖
- 不知情交易者：看不到真实价值。
    * 一部分人追涨杀跌（昨天涨了今天买，跌了今天卖）
    * 【v2 新增】追涨的人会看价格离"最近50天平均价"有多远。偏离越大，越多人觉得
      "涨太多了 / 跌太狠了"，转而反向操作（高位抛售、低位抄底）
    * 其余人随机买卖
- 做市商：当天买的人多就把价格调高，卖的人多就调低
真实价值每天随新闻随机变动。

v1 的问题：知情者少时，泡沫只会一直涨，永远不破。
v2 想回答：加入恐慌之后，泡沫会不会"涨了又崩"？知情者多少会影响这种周期吗？
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def run(informed_share, chase_share=0.5, fear_threshold=0.3, window=50,
        n_agents=200, days=1000, price_impact=3.0, seed=0):
    """
    跑一次模拟。
    fear_threshold：价格偏离均线多少时，追涨的人全部转为反向操作（0.3 = 偏离30%）。
                    设为 None 就是 v1 的模型（没有恐慌）。
    返回：真实价值序列、价格序列、平均定价偏差
    """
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

        # 3. 不知情交易者
        trend = np.sign(price[t - 1] - price[t - 2]) if t > 1 else 0
        is_chaser = rng.random(n_uninf) < chase_share

        if fear_threshold is None:
            chaser_action = np.full(n_uninf, trend)
        else:
            # 价格比最近 window 天的平均价高/低了多少（百分比）
            recent_avg = price[max(0, t - window):t].mean()
            deviation = (price[t - 1] - recent_avg) / recent_avg
            # 偏离越大，越多追涨者害怕；偏离达到 fear_threshold 时所有人都害怕
            p_scared = min(1.0, abs(deviation) / fear_threshold)
            is_scared = rng.random(n_uninf) < p_scared
            # 害怕的人反向操作：涨多了就卖，跌多了就买；不害怕的人继续追涨杀跌
            chaser_action = np.where(is_scared, -np.sign(deviation), trend)

        random_action = rng.choice([-1, 1], n_uninf)
        uninformed_orders = np.where(is_chaser, chaser_action, random_action).sum()

        # 4. 做市商按净买单调整价格
        net_demand = (informed_orders + uninformed_orders) / n_agents
        price[t] = price[t - 1] + price_impact * net_demand

    avg_gap = np.mean(np.abs(price - value))
    return value, price, avg_gap


if __name__ == "__main__":
    os.makedirs("figures", exist_ok=True)
    # 图1：加入恐慌后，三种知情比例下的价格走势
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, share in zip(axes, [0.05, 0.15, 0.40]):
        value, price, gap = run(share, days=600, seed=1)
        ax.plot(value, color="gray", label="true value")
        ax.plot(price, label="market price")
        ax.set_title(f"Informed traders: {int(share * 100)}%  (avg gap {gap:.1f})")
        ax.set_xlabel("day")
    axes[0].set_ylabel("price")
    axes[0].legend()
    plt.tight_layout()
    plt.savefig("figures/v2_fig1_boom_bust.png", dpi=130)

    # 图2：有恐慌 vs 没恐慌，知情占比与平均定价偏差（每个点重复20次取平均）
    shares = np.linspace(0, 1, 21)
    plt.figure(figsize=(6.5, 4.2))
    for fear, label in [(None, "v1: chasers never panic"), (0.3, "v2: chasers panic when price strays")]:
        gaps = [np.mean([run(s, fear_threshold=fear, seed=k)[2] for k in range(20)]) for s in shares]
        plt.plot(shares * 100, gaps, "o-", ms=4, label=label)
        print(label, "|", ", ".join(f"{s:.0%}->{g:.1f}" for s, g in zip(shares[::2], gaps[::2])))
    plt.yscale("log")
    plt.xlabel("informed traders (%)")
    plt.ylabel("avg |price - true value| (log scale)")
    plt.title("Does panic selling help or hurt prices?")
    plt.legend()
    plt.tight_layout()
    plt.savefig("figures/v2_fig2_panic_vs_no_panic.png", dpi=130)
