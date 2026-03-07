import requests
import json

# Test the enhanced autonomous broker features

# 1. Test advanced negotiation
print("🤖 Testing Enhanced Autonomous Broker Negotiation...")
negotiation_data = {
    "crop_type": "coffee",
    "quantity": 500,
    "target_price": 8500,
    "farmer_profile": {"experience": "5_years", "location": "Bugisu", "farm_size": "5_acres"}
}

try:
    response = requests.post(
        "http://localhost:8081/broker/negotiate",
        json=negotiation_data,
        timeout=15
    )
    
    if response.status_code == 200:
        result = response.json()
        print("\n✅ Autonomous Negotiation Results:")
        print(f"Crop: {result['negotiation_results']['crop']}")
        print(f"Quantity: {result['negotiation_results']['quantity']} kg")
        print(f"Target Price: {result['negotiation_results']['target_price']:,} UGX/kg") 
        print(f"Market Price: {result['negotiation_results']['market_price']:,} UGX/kg")
        print(f"Negotiated Price: {result['negotiation_results']['negotiated_price']:,} UGX/kg")
        print(f"Net Profit: {result['negotiation_results']['net_profit']:,} UGX")
        print(f"Negotiation Strategy: {result['negotiation_results']['negotiation_strategy']}")
        print(f"Confidence Score: {result['negotiation_results']['confidence_score']:.1%}")
        print(f"Best Buyer: {result['negotiation_results']['buyer_details']['buyer']}")
        print(f"AI Recommendation: {result['negotiation_results']['ai_recommendation']}")
        print(f"Risk Assessment: {result['negotiation_results']['risk_assessment']}")
        
        print(f"\n🔄 Negotiation Rounds:")
        for i, round_detail in enumerate(result['negotiation_results']['negotiation_rounds'][:2], 1):
            if round_detail:
                print(f"  Round {i}: Multiple offers negotiated simultaneously")
        
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")

except Exception as e:
    print(f"❌ Connection Error: {e}")

# 2. Test autonomous monitoring setup
print("\n\n🔔 Testing Autonomous Price Monitoring Setup...")
monitoring_data = {
    "farmer_id": "farmer_001",
    "crops_to_monitor": {
        "coffee": {"threshold": 9000},
        "maize": {"threshold": 1300}
    },
    "price_thresholds": {
        "coffee_high": 10000,
        "coffee_low": 7500,
        "maize_high": 1500,
        "maize_low": 1100
    }
}

try:
    response = requests.post(
        "http://localhost:8081/broker/setup-monitoring",
        json=monitoring_data,
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Autonomous Monitoring Configured:")
        print(f"Farmer ID: {result['config']['farmer_id']}")
        print(f"Monitored Crops: {', '.join(result['config']['monitored_crops'])}")
        print(f"Check Frequency: {result['config']['next_check']}")
        
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")

except Exception as e:
    print(f"❌ Connection Error: {e}")

# 3. Test autonomous deal execution
print("\n\n💰 Testing Autonomous Deal Execution...")
deal_data = {
    "farmer_id": "farmer_001", 
    "crop": "coffee",
    "quantity": 300,
    "min_acceptable_price": 8200,
    "auto_accept": True
}

try:
    response = requests.post(
        "http://localhost:8081/broker/autonomous-deal",
        json=deal_data,
        timeout=15
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Autonomous Deal Execution:")
        print(f"Status: {result['results']['status']}")
        
        if result['results']['status'] == 'deal_executed':
            execution = result['results']['execution_details']
            print(f"Contract Address: {execution['contract_address']}")
            print(f"Transaction ID: {execution['transaction_id']}")
            print(f"Total Value: {execution['details']['total_value']:,} UGX")
            print(f"Buyer: {execution['details']['buyer']}")
            print(f"Escrow Status: {execution['escrow_status']}")
            print(f"Expected Delivery: {execution['expected_delivery']}")
        else:
            print(f"Reason: {result['results']['reason']}")
            print(f"Suggested Action: {result['results']['alternative_action']}")
        
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")

except Exception as e:
    print(f"❌ Connection Error: {e}")

print("\n🎯 Autonomous Broker Testing Complete!")
print("The broker can now autonomously negotiate, monitor prices, and execute deals!")