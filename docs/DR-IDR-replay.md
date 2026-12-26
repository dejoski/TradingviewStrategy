# DR/IDR replay checks

Scope is `anthony_strat_fixed.pine`, the two-direction DR/IDR variant. The BOS reversal experiments have separate rules and remain unchanged.

The previous candle sets the initial distance, rounded up to at least one tick and capped by the input. Entry gaps move the reference to the actual fill. The tighter bracket starts after the configured number of filled bars. The first profitable close locks the session. The regular session's last bar or configured New York cutoff closes the simulation, whichever arrives first.

Run `python -m unittest discover -s tests` locally. These checks cover source invariants and arithmetic only. In the Pine editor, compile v6 and use an intraday chart with bars aligned to the session boundaries. Check a price gap on entry, a same-bar exit, a missing range, a holiday gap of seven days and a last bar without after-hours data. Check the trade list against the drawn stop. Real fills can differ from the emulator.

[TradingView strategy order units](https://www.tradingview.com/pine-script-docs/concepts/strategies/)
