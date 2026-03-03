import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
import joblib
import os

def train_luganda_classifier():
    """
    Trains a high-density Luganda/English intent classifier.
    Intents: Market, Disease, Treatment, Inputs, Pest, Soil, Post_Harvest, DAO, General.
    """
    print("Preparing Deep Agricultural Dataset (East African Region)...")
    
    data = [
        # --- MARKET & PRICES (Traditional & Emerging Crops) ---
        ("Njagala kumanya bbeeyi ya matooke?", "market"),
        ("Amatooke gaka bbeeyi mmeka?", "market"),
        ("Bbeeyi ya kasooli eri etya?", "market"),
        ("Ebijanjaalo bitunziwa kitya?", "market"),
        ("What is the current price of maize?", "market"),
        ("Where can I sell my coffee?", "market"),
        ("Price of vanilla beans in Kapchorwa?", "market"),
        ("Cotton prices for this season.", "market"),
        ("Bbeeyi ya Cocoa e Bundibugyo?", "market"), # Cocoa price
        ("Market for Hass Avocado exports.", "market"),
        ("Macadamia nut prices per kg.", "market"),
        ("Soy bean prices in Lira.", "market"),
        ("Where is the best market for upland rice?", "market"),
        ("Bbeeyi ya muceere mu Kisenyi.", "market"),
        ("Current price of dried ginger for export.", "market"),
        ("Are chili prices rising?", "market"),
        ("Sunflower seed market updates.", "market"),
        ("Who is buying passion fruits in bulk?", "market"),
        ("Price of Irish potatoes in Kabale.", "market"),
        
        # --- AGRO INPUTS & TECHNOLOGY ---
        ("Nfuna wa ensigo ennungi?", "inputs"),
        ("Njagala kugula bigimusa.", "inputs"),
        ("Bbeeyi ya NPK eri etya?", "inputs"),
        ("Where to buy hybrid maize seeds?", "inputs"),
        ("Solar water pump prices for small farms.", "inputs"),
        ("Knapsack sprayer maintenance and cost.", "inputs"),
        ("Ensigo ya Cocoa ennungi egwanidde ey'e Bundibugyo.", "inputs"),
        ("Best grafted mango seedlings near me.", "inputs"),
        ("Where to find organic fertilizers like compost?", "inputs"),
        ("Drip irrigation kit for one acre.", "inputs"),
        ("Njagala ttulakata ey'okupangisa.", "inputs"),
        ("Cost of greenhouse construction materials.", "inputs"),
        ("Rhizobium inoculant for bean seeds.", "inputs"),
        ("Bio-pesticides availability in Kampala.", "inputs"),
        ("Fertilizer application rates for coffee.", "inputs"),
        
        # --- CROP DISEASES (Deeper Identification) ---
        ("Amatooke gange gafunye obulwadde.", "disease"),
        ("Muwogo wange alwadde obulwadde bw'ebikola.", "disease"),
        ("Coffee Berry Disease signs on young fruits.", "disease"),
        ("Banana Xanthomonas Wilt spreading symptoms.", "disease"),
        ("Potato Late Blight identification in wet seasons.", "disease"),
        ("Brown spots on Cocoa pods.", "disease"), # Cocoa pod rot
        ("Avocado root rot symptoms.", "disease"),
        ("Yellowing in passion fruit leaves.", "disease"),
        ("Maize Lethal Necrosis Virus indicators.", "disease"),
        ("Rice blast symptoms in lowland fields.", "disease"),
        ("Coffee Leaf Rust vs Root Rot.", "disease"),
        ("Bacterial wilt in tomatoes.", "disease"),
        ("Obulwadde obwa muwogo obw'ebikola.", "disease"),
        ("Ebirime byange biwotoka mangu.", "disease"),
        
        # --- TREATMENTS & INTERVENTIONS ---
        ("How do I treat banana wilt?", "treatment"),
        ("How to treat cassava mosaic virus?", "treatment"),
        ("Treatment for fungal infections in coffee.", "treatment"),
        ("Enfuna ntya eddagala ly'amatooke?", "treatment"),
        ("Cure for maize rust.", "treatment"),
        ("How to control potato blight?", "treatment"),
        ("Recovering sick Avocado trees.", "treatment"),
        ("Chemical control for Coffee Leaf Rust.", "treatment"),
        ("Biological sprays for organic farming.", "treatment"),
        ("Nkola ntya okugoba obulwadde mu bijanjaalo?", "treatment"),
        ("How to rejuvenate old coffee plantations?", "treatment"),
        ("Treating soil-borne diseases in tomatoes.", "treatment"),
        
        # --- PEST PREVENTION & CONTROL ---
        ("My maize has pests, help me.", "pest"),
        ("Pests eating my bean pods.", "pest"),
        ("How to prevent armyworms in maize?", "pest"),
        ("Obuwuka buggye mu birime.", "pest"),
        ("Tangira obuwuka mu nnyanya.", "pest"),
        ("Nkola ntya okulwanyisa enkuyege?", "pest"),
        ("Termite control strategies in Uganda.", "pest"),
        ("Fruit fly traps for mango orchards.", "pest"),
        ("Controlling Tuta Absoluta in tomatoes.", "pest"),
        ("Bird scaring in rice fields.", "pest"),
        ("Aphid control on leafy vegetables.", "pest"),
        ("Root-knot nematodes prevention.", "pest"),
        ("Stem borer treatment in maize.", "pest"),
        
        # --- SOIL HEALTH & NUTRITION (NEW) ---
        ("Obulamu bw'ettaka lyange buli butya?", "soil"), # How is my soil health?
        ("Testing soil pH in my garden.", "soil"),
        ("Nfuna wa abapunta ettaka?", "soil"), # Where to get soil testers?
        ("My soil is too acidic, what do I do?", "soil"),
        ("Adding lime to agricultural soil.", "soil"),
        ("Benefits of green manure and cover crops.", "soil"),
        ("How to make high-quality compost manure.", "soil"),
        ("Deficiency of Nitrogen in maize leaves.", "soil"),
        ("Potassium deficiency symptoms in bananas.", "soil"),
        ("Soil erosion control on hilly farms.", "soil"),
        ("Njagala kumanya ebikwata ku kutegeka ettaka.", "soil"),
        ("Mulching techniques for moisture retention.", "soil"),
        
        # --- POST-HARVEST & VALUE ADDITION (NEW) ---
        ("Nkola ntya okukaza muwogo wange?", "post_harvest"), # How to dry my cassava?
        ("Safe storage of maize to avoid aflatoxins.", "post_harvest"),
        ("Coffee solar dryer construction.", "post_harvest"),
        ("How to reduce post-harvest losses in tomatoes.", "post_harvest"),
        ("Value addition for bananas (Juice/Floor).", "post_harvest"),
        ("Hermetic bags for bean storage.", "post_harvest"),
        ("Njagala kumanya ebikwata ku kutereka kasooli.", "post_harvest"),
        ("Milling machines for rice and maize.", "post_harvest"),
        ("Packaging standards for export vanilla.", "post_harvest"),
        ("Honey processing and bottling.", "post_harvest"),
        ("Cold chain storage for fresh vegetables.", "post_harvest"),
        
        # --- DAO & COLLECTIVE QUERIES ---
        ("Njagala kulonda mu lukuiko lwa bakafulu.", "dao"),
        ("Join digital co-operative group.", "dao"),
        ("Vote on seed purchase proposal.", "dao"),
        ("DAO governance rewards program.", "dao"),
        ("How to propose a community irrigation project?", "dao"),
        
        # --- MARKET & PRICES ---
        ("Nfuna wa abaguzi ba Coffee?", "market"),
        ("Nfuna ntya abaguzi ba has avocado?", "market"),
        ("Where can I sell my macadamia nuts?", "market"),
        ("Tunza ebirime byange mangu.", "market"),
        ("Market for sunflowers in Lira.", "market"),
        ("Abaguzi b'enyanya bali wa?", "market"),
        
        # --- POST-HARVEST ---
        ("Okutereka kasooli mu budde bw'enkuba.", "post_harvest"),
        ("How to store beans safely.", "post_harvest"),
        ("Storing ginger for long periods.", "post_harvest"),
        ("Tereka emmere yo bulungi.", "post_harvest"),
        ("Storage solutions for onions.", "post_harvest"),
        ("Njagala kumanya eby'okutereka emmere.", "post_harvest"),
        
        # --- GENERAL / GREETINGS (Bilingual Expansion) ---
        ("Hello", "general"),
        ("Hi", "general"),
        ("Good morning", "general"),
        ("Good afternoon", "general"),
        ("Good evening", "general"),
        ("How are you?", "general"),
        ("Ssebbo", "general"), # Respected male
        ("Nnyabo", "general"), # Respected female
        ("Gyebale ko", "general"), # Well done (greeting)
        ("Kulika", "general"), # Welcome back
        ("Osiibye otya?", "general"), # How was your day?
        ("Wasuze otya?", "general"), # How was your night?
        ("Ki kati?", "general"), # What's up?
        ("Agataliiko nfuufu?", "general"), # What's the news?
        ("Hullo", "general"),
        ("Hey", "general"),
        ("Habari", "general"), # Swahili influence
        ("Agafa eyo?", "general"), # What's happening?
        ("Otyanno?", "general"), # Formal Luganda greeting
        ("Bulaaddi", "general"), # Slang hello
        ("Kite kitya?", "general"), # Slang greeting
        ("Mwasuze mutya?", "general"), # Plural greeting
        ("Agali eyo?", "general"),
        ("Oli otya ssebbo?", "general"),
        ("Oli otya nnyabo?", "general"),
        
        # --- DATA KNOWLEDGE & SOURCES ---
        ("Where do you get your data from?", "knowledge"),
        ("What datasets are used for crop yields?", "knowledge"),
        ("Where does the climate data come from?", "knowledge"),
        ("Ssebbo, obubaka buno obuggya wa?", "knowledge"), # Where do you get this info?
        ("How do you know the market prices?", "knowledge"),
        ("Is your information from the World Bank?", "knowledge"),
        ("Do you use FAOSTAT data?", "knowledge"),
        ("Tell me about NASA Earth Data usage.", "knowledge"),
        ("Soma ku CGIAR oba FAO.", "knowledge"),
        ("Where can I download the datasets you use?", "knowledge")
    ]
    
    df = pd.DataFrame(data, columns=['text', 'label'])
    
    # Simple Pipeline
    model = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1, 2))), # Added bigrams for context
        ('clf', SVC(kernel='linear', probability=True, C=1.0))
    ])
    
    print(f"Training on {len(data)} high-quality samples...")
    model.fit(df['text'], df['label'])
    
    model_dir = os.path.join(os.path.dirname(__file__), '../models')
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'luganda_intent_model.joblib')
    joblib.dump(model, model_path)
    print(f"Deep Linguist Model saved to {model_path}")
    
    # Test predictions
    test_phrases = [
        "Ettaka lyange lirimu nnyo asidi", # Soil
        "Nfuna ntya abaguzi ba has avocado?", # Market
        "Okutereka kasooli mu budde bw'enkuba", # Post-harvest
        "Eddagala ery'obutonde lya biwuka", # Treatment/Pest
        "Bbeeyi ya Cocoa eri etya?" # Market
    ]
    for phrase in test_phrases:
        prediction = model.predict([phrase])[0]
        print(f"Test: '{phrase}' -> Classified as: {prediction}")

if __name__ == "__main__":
    train_luganda_classifier()


