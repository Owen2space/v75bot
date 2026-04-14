//+------------------------------------------------------------------+
//|                                          V75_Bot_Visualizer.mq5 |
//|                                  Visualizes Python Bot Strategy |
//|                                                                  |
//+------------------------------------------------------------------+
#property copyright "V75 Trading Bot Visualizer"
#property link      ""
#property version   "1.00"
#property indicator_chart_window
#property indicator_buffers 6
#property indicator_plots   6

// EMA Lines
#property indicator_label1  "EMA 20"
#property indicator_type1   DRAW_LINE
#property indicator_color1  clrDodgerBlue
#property indicator_style1  STYLE_SOLID
#property indicator_width1  2

#property indicator_label2  "EMA 50"
#property indicator_type2   DRAW_LINE
#property indicator_color2  clrRed
#property indicator_style2  STYLE_SOLID
#property indicator_width2  2

// Entry Zone Fill
#property indicator_label3  "Zone Upper"
#property indicator_type3   DRAW_LINE
#property indicator_color3  clrLimeGreen
#property indicator_style3  STYLE_DOT
#property indicator_width3  1

#property indicator_label4  "Zone Lower"
#property indicator_type4   DRAW_LINE
#property indicator_color4  clrLimeGreen
#property indicator_style4  STYLE_DOT
#property indicator_width4  1

// Signal Arrows
#property indicator_label5  "Long Signal"
#property indicator_type5   DRAW_ARROW
#property indicator_color5  clrLime
#property indicator_width5  3

#property indicator_label6  "Short Signal"
#property indicator_type6   DRAW_ARROW
#property indicator_color6  clrRed
#property indicator_width6  3

// Input parameters
input int EMA_Fast = 20;           // EMA Fast Period
input int EMA_Slow = 50;           // EMA Slow Period
input int RSI_Period = 14;         // RSI Period
input int ATR_Period = 14;         // ATR Period
input double RSI_Long_Min = 52.0;  // RSI Long Minimum
input double RSI_Short_Max = 48.0; // RSI Short Maximum
input double RSI_Dip_Long = 42.0;  // RSI Dip for Long
input double RSI_Peak_Short = 58.0;// RSI Peak for Short
input bool ShowSignals = true;     // Show Entry Signals
input bool ShowZone = true;        // Show Entry Zone
input bool ShowInfo = true;        // Show Info Panel

// Indicator buffers
double EMA20Buffer[];
double EMA50Buffer[];
double ZoneUpperBuffer[];
double ZoneLowerBuffer[];
double LongSignalBuffer[];
double ShortSignalBuffer[];

// Handles for indicators
int ema20_handle;
int ema50_handle;
int rsi_handle;
int atr_handle;

//+------------------------------------------------------------------+
//| Custom indicator initialization function                         |
//+------------------------------------------------------------------+
int OnInit()
{
   // Set indicator buffers
   SetIndexBuffer(0, EMA20Buffer, INDICATOR_DATA);
   SetIndexBuffer(1, EMA50Buffer, INDICATOR_DATA);
   SetIndexBuffer(2, ZoneUpperBuffer, INDICATOR_DATA);
   SetIndexBuffer(3, ZoneLowerBuffer, INDICATOR_DATA);
   SetIndexBuffer(4, LongSignalBuffer, INDICATOR_DATA);
   SetIndexBuffer(5, ShortSignalBuffer, INDICATOR_DATA);
   
   // Set arrow codes
   PlotIndexSetInteger(4, PLOT_ARROW, 233); // Up arrow
   PlotIndexSetInteger(5, PLOT_ARROW, 234); // Down arrow
   
   // Create indicator handles
   ema20_handle = iMA(_Symbol, PERIOD_CURRENT, EMA_Fast, 0, MODE_EMA, PRICE_CLOSE);
   ema50_handle = iMA(_Symbol, PERIOD_CURRENT, EMA_Slow, 0, MODE_EMA, PRICE_CLOSE);
   rsi_handle = iRSI(_Symbol, PERIOD_CURRENT, RSI_Period, PRICE_CLOSE);
   atr_handle = iATR(_Symbol, PERIOD_CURRENT, ATR_Period);
   
   if(ema20_handle == INVALID_HANDLE || ema50_handle == INVALID_HANDLE || 
      rsi_handle == INVALID_HANDLE || atr_handle == INVALID_HANDLE)
   {
      Print("Error creating indicator handles");
      return(INIT_FAILED);
   }
   
   IndicatorSetString(INDICATOR_SHORTNAME, "V75 Bot Strategy");
   IndicatorSetInteger(INDICATOR_DIGITS, _Digits);
   
   return(INIT_SUCCEEDED);
}

