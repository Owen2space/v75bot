# ML Trading Enhancement - Requirements

## 1. Overview

### Current State
- **Existing Strategy:** V75 trading bot with rule-based ForexStrategy
- **Performance:** 671 trades/year, 34.7% win rate, $211 profit (422% ROI), PF 1.24
- **Status:** Profitable but thin edge, validated on 1 year of data

### Proposed Enhancement
Add Machine Learning layer to:
1. Improve trade quality (increase win rate or profit factor)
2. Adapt to changing market conditions
3. Filter out low-probability setups
4. Optimize entry/exit timing

### Success Criteria
- **Minimum:** Maintain current profitability (PF ≥ 1.24)
- **Target:** Increase profit factor to 1.35+ or win rate to 40%+
- **Constraint:** Must not overfit (validate on out-of-sample data)

---

## 2. Business Requirements

### BR-1: Enhance Existing Strategy
**Priority:** HIGH  
**Description:** ML should enhance, not replace, the current rule-based strategy  
**Rationale:** Current strategy is profitable and validated. ML adds intelligence on top.

**Acceptance Criteria:**
- Rule-based strategy remains as baseline
- ML acts as filter or confidence scorer
- Can toggle ML on/off for comparison
- Fallback to rules-only if ML fails

### BR-2: Improve Trade Quality
**Priority:** HIGH  
**Description:** Increase profitability through better trade selection

**Options:**
1. **Increase Win Rate:** 34.7% → 40%+ (filter out losers)
2. **Increase Profit Factor:** 1.24 → 1.35+ (better R:R or win rate)
3. **Reduce Drawdown:** Avoid trades during unfavorable conditions
4. **Optimize Exits:** Better TP/SL placement using ML

**Acceptance Criteria:**
- Backtest shows improvement over baseline
- Improvement validated on out-of-sample data
- Realistic expectations (40-50% of backtest in live)

### BR-3: Adapt to Market Conditions
**Priority:** MEDIUM  
**Description:** Detect and adapt to different market regimes

**Market Regimes:**
- Trending (strong directional moves)
- Ranging (sideways, choppy)
- High volatility (spikes, news events)
- Low volatility (quiet periods)

**Acceptance Criteria:**
- ML identifies current regime
- Strategy parameters adjust per regime
- Performance improves in each regime vs baseline

### BR-4: Maintain Robustness
**Priority:** HIGH  
**Description:** Prevent overfitting and ensure live performance

**Acceptance Criteria:**
- Train/validation/test split (60/20/20)
- Walk-forward validation
- Out-of-sample performance within 20% of in-sample
- Regular retraining schedule defined

---

## 3. Functional Requirements

### FR-1: ML Model Integration
**Description:** Integrate ML model into trading pipeline

**Components:**
1. **Feature Engineering:** Extract features from market data
2. **Model Training:** Train ML model on historical data
3. **Prediction:** Generate predictions for live trades
4. **Integration:** Use predictions in trading decisions

**Acceptance Criteria:**
- Model loads at bot startup
- Predictions generated in <100ms
- Graceful fallback if model fails
- Logging of all predictions

### FR-2: Feature Engineering
**Description:** Extract relevant features from market data

**Feature Categories:**
1. **Technical Indicators:**
   - EMA slopes, RSI, ATR, VWAP
   - Bollinger Bands, MACD
   - Volume indicators

2. **Price Action:**
   - Candle patterns
   - Support/resistance levels
   - Trend strength

3. **Market Context:**
   - Time of day
   - Day of week
   - Recent volatility
   - Recent win/loss streak

4. **Strategy Signals:**
   - Current rule-based score
   - Which rules triggered
   - Signal strength

**Acceptance Criteria:**
- 20-50 features extracted per trade
- Features normalized/scaled
- No look-ahead bias
- Feature importance analysis available

### FR-3: Model Training Pipeline
**Description:** Train and validate ML models

**Models to Test:**
1. **Random Forest** (recommended for start)
2. **XGBoost** (better performance)
3. **Neural Network** (if needed)
4. **Ensemble** (combine multiple models)

**Training Process:**
1. Load historical data (1+ years)
2. Extract features for all historical trades
3. Label trades (WIN/LOSS)
4. Split data (train/val/test)
5. Train model
6. Validate performance
7. Save model

