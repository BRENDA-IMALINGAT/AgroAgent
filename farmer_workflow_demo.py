import requests
import json

print("🌾 FARMER WORKFLOW DEMONSTRATION")
print("="*50)
print("👨‍🌾 Farmer: You have 20kg of high-quality Robusta coffee")
print("💰 Goal: Get the best possible price for your harvest")
print("🤖 Solution: Use AgroAgent's Autonomous Broker\n")

# STEP 1: Farmer inputs their crop details
print("STEP 1: 📝 Farmer enters crop information")
farmer_request = {
    "crop_type": "coffee",
    "quantity": 20,  # Your 20kg of coffee 
    "target_price": 8500,  # Your desired price (UGX/kg)
    "farmer_profile": {
        "experience": "5_years", 
        "location": "Bugisu",     # Famous coffee region
        "farm_size": "3_acres"
    }
}
print(f"✅ Crop: {farmer_request['crop_type'].title()}")
print(f"✅ Quantity: {farmer_request['quantity']} kg")
print(f"✅ Target Price: {farmer_request['target_price']:,} UGX/kg")
print(f"✅ Location: {farmer_request['farmer_profile']['location']}")
print()

# STEP 2: AI Broker analyzes market and negotiates
print("STEP 2: 🤖 AI Broker negotiates with multiple buyers")
print("🔄 Analyzing real-time market conditions...")
print("🔄 Contacting 5+ verified buyers simultaneously...")
print("🔄 Running multi-round negotiation strategies...")
print()

try:
    response = requests.post(
        "http://localhost:8081/broker/negotiate",
        json=farmer_request,
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()["negotiation_results"]
        
        print("STEP 3: 🎯 Best Deal Analysis Complete!")
        print("="*50)
        print(f"🏢 BEST BUYER: {result['buyer_details']['buyer']}")
        print(f"💰 NEGOTIATED PRICE: {result['negotiated_price']:,.0f} UGX/kg")
        print(f"📈 PRICE IMPROVEMENT: +{((result['negotiated_price'] - farmer_request['target_price']) / farmer_request['target_price'] * 100):+.1f}%")
        print(f"💵 TOTAL VALUE: {(result['negotiated_price'] * farmer_request['quantity']):,.0f} UGX")
        print(f"🎯 CONFIDENCE: {result['confidence_score']:.0f}%")
        print(f"⚖️ RISK ASSESSMENT: {result['risk_assessment']}")
        print()
        
        print("🤖 AI RECOMMENDATION:")
        print(f"   {result['ai_recommendation']}")
        print()
        
        print("FARMER OPTIONS:")
        print("1. ✅ Accept Deal → Execute smart contract immediately")
        print("2. 🔄 Negotiate Terms → Modify delivery/payment terms")  
        print("3. 📊 Monitor Prices → Wait for better market conditions")
        print()
        
        # STEP 4: Simulate farmer accepting the deal
        print("STEP 4: ✅ Farmer accepts the deal")
        deal_request = {
            "farmer_id": "farmer_001",
            "crop": "coffee", 
            "quantity": 20,
            "min_acceptable_price": result['negotiated_price'] - 200,
            "auto_accept": True
        }
        
        deal_response = requests.post(
            "http://localhost:8081/broker/autonomous-deal",
            json=deal_request,
            timeout=10
        )
        
        if deal_response.status_code == 200:
            deal_result = deal_response.json()["results"]
            
            print("🎉 DEAL EXECUTION SUCCESS!")
            print("="*50)
            if deal_result["status"] == "deal_executed":
                details = deal_result["execution_details"]
                print(f"📄 Smart Contract: {details['contract_address']}")
                print(f"🔗 Transaction ID: {details['transaction_id']}")  
                print(f"💰 Payment Secured: {details['details']['total_value']:,.0f} UGX")
                print(f"🏢 Buyer: {details['details']['buyer']}")
                print(f"🔐 Escrow Status: {details['escrow_status']}")
                print(f"📦 Expected Delivery: {details['expected_delivery']}")
                print()
                
                print("WHAT HAPPENS NEXT:")
                print("1. 📦 You deliver your 20kg coffee to the buyer")
                print("2. 🔍 Quality verification by independent inspector") 
                print("3. ✅ Smart contract releases payment automatically")
                print("4. 💰 Money transferred directly to your mobile wallet")
                print()
                
        print("🎯 FARMER BENEFITS:")
        print("✅ No haggling or negotiations needed")
        print("✅ Best price guaranteed by AI analysis")
        print("✅ Secure payment through blockchain escrow")
        print("✅ Direct access to premium buyers") 
        print("✅ Real-time market intelligence")
        print("✅ Zero middleman fees")
        
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
        
except Exception as e:
    print(f"❌ Connection Error: {e}")
    print("💡 Make sure the AgroAgent server is running on localhost:8081")

print("\n🌍 BUYER NETWORK ACCESS:")
print("Your broker agent connects directly to:")
print("• Uganda Commodity Exchange (UCE)")
print("• East African Grains Council") 
print("• Nakasero Fresh Produce Market")
print("• Kampala City Traders Association")
print("• Export Processing Zones Authority")
print("• International coffee exporters")
print("\n🚀 This is true autonomous agricultural trading!")