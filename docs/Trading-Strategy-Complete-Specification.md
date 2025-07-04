# BOS Reversal Strategy - Complete Specification Document

## EXECUTIVE SUMMARY
This document defines the complete trading strategy logic, user stories, edge cases, and implementation requirements for the Break of Structure (BOS) Reversal Strategy. **MAXIMUM 3 TRADES PER DAY**.

---

## CORE STRATEGY RULES

### Daily Trade Limits
- **MAXIMUM 3 TRADES PER DAY** - NO EXCEPTIONS
- **MAXIMUM 1 SUCCESSFUL BOS** per direction per day
- **MAXIMUM 1 FAILURE** allowed before success
- **IMMEDIATE REVERSAL** after 50-tick profit or MACD flip

### Trade Sequence Logic
1. **First BOS Attempt** (Long or Short)
2. **Optional Second Attempt** (same direction if first failed)
3. **Mandatory Reversal** (opposite direction after success)

---

## USER STORIES

### US-001: Daily Range Setup
**As a trader, I want the system to identify the Daily Range (DR) during 9:30-10:00 AM EST so that I have clear breakout levels.**

**Acceptance Criteria:**
- [ ] DR calculated only during 9:30-10:00 AM EST
- [ ] DR High = highest price during DR session
- [ ] DR Low = lowest price during DR session
- [ ] DR levels plotted on chart with orange lines
- [ ] DR levels remain static after 10:00 AM

### US-002: First BOS Entry
**As a trader, I want to enter a position when price breaks above DR High or below DR Low during 10:00-17:00 EST so that I can capture breakout momentum.**

**Acceptance Criteria:**
- [ ] Long entry when close > DR High AND close[1] <= DR High
- [ ] Short entry when close < DR Low AND close[1] >= DR Low
- [ ] Only during 10:00-17:00 EST signal session
- [ ] Stop loss = previous candle's low (long) or high (short)
- [ ] Take profit = 200 ticks from entry
- [ ] Maximum 1 attempt per direction per day

### US-003: Failed BOS Recovery
**As a trader, I want a second chance to enter the same direction if my first BOS attempt fails, but only once per direction per day.**

**Acceptance Criteria:**
- [ ] Second attempt allowed ONLY if first attempt hit stop loss
- [ ] Same entry conditions as first attempt
- [ ] Same stop loss and take profit rules
- [ ] After second failure, NO MORE attempts in that direction
- [ ] Track failed attempts per direction per day

### US-004: Successful BOS Profit Taking
**As a trader, I want to close my position when I achieve 50+ ticks profit so that I can secure gains and prepare for reversal.**

**Acceptance Criteria:**
- [ ] Monitor position P&L in real-time
- [ ] Close position when profit >= 50 ticks (200 points for NQ)
- [ ] Mark direction as "successful" for the day
- [ ] Enable reversal trading in opposite direction
- [ ] No more attempts in original direction

### US-005: MACD Reversal Setup
**As a trader, I want to reverse my position when MACD changes color after a successful BOS so that I can capture counter-trend moves.**

**Acceptance Criteria:**
- [ ] Monitor MACD histogram color changes
- [ ] After successful long + 50 tick profit: wait for MACD red
- [ ] After successful short + 50 tick profit: wait for MACD green
- [ ] Enter reversal position immediately on MACD flip
- [ ] Use MACD period extremes as stop loss levels

### US-006: Daily Reset
**As a trader, I want all counters and flags to reset at the start of each trading day so that I have fresh opportunities.**

**Acceptance Criteria:**
- [ ] Reset at start of new trading day (EST timezone)
- [ ] Clear all success/failure flags
- [ ] Reset trade counters to zero
- [ ] Clear stored entry prices
- [ ] Reset MACD period tracking

---

## DETAILED LOGIC SPECIFICATIONS

### Trade State Management

#### Daily Flags (Reset each day):
```pinescript
var bool long_attempted_today = false      // First long attempt made
var bool short_attempted_today = false     // First short attempt made
var bool long_failed_once = false          // Long attempt failed once
var bool short_failed_once = false         // Short attempt failed once
var bool long_succeeded_today = false      // Long achieved 50+ tick profit
var bool short_succeeded_today = false     // Short achieved 50+ tick profit
var int trades_today = 0                   // Total trades executed (MAX 3)
```

#### Entry Conditions Logic:

**First Long Attempt:**
```pinescript
bool can_enter_long = not long_attempted_today and 
                      trades_today < 3 and 
                      bos_long_signal and 
                      in_signal_session
```

**Second Long Attempt (Recovery):**
```pinescript
bool can_retry_long = long_attempted_today and 
                      long_failed_once and 
                      not long_succeeded_today and 
                      trades_today < 3 and 
                      bos_long_signal and 
                      in_signal_session
```

**Reversal Short (After Long Success):**
```pinescript
bool can_reversal_short = long_succeeded_today and 
                          macd_red and 
                          trades_today < 3 and 
                          in_signal_session
```

### Stop Loss Logic

#### Absolute Price Levels:
- **Long Stop**: `stop_price = low[1]` (previous candle low)
- **Short Stop**: `stop_price = high[1]` (previous candle high)
- **Reversal Long Stop**: `stop_price = last_red_period_low`
- **Reversal Short Stop**: `stop_price = last_green_period_high`