**Acceptance Criteria:**
- Automated training script
- Cross-validation implemented
- Model versioning
- Performance metrics logged
- Model artifacts saved

### FR-4: Prediction & Decision Making
**Description:** Use ML predictions in trading decisions

**Approaches:**
1. **Filter:** Only trade if ML predicts WIN with >60% confidence
2. **Score Adjustment:** Adjust rule-based score using ML confidence
3. **Dynamic R:R:** Adjust TP/SL based on ML prediction
4. **Regime Detection:** Trade only in favorable regimes

**Acceptance Criteria:**
- Prediction confidence score (0-1)
- Clear decision logic
- Configurable thresholds
- A/B testing capability

### FR-5: Model Monitoring & Retraining
**Description:** Monitor model performance and retrain when needed

**Monitoring:**
- Track prediction accuracy
- Compare ML vs baseline performance
- Detect model drift
- Alert if performance degrades

**Retraining:**
- Retrain monthly or when drift detected
- Use rolling window (last 6-12 months)
- Validate before deployment
- Keep model history

**Acceptance Criteria:**
- Automated monitoring dashboard
- Retraining script
- Model comparison tools
- Rollback capability

---

## 4. Non-Functional Requirements

### NFR-1: Performance
- Model prediction: <100ms
- Feature extraction: <50ms
- Total overhead: <200ms per trade
- No impact on existing bot speed

### NFR-2: Reliability
- Model must not crash bot
- Fallback to rule-based if ML fails
- Graceful error handling
- Comprehensive logging

### NFR-3: Maintainability
- Clear code structure
- Documented feature engineering
- Model versioning
- Easy to update/retrain

### NFR-4: Testability
- Unit tests for feature engineering
- Backtesting with ML enabled
- A/B testing framework
- Performance comparison tools

---

## 5. Data Requirements

### DR-1: Training Data
**Source:** Historical V75 M15 data  
**Period:** Minimum 1 year, ideally 2-3 years  
**Size:** ~35,000 bars/year

**Required Fields:**
- OHLCV data
- Calculated indicators
- Trade outcomes (WIN/LOSS)
- Trade metadata (entry, exit, P&L)

### DR-2: Feature Storage
**Format:** CSV or Parquet  
**Structure:**
```
timestamp, feature1, feature2, ..., featureN, outcome, pnl
```

**Size Estimate:**
- 671 trades/year × 50 features × 2 years = ~67,000 data points
- Storage: <10MB

### DR-3: Model Storage
**Format:** Pickle or ONNX  
**Location:** `models/v75_ml_model_v1.pkl`  
**Versioning:** Include date and performance metrics in filename

---

## 6. Use Cases

### UC-1: Train Initial Model
**Actor:** Developer  
**Precondition:** Historical data available  
**Flow:**
1. Run feature extraction on historical data
2. Label all historical trades
3. Train ML model
4. Validate on test set
5. Save model if performance acceptable

**Postcondition:** Trained model ready for backtesting

### UC-2: Backtest with ML
**Actor:** Developer  
**Precondition:** Trained model exists  
**Flow:**
1. Load ML model
2. Run backtest with ML filtering
3. Compare vs baseline (no ML)
4. Analyze improvement

**Postcondition:** ML performance validated

### UC-3: Live Trading with ML
**Actor:** Trading Bot  
**Precondition:** ML model validated  
**Flow:**
1. Bot detects trading signal (rule-based)
2. Extract features for current market state
3. Get ML prediction
4. If ML confidence > threshold, execute trade
5. Log prediction and outcome

**Postcondition:** Trade executed with ML enhancement

### UC-4: Monitor & Retrain
**Actor:** Automated System  
**Precondition:** Bot running with ML  
**Flow:**
1. Track ML prediction accuracy weekly
2. If accuracy drops >10%, trigger retraining
3. Retrain on recent data
4. Validate new model
5. Deploy if improved

**Postcondition:** Model stays current

---

## 7. Risks & Mitigation

### Risk 1: Overfitting
**Probability:** HIGH  
**Impact:** HIGH  
**Mitigation:**
- Strict train/val/test split
- Walk-forward validation
- Regularization in models
- Monitor out-of-sample performance