//+------------------------------------------------------------------+
//| Custom indicator iteration function                              |
//+------------------------------------------------------------------+
int OnCalculate(const int rates_total,
                const int prev_calculated,
                const datetime &time[],
                const double &open[],
                const double &high[],
                const double &low[],
                const double &close[],
                const long &tick_volume[],
                const long &volume[],
                const int &spread[])
{
   if(rates_total < EMA_Slow + 10)
      return(0);
   
   int start = prev_calculated > 0 ? prev_calculated - 1 : 0;
   
   // Get indicator data
   double ema20[], ema50[], rsi[], atr[];
   ArraySetAsSeries(ema20, true);
   ArraySetAsSeries(ema50, true);
   ArraySetAsSeries(rsi, true);
   ArraySetAsSeries(atr, true);
   
   int copy_bars = rates_total - start;
   if(CopyBuffer(ema20_handle, 0, 0, copy_bars, ema20) <= 0) return(0);
   if(CopyBuffer(ema50_handle, 0, 0, copy_bars, ema50) <= 0) return(0);
   if(CopyBuffer(rsi_handle, 0, 0, copy_bars, rsi) <= 0) return(0);
   if(CopyBuffer(atr_handle, 0, 0, copy_bars, atr) <= 0) return(0);
   
   ArraySetAsSeries(close, true);
   ArraySetAsSeries(high, true);
   ArraySetAsSeries(low, true);
   
   // Calculate for each bar
   for(int i = start; i < rates_total && !IsStopped(); i++)
   {
      int idx = rates_total - 1 - i;
      
      // Copy EMA values
      EMA20Buffer[i] = ema20[idx];
      EMA50Buffer[i] = ema50[idx];
      
      // Draw entry zone
      if(ShowZone)
      {
         ZoneUpperBuffer[i] = ema20[idx];
         ZoneLowerBuffer[i] = ema50[idx];
      }
      else
      {
         ZoneUpperBuffer[i] = EMPTY_VALUE;
         ZoneLowerBuffer[i] = EMPTY_VALUE;
      }
      
      // Initialize signal buffers
      LongSignalBuffer[i] = EMPTY_VALUE;
      ShortSignalBuffer[i] = EMPTY_VALUE;
      
      // Check for signals (only on closed bars)
      if(ShowSignals && idx >= 5 && i < rates_total - 1)
      {
         // Check LONG signal
         bool long_signal = CheckLongSignal(idx, ema20, ema50, rsi, atr, close);
         if(long_signal)
         {
            LongSignalBuffer[i] = low[idx] - atr[idx] * 0.5;
         }
         
         // Check SHORT signal
         bool short_signal = CheckShortSignal(idx, ema20, ema50, rsi, atr, close);
         if(short_signal)
         {
            ShortSignalBuffer[i] = high[idx] + atr[idx] * 0.5;
         }
      }
   }
   
   // Draw info panel on chart
   if(ShowInfo)
   {
      DrawInfoPanel(ema20[0], ema50[0], rsi[0], atr[0], close[0]);
   }
   
   return(rates_total);
}

//+------------------------------------------------------------------+
//| Check LONG signal conditions                                      |
//+------------------------------------------------------------------+
bool CheckLongSignal(int idx, const double &ema20[], const double &ema50[], 
                     const double &rsi[], const double &atr[], const double &close[])
{
   // 1. Trend alignment
   if(ema20[idx] <= ema50[idx]) return false;
   if(rsi[idx] <= RSI_Long_Min) return false;
   if(close[idx] <= ema20[idx]) return false;
   
   // 2. Pullback into EMA zone
   bool in_zone = (close[idx] >= ema50[idx] && close[idx] <= ema20[idx] * 1.001);
   if(!in_zone) return false;
   
   // 3. RSI reclaim (was below 42 in last 5 bars, now above 52)
   bool rsi_reclaim = false;
   for(int j = idx; j < idx + 5 && j < ArraySize(rsi); j++)
   {
      if(rsi[j] < RSI_Dip_Long)
      {
         rsi_reclaim = true;
         break;
      }
   }
   if(!rsi_reclaim) return false;
   if(rsi[idx] <= RSI_Long_Min) return false;
   
   // 4. Close above EMA20 (breakout from pullback)
   if(close[idx] <= ema20[idx]) return false;
   
   return true;
}

//+------------------------------------------------------------------+
//| Check SHORT signal conditions                                     |
//+------------------------------------------------------------------+
bool CheckShortSignal(int idx, const double &ema20[], const double &ema50[], 
                      const double &rsi[], const double &atr[], const double &close[])
{
   // 1. Trend alignment
   if(ema20[idx] >= ema50[idx]) return false;
   if(rsi[idx] >= RSI_Short_Max) return false;
   if(close[idx] >= ema20[idx]) return false;
   
   // 2. Pullback into EMA zone
   bool in_zone = (close[idx] <= ema50[idx] && close[idx] >= ema20[idx] * 0.999);
   if(!in_zone) return false;
   
   // 3. RSI reclaim (was above 58 in last 5 bars, now below 48)
   bool rsi_reclaim = false;
   for(int j = idx; j < idx + 5 && j < ArraySize(rsi); j++)
   {
      if(rsi[j] > RSI_Peak_Short)
      {
         rsi_reclaim = true;
         break;
      }
   }
   if(!rsi_reclaim) return false;
   if(rsi[idx] >= RSI_Short_Max) return false;
   
   // 4. Close below EMA20 (breakout from pullback)
   if(close[idx] >= ema20[idx]) return false;
   
   return true;
}

