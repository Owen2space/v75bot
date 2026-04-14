//+------------------------------------------------------------------+
//|                                      V75_Bot_Strategy_Zones.mq5 |
//|                                  Shows bot entry/exit zones     |
//+------------------------------------------------------------------+
#property copyright "Trading Bot Visualizer"
#property link      ""
#property version   "1.00"
#property indicator_chart_window
#property indicator_buffers 6
#property indicator_plots   6

// EMA plots
#property indicator_label1  "EMA20"
#property indicator_type1   DRAW_LINE
#property indicator_color1  clrDodgerBlue
#property indicator_style1  STYLE_SOLID
#property indicator_width1  2

#property indicator_label2  "EMA50"
#property indicator_type2   DRAW_LINE
#property indicator_color2  clrOrangeRed
#property indicator_style2  STYLE_SOLID
#property indicator_width2  2

// Pullback zones
#property indicator_label3  "Long Zone Upper"
#property indicator_type3   DRAW_LINE
#property indicator_color3  clrLimeGreen
#property indicator_style3  STYLE_DOT
#property indicator_width3  1

#property indicator_label4  "Long Zone Lower"
#property indicator_type4   DRAW_LINE
#property indicator_color4  clrLimeGreen
#property indicator_style4  STYLE_DOT
#property indicator_width4  1

#property indicator_label5  "Short Zone Upper"
#property indicator_type5   DRAW_LINE
#property indicator_color5  clrCrimson
#property indicator_style5  STYLE_DOT
#property indicator_width5  1

#property indicator_label6  "Short Zone Lower"
#property indicator_type6   DRAW_LINE
#property indicator_color6  clrCrimson
#property indicator_style6  STYLE_DOT
#property indicator_width6  1

// Input parameters
input int EMA20_Period = 20;
input int EMA50_Period = 50;
input int RSI_Period = 14;

// Indicator buffers
double EMA20Buffer[];
double EMA50Buffer[];
double LongZoneUpper[];
double LongZoneLower[];
double ShortZoneUpper[];
double ShortZoneLower[];

// Handles
int ema20_handle;
int ema50_handle;
int rsi_handle;

//+------------------------------------------------------------------+
//| Custom indicator initialization function                         |
//+------------------------------------------------------------------+
int OnInit()
{
   // Set buffers
   SetIndexBuffer(0, EMA20Buffer, INDICATOR_DATA);
   SetIndexBuffer(1, EMA50Buffer, INDICATOR_DATA);
   SetIndexBuffer(2, LongZoneUpper, INDICATOR_DATA);
   SetIndexBuffer(3, LongZoneLower, INDICATOR_DATA);
   SetIndexBuffer(4, ShortZoneUpper, INDICATOR_DATA);
   SetIndexBuffer(5, ShortZoneLower, INDICATOR_DATA);
   
   // Create indicator handles
   ema20_handle = iMA(_Symbol, _Period, EMA20_Period, 0, MODE_EMA, PRICE_CLOSE);
   ema50_handle = iMA(_Symbol, _Period, EMA50_Period, 0, MODE_EMA, PRICE_CLOSE);
   rsi_handle = iRSI(_Symbol, _Period, RSI_Period, PRICE_CLOSE);
   
   if(ema20_handle == INVALID_HANDLE || ema50_handle == INVALID_HANDLE || rsi_handle == INVALID_HANDLE)
   {
      Print("Error creating indicator handles");
      return(INIT_FAILED);
   }
   
   // Set indicator name
   IndicatorSetString(INDICATOR_SHORTNAME, "Bot Strategy Zones");
   
   // Set empty value
   PlotIndexSetDouble(0, PLOT_EMPTY_VALUE, 0);
   PlotIndexSetDouble(1, PLOT_EMPTY_VALUE, 0);
   PlotIndexSetDouble(2, PLOT_EMPTY_VALUE, 0);
   PlotIndexSetDouble(3, PLOT_EMPTY_VALUE, 0);
   PlotIndexSetDouble(4, PLOT_EMPTY_VALUE, 0);
   PlotIndexSetDouble(5, PLOT_EMPTY_VALUE, 0);
   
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
   int start = prev_calculated > 0 ? prev_calculated - 1 : 0;
   
   // Copy EMA values
   if(CopyBuffer(ema20_handle, 0, 0, rates_total, EMA20Buffer) <= 0)
      return(0);
   if(CopyBuffer(ema50_handle, 0, 0, rates_total, EMA50Buffer) <= 0)
      return(0);
   
   // Get RSI values
   double rsi[];
   ArraySetAsSeries(rsi, true);
   if(CopyBuffer(rsi_handle, 0, 0, rates_total, rsi) <= 0)
      return(0);
   
   // Calculate zones
   for(int i = start; i < rates_total; i++)
   {
      // Determine trend direction
      bool bullish_trend = (EMA20Buffer[i] > EMA50Buffer[i] && rsi[i] > 52);
      bool bearish_trend = (EMA20Buffer[i] < EMA50Buffer[i] && rsi[i] < 48);
      
      // LONG entry zone (when in uptrend)
      if(bullish_trend)
      {
         LongZoneUpper[i] = EMA20Buffer[i] * 1.001;  // Slightly above EMA20
         LongZoneLower[i] = EMA50Buffer[i];          // Down to EMA50
         ShortZoneUpper[i] = 0;
         ShortZoneLower[i] = 0;
      }
      // SHORT entry zone (when in downtrend)
      else if(bearish_trend)
      {
         ShortZoneUpper[i] = EMA50Buffer[i];          // Up to EMA50
         ShortZoneLower[i] = EMA20Buffer[i] * 0.999;  // Slightly below EMA20
         LongZoneUpper[i] = 0;
         LongZoneLower[i] = 0;
      }
      // No clear trend
      else
      {
         LongZoneUpper[i] = 0;
         LongZoneLower[i] = 0;
         ShortZoneUpper[i] = 0;
         ShortZoneLower[i] = 0;
      }
   }
   
   // Draw text on chart showing current status
   DrawCurrentStatus(close[rates_total-1], EMA20Buffer[rates_total-1], 
                     EMA50Buffer[rates_total-1], rsi[0]);
   
   return(rates_total);
}