### Risk 2: Model Drift
**Probability:** MEDIUM  
**Impact:** MEDIUM  
**Mitigation:**
- Regular retraining schedule
- Performance monitoring
- Automated alerts
- Quick rollback capability

### Risk 3: Complexity
**Probability:** MEDIUM  
**Impact:** MEDIUM  
**Mitigation:**
- Start simple (Random Forest)
- Incremental development
- Comprehensive documentation
- Keep rule-based fallback

### Risk 4: No Improvement
**Probability:** MEDIUM  
**Impact:** LOW  
**Mitigation:**
- Set realistic expectations
- Test multiple approaches
- Accept if ML doesn't help
- Current strategy already profitable

---

## 8. Success Metrics

### Primary Metrics
1. **Profit Factor:** Target 1.35+ (current 1.24)
2. **Win Rate:** Target 40%+ (current 34.7%)
3. **Annual Profit:** Target $250+ (current $211)

### Secondary Metrics
1. **Max Drawdown:** Target <40% (current unknown)
2. **Sharpe Ratio:** Target >1.5
3. **Trade Frequency:** Maintain 50-70 trades/month

### Validation Metrics
1. **Out-of-sample Performance:** Within 20% of in-sample
2. **Walk-forward Tests:** Profitable in all periods
3. **Live Performance:** Within 40-60% of backtest

---

## 9. Implementation Phases

### Phase 1: Foundation (Week 1-2)
- Set up ML infrastructure
- Implement feature engineering
- Create training pipeline
- Train initial Random Forest model

### Phase 2: Validation (Week 3)
- Backtest with ML
- Compare vs baseline
- Optimize thresholds
- Validate on out-of-sample data

### Phase 3: Integration (Week 4)
- Integrate ML into bot
- Add monitoring
- Paper trade with ML
- Compare live vs backtest

### Phase 4: Optimization (Week 5-6)
- Try advanced models (XGBoost)
- Feature selection
- Hyperparameter tuning
- Ensemble methods

### Phase 5: Production (Week 7-8)
- Deploy to live trading
- Set up retraining schedule
- Create monitoring dashboard
- Document everything

---

## 10. Open Questions

1. **Which ML approach to prioritize?**
   - Filter (only trade high-confidence signals)?
   - Score adjustment (modify rule-based score)?
   - Dynamic parameters (adjust TP/SL per trade)?

2. **How much historical data needed?**
   - 1 year sufficient?
   - Need 2-3 years for robustness?

3. **Retraining frequency?**
   - Monthly?
   - When performance degrades?
   - Continuous learning?

4. **Feature selection?**
   - Start with all features?
   - Use feature importance to prune?
   - Domain knowledge to select?

5. **Model complexity?**
   - Start simple (Random Forest)?
   - Go advanced (Neural Networks)?
   - Ensemble from start?

---

## 11. Dependencies

### Technical Dependencies
- Python ML libraries: scikit-learn, xgboost, pandas
- Feature storage: CSV or database
- Model versioning: MLflow or custom
- Monitoring: Prometheus/Grafana or custom

### Data Dependencies
- Historical V75 data (already have ✅)
- Trade history with outcomes (need to generate)
- Feature engineering pipeline (need to build)

### Knowledge Dependencies
- ML expertise (basic to intermediate)
- Trading domain knowledge (have ✅)
- Backtesting framework (have ✅)

---

## 12. Constraints

### Technical Constraints
- Must run on Windows
- Must integrate with existing bot
- Must not slow down trading
- Must be maintainable by one person

### Business Constraints
- $50 account (can't afford losses during testing)
- Must paper trade before live
- Must maintain current profitability
- Can't risk existing working strategy

### Time Constraints
- 6-8 weeks for full implementation
- 2-4 weeks for MVP
- Must validate before live deployment

---

## Next Steps

1. **Review & Approve Requirements**
2. **Create Design Document**
3. **Implement Phase 1 (Foundation)**
4. **Validate & Iterate**

---

*Requirements Version: 1.0*  
*Created: 2026-02-21*  
*Status: Draft - Awaiting Review*
