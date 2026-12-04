# Information Asymmetry and Bubbles: A Simple Agent-Based Market Model

How many informed traders does a market need for prices to track an asset's true value? And what happens when the uninformed majority chases trends?

This project explores these questions with a small agent-based model (ABM) written in Python. Each trader follows a simple rule, and market-wide outcomes such as price accuracy, bubbles and crashes emerge from their interaction.

## The model

Each simulated day:

1. **News moves the true value.** The asset's true value follows a random walk.
2. **Informed traders** observe the true value. They buy when the price is below it and sell when it is above it, trading more when the gap is larger.
3. **Uninformed traders** cannot see the true value.
   - Each day, each uninformed trader acts as a **trend chaser** with some probability (50% by default): they buy after a price rise and sell after a fall.
   - Otherwise they **trade randomly**.
4. **A market maker** raises the price when there are more buy orders than sell orders, and lowers it otherwise.

**Version 2 adds panic.** Trend chasers also watch how far the price has moved from its 50-day average. The further it strays, the more of them conclude that the move has gone too far and trade against the trend, selling after large rises and buying after large falls. At a 30% deviation, every chaser reverses.

The key outcome is the **average gap between the market price and the true value**. The price-path figures show individual simulations with 200 traders over 300 days in v1 and 600 days in v2. In the parameter sweeps, each point reports the mean absolute pricing error across 20 runs of 1,000 days each.

## Results

### v1: there is a tipping point

![Price paths, v1](figures/fig1_price_paths.png)

When 20% of traders are informed, trend chasers push the price into a runaway move away from the true value. In this run it is an ever-growing bubble, but in other runs the price runs away downward instead (see Limitations). At 50%, the price closely follows the true value.

![Tipping point, v1](figures/fig2_tipping_point.png)

Price accuracy does not improve gradually as the informed share rises. It changes sharply around a threshold:

- When 30% of uninformed traders chase trends, prices lock onto the true value once about 20% of traders are informed.
- When 50% chase trends, the threshold shifts to about 30%.

The more trend-chasing there is, the more informed traders a market needs to keep prices anchored.

### v2: panic turns runaway prices into boom–bust cycles

![Boom-bust cycles, v2](figures/v2_fig1_boom_bust.png)

- **5% informed:** the price inflates to about twice the true value, crashes back, then inflates again.
- **15% informed:** smaller bubbles form and burst in regular cycles around the true value.
- **40% informed:** the price tracks the true value with no visible cycles.

![Panic vs no panic](figures/v2_fig2_panic_vs_no_panic.png)

When informed traders are scarce, panic keeps prices much closer to the true value. With 10% informed traders, the average gap falls from about 520 in v1 to about 12 in v2. The cost is repeated booms and crashes. Above roughly 35% informed traders, the two versions behave almost identically, because informed traders already keep prices accurate.

**Takeaway:** in this model, the uninformed majority's fear of extreme prices acts as a crude brake on bubbles when information is scarce. It does not make prices accurate, though. It produces recurring boom–bust cycles instead.

## Limitations

- **Parameters are illustrative, not calibrated.** The 50-day window, 30% panic threshold, price impact and trader counts were chosen by hand rather than estimated from market data.
- **Traders within a group are identical.** Real traders differ in how much they chase trends, how easily they panic and how much they trade.
- **Behavior does not adapt.** Traders never learn from past booms and busts or switch strategies.
- **There is no price floor.** In the baseline setting with 10% informed traders and 50% trend chasing among uninformed traders, prices fell below zero in 12 of 20 v1 runs. The large average pricing error therefore reflects both upward and downward departures from fundamental value. No v2 run in these settings fell below zero.
- **The market structure is minimal.** There are no budgets, short-selling limits or networks through which traders influence each other.

## Possible extensions

- Give traders different panic thresholds and see whether this smooths or amplifies cycles.
- Let traders switch between informed and trend-chasing strategies based on recent profits.
- Place traders on a social network so that beliefs spread through neighbors rather than through prices alone.
- Rebuild the model in [Mesa](https://mesa.readthedocs.io/), a Python ABM framework, to support richer agent behavior.

## How to run

Requires Python 3 with NumPy and Matplotlib.

```bash
pip install -r requirements.txt
python market_abm.py      # v1: figures/fig1_price_paths.png, figures/fig2_tipping_point.png
python market_abm_v2.py   # v2: figures/v2_fig1_boom_bust.png, figures/v2_fig2_panic_vs_no_panic.png
```

Each script also prints the average price gap at each informed share. Results are reproducible because every run uses a fixed random seed.

## Files

| File | Description |
|---|---|
| `market_abm.py` | v1 model: informed traders, trend chasers and random traders |
| `market_abm_v2.py` | v2 model: adds panic reversals among trend chasers |
| `figures/` | Output figures used in this README |
| `requirements.txt` | Python dependencies |

## Author

Yuxuan Chen · [cyx051018@gmail.com](mailto:cyx051018@gmail.com)
