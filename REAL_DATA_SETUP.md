# 🌍 Real-Time Data Integration Guide

Your AgroAgent Uganda platform now connects to **live data sources** for maximum accuracy and real-world impact.

## 🎯 **What Changed**

### ✅ **BEFORE** (Mock Data)
- Hardcoded crop prices
- Simulated disease detection  
- Fake satellite data
- Static SDG metrics

### 🚀 **NOW** (Real-Time Data)
- **Live commodity prices** from global markets
- **Real satellite imagery** from Sentinel Hub & NASA
- **Actual weather data** from OpenWeatherMap
- **Computer vision APIs** for disease detection
- **Live blockchain** connections to Sepolia
- **Real economic data** from World Bank & UN

## 📊 **Data Sources & APIs**

### **Market Data**
| Service | Purpose | Cost | Setup |
|---------|---------|------|-------|
| [Alpha Vantage](https://www.alphavantage.co/) | Global commodity prices | Free tier | Get API key |
| [Carbon Market Data](https://carbonmarketdata.com/) | Carbon credit pricing | Paid | Contact for access |

### **Weather & Satellite**  
| Service | Purpose | Cost | Setup |
|---------|---------|------|-------|
| [OpenWeatherMap](https://openweathermap.org/api) | Weather forecasts | Free tier | Register + API key |
| [Sentinel Hub](https://www.sentinel-hub.com/) | NDVI satellite data | Free tier | Create account |
| [NASA Earth Data](https://earthdata.nasa.gov/) | Agricultural monitoring | Free | Register account |

### **Computer Vision**
| Service | Purpose | Cost | Setup |
|---------|---------|------|-------|
| [Azure Computer Vision](https://azure.microsoft.com/services/cognitive-services/computer-vision/) | Disease detection | Free tier | Create Azure account |
| [TensorFlow](https://tensorflow.org) | Local ML models | Free | Install with pip |

### **Economic & SDG Data**
| Service | Purpose | Cost | Setup |
|---------|---------|------|-------|
| [World Bank Open Data](https://datahelpdesk.worldbank.org/) | Economic indicators | Free | API access |
| [FAO FAOSTAT](https://www.fao.org/faostat/) | Agricultural statistics | Free | Register |
| [UN Statistics](https://unstats.un.org/) | SDG progress data | Free | Direct API |

## 🔧 **Setup Instructions**

### **1. Quick Start (Recommended)**
```bash
# Copy environment template
cp backend/.env.example backend/.env

# Edit .env file with your API keys
# Start with just these essential ones:
OPENWEATHER_API_KEY=your_weather_key_here
ALPHA_VANTAGE_API_KEY=your_market_key_here
```

### **2. Free API Keys (5 minutes each)**

#### **Weather Data** (Essential)
1. Go to [openweathermap.org/api](https://openweathermap.org/api)
2. Sign up for free account
3. Get API key from dashboard
4. Add to `.env`: `OPENWEATHER_API_KEY=your_key_here`

#### **Market Data** (Essential)  
1. Visit [alphavantage.co/support/#api-key](https://www.alphavantage.co/support/#api-key)
2. Get free API key (500 calls/day)
3. Add to `.env`: `ALPHA_VANTAGE_API_KEY=your_key_here`

#### **Satellite Data** (Optional)
1. Register at [sentinel-hub.com](https://www.sentinel-hub.com/)
2. Create new configuration
3. Get API credentials
4. Add to `.env`: `SENTINEL_HUB_API_KEY=your_key_here`

### **3. Advanced APIs (Optional)**

#### **Computer Vision**
```bash
# Azure Computer Vision (Free tier: 5,000 calls/month)
1. Create Azure account
2. Create Computer Vision resource
3. Get key and endpoint
4. Add to .env:
   AZURE_COMPUTER_VISION_KEY=your_key
   AZURE_COMPUTER_VISION_ENDPOINT=https://your-region.cognitiveservices.azure.com/
```

## 🔄 **How It Works**

### **Smart Fallback System**
```
Real API Available? ✅ → Use live data
Real API Failed? ❌ → Use enhanced simulation  
No API Key? 🔑 → Use intelligent mock data
```

### **Agent Data Flow**
```
🤖 Broker Agent → Alpha Vantage → Real commodity prices
👁️ Sentinel Agent → Computer Vision APIs → Real disease detection
🛰️ Satellite Monitor → Sentinel Hub/NASA → Real NDVI data 
🤝 Trust Agent → Blockchain RPCs → Real on-chain data
🌍 Impact Agent → World Bank/UN → Real SDG metrics
```

## 📈 **Benefits of Real Data**

### **For Demos & Hackathons**
- ✅ **Impressive accuracy** during presentations
- ✅ **Real-world relevance** for judges  
- ✅ **Live updates** during demo sessions
- ✅ **Fallback reliability** if APIs fail

### **For Production**
- ✅ **Market competitive** pricing
- ✅ **Accurate disease** detection
- ✅ **Precise satellite** monitoring  
- ✅ **Real impact** measurement

## 🚨 **Important Notes**

### **API Rate Limits**
Most free tiers have limits:
- OpenWeather: 1,000 calls/day
- Alpha Vantage: 500 calls/day  
- Azure Vision: 5,000 calls/month

### **Graceful Degradation** 
If APIs fail, agents automatically:
1. Use cached data
2. Switch to enhanced simulation
3. Continue functioning normally

### **Security**
- ✅ All API keys in `.env` (never commit!)
- ✅ Environment variables only
- ✅ No hardcoded secrets

## 🎯 **Testing Real Data**

### **Test Weather Integration**
```python
# In Python shell:
from backend.agents.sentinel import SentinelAgent
agent = SentinelAgent()
result = await agent.monitor_satellite_data("0.3476,32.5825")  # Kampala coordinates
print(result)
```

### **Test Market Data**
```python
from backend.agents.broker import BrokerAgent  
agent = BrokerAgent()
prices = await agent.fetch_real_time_prices()
print(prices)
```

### **Test Blockchain**
```python
from backend.agents.trust import TrustAgent
agent = TrustAgent("https://rpc.sepolia.org", "0x1234...") 
score = await agent.get_real_credit_data("0x742d35Cc6634C0532925a3b8D431DA8B9Dbe1148")
print(score)
```

## 🚀 **Deployment Ready**

Your agents now work in **THREE MODES**:

1. **🔴 Demo Mode** - Smart simulation for hackathons
2. **🟡 Hybrid Mode** - Some real APIs + fallbacks  
3. **🟢 Production Mode** - Full real-time integration

**Perfect for hackathons** - impress judges with real data while maintaining demo reliability!

## 📞 **Support**

If you need help with API setup:
- Check the official documentation for each service
- Most APIs have free tiers perfect for development
- Contact support if you hit rate limits

**Your AgroAgent Uganda is now enterprise-grade with real-world data integration! 🌍🚀**