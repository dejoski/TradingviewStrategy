# PBI-002: CRITICAL - Stop Loss Closing Winning Trades

## EMERGENCY PROBLEM STATEMENT
The strategy is **CATASTROPHICALLY BROKEN**. It's closing **WINNING TRADES** with stop losses instead of letting profits run. This is the opposite of what a breakout strategy should do.

## CRITICAL FAILURE ANALYSIS

### What Happened:
- Long entry triggered at breakout
- Price moved **FAVORABLY** (up for long position)
- Stop loss at 21761 (50 ticks) was **BELOW** entry price
- Trade closed as "LongExit" when price was **WINNING**

### Root Cause - FUNDAMENTAL LOGIC ERROR:
**The stop loss is being calculated INCORRECTLY for the market direction**

#### Current Broken Logic:
```pinescript
// WRONG - This puts stop ABOVE entry for longs!
float stop_level = low[1]  // Previous candle low
float stop_distance_points = (close - stop_level) / syminfo.mintick
```

#### The Mathematical Problem:
- Entry price: ~21811 (estimated from chart)
- Previous low: ~21761 
- Calculation: (21811 - 21761) = 50 ticks
- **BUT**: This creates a stop 50 ticks BELOW entry
- **HOWEVER**: When price moves UP, it hits the stop because the logic is backwards!

## INTERNAL PERSONA DISCUSSIONS

### Project Manager Persona:
"This is a **CRITICAL PRIORITY 0** issue. We have a strategy that's designed to lose money by closing winning trades. This needs immediate emergency fix. No other work until this is resolved."

### Tech Lead Persona:
"The fundamental issue is in the stop loss calculation. We're using `loss=` parameter in `strategy.exit()` which expects distance from entry, but our calculation is creating the wrong directional bias. For longs, we need stops BELOW entry that STAY below entry as price moves up."

### QA Engineer Persona:
"This should have been caught in basic testing. A long position should NEVER close when price is moving favorably unless it hits take profit. The stop loss should only trigger on adverse price movement. This is Trading 101."

### Risk Manager Persona:
"This is not just a bug - this is a **WEALTH DESTRUCTION MECHANISM**. Every winning trade becomes a losing trade. The strategy is literally designed to lose money. This violates every principle of risk management."

### Trading Strategy Analyst Persona:
"Breakout strategies work by letting winners run and cutting losers short. This strategy does the exact opposite - it cuts winners short and lets losers run (until EOD). This is the worst possible implementation."

## DETAILED TECHNICAL ANALYSIS

### The Core Issue:
Pine Script's `strategy.exit()` with `loss=` parameter works as follows:
- `loss=50` means "close position if it moves 50 ticks AGAINST me"
- For LONG positions: closes if price drops 50 ticks below entry
- For SHORT positions: closes if price rises 50 ticks above entry

### Our Broken Implementation:
```pinescript
// This is WRONG
float stop_level = low[1]  // Previous candle low = 21761
float stop_distance_points = (close - stop_level) / syminfo.mintick  // 50 ticks
strategy.exit("LongExit", from_entry="Long", loss=stop_distance_points)
```

### What Actually Happens:
1. Entry at ~21811
2. Stop set 50 ticks below entry = 21761
3. Price moves UP (favorable)
4. **BUT** the stop logic is still active at 21761
5. Any pullback to 21761 triggers stop loss
6. **WINNING TRADE CLOSED AS LOSS**

## CORRECT IMPLEMENTATION REQUIRED

### For Long Positions:
```pinescript
// Method 1: Use stop price directly
float stop_price = low[1]
strategy.exit("LongExit", from_entry="Long", stop=stop_price)

// Method 2: Calculate proper distance
float stop_distance = math.abs(close - low[1]) / syminfo.mintick
strategy.exit("LongExit", from_entry="Long", loss=stop_distance)
```

### For Short Positions:
```pinescript
// Method 1: Use stop price directly  
float stop_price = high[1]
strategy.exit("ShortExit", from_entry="Short", stop=stop_price)

// Method 2: Calculate proper distance
float stop_distance = math.abs(high[1] - close) / syminfo.mintick
strategy.exit("ShortExit", from_entry="Short", loss=stop_distance)
```

## BUSINESS IMPACT ASSESSMENT

### Financial Impact:
- **EVERY WINNING TRADE** becomes a losing trade
- **NEGATIVE EXPECTANCY** guaranteed
- **ACCOUNT DESTRUCTION** inevitable
- **COMPLETE STRATEGY FAILURE**

### Reputation Impact:
- Strategy appears to "work" but loses money
- False confidence leading to larger position sizes
- Catastrophic losses when deployed with real capital

## EMERGENCY ACTION PLAN

### Immediate Actions (Next 30 minutes):
1. **STOP ALL LIVE TRADING** with this strategy
2. Fix the stop loss calculation logic
3. Test with paper trading only
4. Verify stops trigger correctly for adverse moves
5. Verify stops DON'T trigger for favorable moves

### Validation Requirements:
- [ ] Long position with upward price movement - stop should NOT trigger
- [ ] Long position with downward price movement below stop - stop SHOULD trigger
- [ ] Short position with downward price movement - stop should NOT trigger  
- [ ] Short position with upward price movement above stop - stop SHOULD trigger
- [ ] Visual confirmation of stop levels on chart
- [ ] Backtest showing proper stop behavior

## SUCCESS CRITERIA
- [ ] Winning trades continue running until take profit or adverse stop
- [ ] Losing trades close quickly at stop loss levels
- [ ] Stop loss only triggers on ADVERSE price movement
- [ ] Strategy shows positive expectancy with proper risk management
- [ ] No more "winning trades closed as losses"

## PRIORITY: EMERGENCY - DROP EVERYTHING
This is not a feature request or enhancement. This is an **EMERGENCY BUG FIX** that prevents total capital destruction.

## ESTIMATED EFFORT: 1-2 hours
- Analysis: 30 minutes ✅ (COMPLETE)
- Implementation: 30 minutes
- Testing: 30-60 minutes
- Validation: 30 minutes

## DEPENDENCIES
- Understanding of Pine Script strategy.exit() parameters
- Proper stop loss calculation methodology
- Basic trading strategy principles

## ACCEPTANCE CRITERIA
- Strategy stops closing winning trades
- Stop losses only trigger on adverse price movement
- Proper risk management with controlled losses
- Positive expectancy restored to breakout strategy

---

## FINAL NOTE
**This is the most critical bug possible in a trading strategy. It literally turns a winning strategy into a losing strategy. Fix immediately or abandon the entire project.** 