//+------------------------------------------------------------------+
//| Draw current market status                                       |
//+------------------------------------------------------------------+
void DrawCurrentStatus(double price, double ema20, double ema50, double rsi_val)
{
   string status = "";
   color text_color = clrWhite;
   
   // Determine trend
   if(ema20 > ema50 && rsi_val > 52)
   {
      status = "UPTREND - Wait for pullback to GREEN zone";
      text_color = clrLimeGreen;
   }
   else if(ema20 < ema50 && rsi_val < 48)
   {
      status = "DOWNTREND - Wait for pullback to RED zone";
      text_color = clrCrimson;
   }
   else
   {
      status = "NO CLEAR TREND - Bot waiting";
      text_color = clrYellow;
   }
   
   // Check if price is in entry zone
   bool in_long_zone = (price >= ema50 && price <= ema20 * 1.001 && ema20 > ema50);
   bool in_short_zone = (price <= ema50 && price >= ema20 * 0.999 && ema20 < ema50);
   
   if(in_long_zone)
   {
      status = "IN LONG ZONE - Waiting for close above EMA20";
      text_color = clrLime;
   }
   else if(in_short_zone)
   {
      status = "IN SHORT ZONE - Waiting for close below EMA20";
      text_color = clrRed;
   }
   
   // Create or update text object
   string obj_name = "BotStatus";
   if(ObjectFind(0, obj_name) < 0)
   {
      ObjectCreate(0, obj_name, OBJ_LABEL, 0, 0, 0);
      ObjectSetInteger(0, obj_name, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, obj_name, OBJPROP_XDISTANCE, 10);
      ObjectSetInteger(0, obj_name, OBJPROP_YDISTANCE, 30);
      ObjectSetInteger(0, obj_name, OBJPROP_FONTSIZE, 10);
   }
   
   ObjectSetString(0, obj_name, OBJPROP_TEXT, status);
   ObjectSetInteger(0, obj_name, OBJPROP_COLOR, text_color);
   
   // Show RSI value
   string rsi_obj = "BotRSI";
   if(ObjectFind(0, rsi_obj) < 0)
   {
      ObjectCreate(0, rsi_obj, OBJ_LABEL, 0, 0, 0);
      ObjectSetInteger(0, rsi_obj, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, rsi_obj, OBJPROP_XDISTANCE, 10);
      ObjectSetInteger(0, rsi_obj, OBJPROP_YDISTANCE, 50);
      ObjectSetInteger(0, rsi_obj, OBJPROP_FONTSIZE, 9);
      ObjectSetInteger(0, rsi_obj, OBJPROP_COLOR, clrWhite);
   }
   
   ObjectSetString(0, rsi_obj, OBJPROP_TEXT, StringFormat("RSI: %.1f (Need >52 for long, <48 for short)", rsi_val));
}

//+------------------------------------------------------------------+
//| Cleanup on deinit                                                |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   ObjectDelete(0, "BotStatus");
   ObjectDelete(0, "BotRSI");
   
   IndicatorRelease(ema20_handle);
   IndicatorRelease(ema50_handle);
   IndicatorRelease(rsi_handle);
}
