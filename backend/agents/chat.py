# Chat Agent: Multi-Agent Orchestration & Natural Language Interface

class ChatAgent:
    def __init__(self, agents):
        self.agents = agents # Dictionary of available agents

    async def orchestrate(self, user_query, farmer_id):
        """
        Routes user queries to the appropriate specialized agent or coordinates multiple.
        """
        query = user_query.lower()

        # 1. Specialized Agent Routing (High Confidence Triggers)
        if any(word in query for word in ["vote", "dao", "propose"]):
            proposals = await self.agents["dao"].fetch_proposals()
            return f"DAO: {len(proposals)} active proposals. Focus: 'Collective Seed Purchase'. Vote now?"

        if any(word in query for word in ["credit", "score", "identity", "trust"]):
            return "Trust: Your Credit Score is being calculated based on yield quality."

        # 2. Linguistic Intelligence Fallback (Deep Agricultural Knowledge)
        # Use Linguist for Agriculture, Inputs, Pests, Treatments, and General Advice
        linguist_result = await self.agents["linguist"].process_inquiry(user_query, session_id=f"chat_{farmer_id}")
        intent = linguist_result["intent"]
        
        if intent in ["market", "price"]:
            target_crop = linguist_result.get("history_crop", "Matooke")
            
            # Determine horizon from query
            import re
            horizon_days = 30
            # Look for explicit days
            days_match = re.search(r'(\d+)\s*(day|days)', query)
            if days_match:
                horizon_days = int(days_match.group(1))
            # Look for months
            months_match = re.search(r'(\d+)\s*(month|months)', query)
            if months_match:
                horizon_days = int(months_match.group(1)) * 30
            # Look for years
            years_match = re.search(r'(\d+)\s*(year|years)', query)
            if years_match:
                horizon_days = int(years_match.group(1)) * 365
                
            # Textual fallbacks
            if "next week" in query or "week" in query and not days_match:
                horizon_days = 7
            elif "next year" in query and not years_match:
                horizon_days = 365
            elif "tomorrow" in query:
                horizon_days = 1
                
            prediction = await self.agents["broker"].get_price_prediction(target_crop, horizon_days=horizon_days)
            
            period_label = f"{horizon_days} days"
            if horizon_days == 1:
                period_label = "tomorrow"
            elif horizon_days % 365 == 0:
                period_label = f"{horizon_days // 365} year(s)"
            elif horizon_days % 30 == 0:
                period_label = f"{horizon_days // 30} month(s)"
            elif horizon_days == 7:
                period_label = "next week"
                
            return f"**Broker Forecast for {target_crop.title()}:**\nThe predicted price over the next **{period_label}** is **{prediction['predicted_price']} UGX** (Confidence: {prediction['confidence']*100:.0f}%).\n\n**Agent Advice:** {prediction['recommendation']}"
        if intent in ["disease", "pest", "treatment", "inputs"]:
            response = f"Advice: {linguist_result['response']}"
            if intent in ["disease", "pest"]:
                response += " (Upload photo for vision analysis)."
            return response

        # Default fallback
        if intent != "unknown" and linguist_result["response"]:
            return linguist_result["response"]

        return "I am AgroAgent Uganda. I can help with market forecasts, crop health (diseases/pests), agro-inputs, or your blockchain reputation. What would you like to check?"