//+------------------------------------------------------------------+
//| Draw information panel on chart                                  |
//+------------------------------------------------------------------+
void DrawInfoPanel(double ema20, double ema50, double rsi_val, double atr_val, double price)
{
   string panel_name = "BotInfoPanel";
   int x = 10;
   int y = 20;
   int line_height = 18;
   
   // Determine trend
   string trend = "NONE";
   color trend_color = clrGray;
   if(ema20 > ema50 && rsi_val > RSI_Long_Min)
   {
      trend = "UPTREND";
      trend_color = clrLime;
   }
   else if(ema20 < ema50 && rsi_val < RSI_Short_Max)
   {
      trend = "DOWNTREND";
      trend_color = clrRed;
   }
   
   // Check if in entry zone
   bool in_long_zone = (price >= ema50 && price <= ema20 * 1.001 && ema20 > ema50);
   bool in_short_zone = (price <= ema50 && price >= ema20 * 0.999 && ema20 < ema50);
   
   string zone_status = "Outside Zone";
   color zone_color = clrGray;
   if(in_long_zone)
   {
      zone_status = "IN LONG ZONE";
      zone_color = clrYellow;
   }
   else if(in_short_zone)
   {
      zone_status = "IN SHORT ZONE";
      zone_color = clrOrange;
   }
   
   // Create labels
   CreateLabel(panel_name + "_title", x, y, "=== V75 BOT STATUS ===", clrWhite, 10);
   y += line_height;
   
   CreateLabel(panel_name + "_trend", x, y, "Trend: " + trend, trend_color, 9);
   y += line_height;
   
   CreateLabel(panel_name + "_zone", x, y, "Status: " + zone_status, zone_color, 9);
   y += line_height;
   
   CreateLabel(panel_name + "_rsi", x, y, StringFormat("RSI: %.1f", rsi_val), clrWhite, 8);
   y += line_height;
   
   CreateLabel(panel_name + "_ema20", x, y, StringFormat("EMA20: %.5f", ema20), clrDodgerBlue, 8);
   y += line_height;
   
   CreateLabel(panel_name + "_ema50", x, y, StringFormat("EMA50: %.5f", ema50), clrRed, 8);
   y += line_height;
   
   CreateLabel(panel_name + "_atr", x, y, StringFormat("ATR: %.5f", atr_val), clrWhite, 8);
   y += line_height;
   
   // Entry conditions
   y += 5;
   CreateLabel(panel_name + "_cond_title", x, y, "Entry Conditions:", clrYellow, 8);
   y += line_height;
   
   // LONG conditions
   bool long_trend = (ema20 > ema50 && rsi_val > RSI_Long_Min);
   CreateLabel(panel_name + "_long_trend", x, y, 
               "Long Trend: " + (long_trend ? "✓" : "✗"), 
               long_trend ? clrLime : clrGray, 8);
   y += line_height;
   
   CreateLabel(panel_name + "_long_zone", x, y, 
               "Long Zone: " + (in_long_zone ? "✓" : "✗"), 
               in_long_zone ? clrLime : clrGray, 8);
   y += line_height;
   
   // SHORT conditions
   bool short_trend = (ema20 < ema50 && rsi_val < RSI_Short_Max);
   CreateLabel(panel_name + "_short_trend", x, y, 
               "Short Trend: " + (short_trend ? "✓" : "✗"), 
               short_trend ? clrRed : clrGray, 8);
   y += line_height;
   
   CreateLabel(panel_name + "_short_zone", x, y, 
               "Short Zone: " + (in_short_zone ? "✓" : "✗"), 
               in_short_zone ? clrRed : clrGray, 8);
   
   ChartRedraw();
}

//+------------------------------------------------------------------+
//| Create text label on chart                                       |
//+------------------------------------------------------------------+
void CreateLabel(string name, int x, int y, string text, color clr, int font_size)
{
   if(ObjectFind(0, name) < 0)
   {
      ObjectCreate(0, name, OBJ_LABEL, 0, 0, 0);
      ObjectSetInteger(0, name, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, name, OBJPROP_ANCHOR, ANCHOR_LEFT_UPPER);
      ObjectSetInteger(0, name, OBJPROP_XDISTANCE, x);
      ObjectSetInteger(0, name, OBJPROP_YDISTANCE, y);
      ObjectSetInteger(0, name, OBJPROP_FONTSIZE, font_size);
      ObjectSetString(0, name, OBJPROP_FONT, "Consolas");
   }
   
   ObjectSetString(0, name, OBJPROP_TEXT, text);
   ObjectSetInteger(0, name, OBJPROP_COLOR, clr);
}

//+------------------------------------------------------------------+
//| Cleanup on deinit                                                |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   // Remove all objects created by indicator
   ObjectsDeleteAll(0, "BotInfoPanel");
   
   // Release indicator handles
   IndicatorRelease(ema20_handle);
   IndicatorRelease(ema50_handle);
   IndicatorRelease(rsi_handle);
   IndicatorRelease(atr_handle);
}
//+------------------------------------------------------------------+