#### Implementation:
```pinescript
strategy.exit("LongExit", from_entry="Long", stop=stop_price, profit=200)
```

### Profit Monitoring

#### Real-time P&L Tracking:
```pinescript
// For long positions
if strategy.position_size > 0 and not na(long_entry_price)
    float current_profit_ticks = (close - long_entry_price) / syminfo.mintick
    if current_profit_ticks >= 50
        long_succeeded_today := true
        strategy.close("Long", comment="50+ Tick Profit")

// For short positions  
if strategy.position_size < 0 and not na(short_entry_price)
    float current_profit_ticks = (short_entry_price - close) / syminfo.mintick
    if current_profit_ticks >= 50
        short_succeeded_today := true
        strategy.close("Short", comment="50+ Tick Profit")
```

---

## EDGE CASES & SCENARIOS

### Edge Case 1: Multiple BOS Signals Same Candle
**Scenario**: Price breaks both DR High and DR Low on same candle
**Resolution**: First signal processed wins, second signal ignored

### Edge Case 2: BOS at Session End
**Scenario**: BOS signal occurs at 16:59 EST
**Resolution**: Enter trade, but close at 17:00 EST regardless of P&L

### Edge Case 3: Gap Opening Above/Below DR
**Scenario**: Market opens with gap beyond DR levels
**Resolution**: No BOS signal generated, wait for intraday break

### Edge Case 4: MACD Flip During Position
**Scenario**: MACD changes while holding position, before 50-tick profit
**Resolution**: Ignore MACD flip, maintain position until stop/profit

### Edge Case 5: Simultaneous Stop and Profit
**Scenario**: Price hits both stop loss and take profit levels same candle
**Resolution**: Pine Script default behavior (typically stop loss wins)

### Edge Case 6: Three Trades Reached
**Scenario**: Already executed 3 trades, new signal appears
**Resolution**: Ignore all new signals, wait for next day

### Edge Case 7: Weekend Gap
**Scenario**: Friday close to Monday open creates gap
**Resolution**: Daily reset occurs, fresh DR calculation starts

---

## IMPLEMENTATION CHECKLIST

### Core Functions Required:
- [ ] DR calculation and storage
- [ ] BOS signal detection
- [ ] Trade state management
- [ ] Profit monitoring system
- [ ] MACD period tracking
- [ ] Daily reset mechanism
- [ ] Trade counter enforcement

### Validation Requirements:
- [ ] Maximum 3 trades per day enforced
- [ ] No more than 1 successful BOS per direction
- [ ] Proper stop loss placement and execution
- [ ] Accurate profit calculation and monitoring
- [ ] MACD reversal signal detection
- [ ] Session time filtering
- [ ] Daily reset functionality

### Testing Scenarios:
- [ ] Single successful long, then reversal short
- [ ] Failed long, retry long success, then reversal short
- [ ] Two failed longs, no more long attempts
- [ ] Successful short, then reversal long
- [ ] Three trades reached, no more signals
- [ ] End of session position closure
- [ ] Daily reset verification

---

## RISK MANAGEMENT PARAMETERS

### Position Sizing:
- **Default**: 1 contract/share per trade
- **Maximum Risk**: 50 ticks per trade (stop loss)
- **Maximum Reward**: 200 ticks per trade (take profit)
- **Daily Risk**: Maximum 150 ticks (3 trades × 50 ticks)

### Time-based Exits:
- **End of Session**: 17:00 EST - close all positions
- **No Overnight**: All positions closed before market close

---

## SUCCESS METRICS

### Daily Performance Targets:
- **Win Rate**: 60%+ (2 out of 3 trades profitable)
- **Risk/Reward**: 1:4 ratio (50 tick risk, 200 tick reward)
- **Maximum Drawdown**: 150 ticks per day
- **Trade Frequency**: 1-3 trades per day

### Strategy Validation:
- **Backtest Period**: Minimum 3 months
- **Minimum Trades**: 100+ trades for statistical significance
- **Sharpe Ratio**: Target 1.5+
- **Maximum Consecutive Losses**: 5 days

---

## FINAL IMPLEMENTATION NOTES

### Critical Requirements:
1. **NEVER exceed 3 trades per day**
2. **ALWAYS use absolute stop prices, not distances**
3. **ALWAYS monitor real-time P&L for 50-tick exits**
4. **ALWAYS reset daily flags at session start**
5. **ALWAYS close positions at end of session**

### Code Quality Standards:
- All variables explicitly typed
- All edge cases handled
- Comprehensive logging and debugging
- Visual confirmation of all signals
- Proper error handling

---

## APPROVAL CHECKLIST

### Technical Review:
- [ ] All user stories implemented
- [ ] All edge cases handled
- [ ] All logic specifications coded
- [ ] All validation requirements met
- [ ] All testing scenarios passed

### Business Review:
- [ ] Risk management parameters acceptable
- [ ] Performance targets realistic
- [ ] Implementation timeline feasible
- [ ] Resource requirements identified

### Final Sign-off:
- [ ] Project Manager approved
- [ ] Tech Lead approved
- [ ] Risk Manager approved
- [ ] QA Engineer approved
- [ ] Trading Strategy Analyst approved

---

**This document serves as the single source of truth for the BOS Reversal Strategy implementation. Any ambiguities or questions should be resolved by updating this document first, then implementing the code changes.** 