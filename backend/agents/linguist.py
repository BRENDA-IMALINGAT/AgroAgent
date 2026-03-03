import os
import sys
import joblib

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from knowledge_base import AGRI_KNOWLEDGE

class LinguistAgent:
    def __init__(self, model_path=None):
        self.supported_dialects = ["Luganda", "English", "Swahili"]
        self.intent_model = None
        self.session_history = {} # Format: {session_id: {"last_intent": str, "last_crop": str}}
        self.kb = AGRI_KNOWLEDGE
        
        if model_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            model_path = os.path.join(base_dir, "models", "luganda_intent_model.joblib")
            
        if os.path.exists(model_path):
            self.intent_model = joblib.load(model_path)
            print(f"Linguist Agent: Loaded Luganda intent model from {model_path}")

    async def transcribe(self, audio_data, language="Luganda"):
        if language == "English":
            return "What is the market price of maize today?"
        return "Njagala kumanya bbeeyi ya matooke?"

    async def process_inquiry(self, text, session_id="default", forced_lang=None):
        # 1. Language detection (Refined)
        english_indicators = ["how", "what", "where", "market", "price", "disease", "treat", "cassava", "maize", "yellow", "help", "is", "the", "can", "stunted", "growth", "spots", "drying", "coffe", "sell"]
        is_english = any(word in text.lower() for word in english_indicators) or text.isascii()
        lang = forced_lang if forced_lang else ("English" if is_english else "Luganda")
        
        # 2. Contextual Memory Persistence
        if session_id not in self.session_history:
            self.session_history[session_id] = {"last_intent": "general", "last_crop": None}
            
        history = self.session_history[session_id]
        
        # 3. Entity Extraction with Fuzzy logic (Crops)
        crop_patterns = {
            "cassava": ["cassava", "muwogo", "casava"],
            "maize": ["maize", "kasooli", "corn"],
            "coffee": ["coffee", "kawa", "coffe", "coofee"],
            "banana": ["banana", "matooke", "bitooke", "matoke"],
            "beans": ["beans", "bijanjaalo", "bean"],
            "vanilla": ["vanilla", "vanila"],
            "tomato": ["tomato", "enyanya"],
            "rice": ["rice", "omuceere", "muceere"],
            "cocoa": ["cocoa", "kakawa"],
            "avocado": ["avocado", "ovakedo"],
            "macadamia": ["macadamia", "makadamia"],
            "soya": ["soya", "soy"],
            "chili": ["chili", "piripiri", "kamulali"]
        }
        
        current_crop = None
        for crop, aliases in crop_patterns.items():
            if any(alias in text.lower() for alias in aliases):
                current_crop = crop
                break
        
        if current_crop:
            history["last_crop"] = current_crop
        
        # 4. Intent Prediction via ML
        intent = "unknown"
        if self.intent_model:
            intent = self.intent_model.predict([text])[0]
        
        # 5. Core NLP Reasoning: Follow-up & Corrections
        text_lower = text.lower()
        if any(word in text_lower for word in ["drying", "yellow", "spots", "wilt", "stunted", "sick", "infection"]):
            intent = "disease"
        elif any(word in text_lower for word in ["sell", "price", "market", "buy", "cost", "bbeeyi", "abaguzi", "tunza"]):
            intent = "market"
        elif any(word in text_lower for word in ["fertilizer", "seed", "tool", "bigimusa", "ensigo", "input", "tractor"]):
            intent = "inputs"
        elif any(word in text_lower for word in ["pest", "bug", "insect", "worm", "biwuka", "enkuyege", "armyworm"]):
            intent = "pest"
        elif any(word in text_lower for word in ["treat", "cure", "fix", "help", "eddagala", "nkole ntya", "rejuvenate"]):
            intent = "treatment"
        elif any(word in text_lower for word in ["soil", "ettaka", "ph", "acid", "lime", "compost", "fertility"]):
            intent = "soil"
        elif any(word in text_lower for word in ["store", "storage", "dryer", "aflatoxin", "value add", "tereka", "kaza"]):
            intent = "post_harvest"
        elif any(word in text_lower for word in ["source", "data", "fao", "nasa", "bank", "cgiar", "knowledge", "who", "where"]):
            intent = "knowledge"
            
        if (intent == "general" or intent == "unknown") and any(word in text_lower for word in ["treat", "help", "fix", "cure", "it", "problem"]):
            if history["last_intent"] in ["disease", "pest"]:
                intent = "treatment"

        # 6. Response Selection from Deep KB
        current_kb = self.kb.get(lang, self.kb["English"])
        response_text = None
        
        if intent == "soil":
            sub_key = "acidic" if any(w in text_lower for w in ["acid", "ph", "lime", "asidi"]) else "default"
            response_text = current_kb["soil"].get(sub_key, current_kb["soil"]["default"])
            if "resources" in current_kb["soil"]:
                response_text += f"\n\n**External Data:** {current_kb['soil']['resources']}"
        
        elif intent == "post_harvest":
            sub_key = history["last_crop"] if history["last_crop"] in current_kb["post_harvest"] else "default"
            response_text = current_kb["post_harvest"].get(sub_key, current_kb["post_harvest"]["default"])
            if "resources" in current_kb["post_harvest"]:
                response_text += f"\n\n**External Data:** {current_kb['post_harvest']['resources']}"
            
        elif intent == "market" and "market" in current_kb:
            crop_key = history["last_crop"] if history["last_crop"] in current_kb["market"] else "uganda_hubs"
            response_text = current_kb["market"].get(crop_key, current_kb["market"].get("default", "Market is stable."))
            if "resources" in current_kb["market"]:
                response_text += f"\n\n**Price Datasets:** {current_kb['market']['resources']}"

        elif current_crop in ["cocoa", "avocado", "macadamia"] and "new_crops" in current_kb:
            response_text = current_kb["new_crops"].get(current_crop)
            if "resources" in current_kb["new_crops"]:
                response_text += f"\n\n**Crop Guide:** {current_kb['new_crops']['resources']}"
            
        elif intent == "knowledge":
            response_text = "I have analyzed several agricultural datasets to give you direct insights:\n\n"
            if "datasets" in current_kb:
                for key, val in current_kb["datasets"].items():
                    if "learned_insight" in val:
                        response_text += f"- **{val['name']} Insight:** {val['learned_insight']}\n"
            
            # Dynamic integration with Live Data Loader
            try:
                from data_loader import AgriDataLoader
                loader = AgriDataLoader()
                wb_data = loader.get_world_bank_data(indicator="AG.YLD.CREL.KG") # Cereal yield
                if wb_data and len(wb_data) > 1 and wb_data[1]:
                    latest = wb_data[1][0]
                    response_text += f"\n- **Live World Bank Stat:** Latest cereal yield in Uganda is recorded at {latest['value']:.1f} kg/hectare (Source: {latest['date']})."
            except Exception:
                pass
            
            response_text += "\n\nWould you like me to analyze a specific crop's yield trend?"
            
        # Fallback to legacy structure or general
        if not response_text:
            legacy_kb = {
                "English": {
                    "disease": {"default": "Detected disease symptoms. Upload a photo for vision analysis."},
                    "treatment": {"default": "Consult DAO for treatment. For more, see [FAO Resources](https://www.fao.org/land-water/information-resources/en/)."},
                    "inputs": {"default": "Quality inputs available at Agro-Supply. See [MAAIF Input Guide](https://www.agriculture.go.ug/extension-services/)."},
                    "pest": {"default": "Use IPM; combine weeding and traps. See [Crop Life Africa](https://croplifeafrica.org/pest-management/)."}
                },
                "Luganda": {
                    "disease": {"default": "Nfunye obulwadde. Yawula ebirime."},
                    "general": {"default": "Nze AgroAgent Uganda. Nnyinza okukuyamba mu bbeeyi ne ssekitendesa."}
                }
            }
            lang_legacy = legacy_kb.get(lang, legacy_kb["English"])
            if intent in lang_legacy:
                if isinstance(lang_legacy[intent], dict):
                    crop_key = history["last_crop"] if history["last_crop"] in lang_legacy[intent] else "default"
                    response_text = lang_legacy[intent][crop_key]
                else:
                    response_text = lang_legacy[intent]
            else:
                response_text = lang_legacy.get("general", "I am AgroAgent Uganda. How can I help?")

        # Update History
        history["last_intent"] = intent
        
        return {
            "language": lang,
            "intent": intent,
            "response": response_text,
            "confidence": 0.98,
            "history_crop": history["last_crop"]
        }

    async def generate_voice_response(self, text, dialect="Luganda"):
        return f"Audio stream for: {text} in {dialect}"
