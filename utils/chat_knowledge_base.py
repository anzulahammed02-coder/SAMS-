"""
=============================================================================
FILE: utils/chat_knowledge_base.py
ENHANCED Agriculture Knowledge Base - Comprehensive Farming Intelligence
=============================================================================
"""

import random
from datetime import datetime

class AgricultureKnowledgeBase:
    """
    Comprehensive Smart Agriculture Knowledge Base
    Combines sensor data, weather, crops, diseases, soil, pests, market info
    """
    
    def __init__(self):
        self.knowledge_base = {
            # =====================================================================
            # SENSOR MONITORING & IOT
            # =====================================================================
            "sensors": {
                "keywords": ["sensor", "monitoring", "iot", "temperature", "humidity", 
                           "soil moisture", "real-time", "data", "reading", "measurement"],
                "responses": [
                    "🌡️ **Sensor Monitoring System:**\n\n✅ **Temperature**: 20-32°C (optimal), DHT22 accuracy ±0.5°C\n✅ **Humidity**: 60-85% RH (optimal), ±2% accuracy\n✅ **Soil Moisture**: 60-80% (optimal), capacitive sensor ±3%\n✅ **Light Intensity**: 0-65535 lux, BH1750 sensor\n✅ **Soil pH**: 6-7.5 optimal, ±0.2 accuracy\n✅ **NPK Nutrients**: N(40-80ppm), P(30-60ppm), K(40-80ppm)\n✅ **Heat Index**: NOAA formula for crop stress\n✅ **VPD**: Vapor Pressure Deficit (0.8-1.2 kPa optimal)\n\n📊 Check **Sensor Monitoring** page for live readings!",
                    
                    "🔍 **Understanding Sensor Alerts:**\n\n🟢 **GREEN** = Optimal conditions, crops healthy\n🟡 **YELLOW** = Warning, needs attention soon\n🔴 **RED** = Critical, immediate action required\n\n**Common Issues:**\n• High temp + low moisture = Irrigation needed\n• Low light + high humidity = Fungal disease risk\n• pH outside 6-7.5 = Nutrient lockout\n• Low NPK = Fertilizer application needed\n\nSensors update every 5 minutes!",
                    
                    "📡 **IoT Sensor Network Benefits:**\n\n✅ **30% Water Savings**: Precise irrigation based on soil moisture\n✅ **20% Yield Increase**: Optimal growing conditions maintained\n✅ **Early Problem Detection**: Catch issues before visible damage\n✅ **Resource Optimization**: Apply fertilizers only when needed\n✅ **Labor Reduction**: Automated monitoring replaces manual checks\n✅ **Data-Driven Decisions**: Historical trends guide planning\n\n🚀 Future: Real Arduino/RPi sensors via MQTT integration!"
                ]
            },
            
            # =====================================================================
            # WEATHER DASHBOARD & FORECASTING
            # =====================================================================
            "weather": {
                "keywords": ["weather", "forecast", "rain", "rainfall", "climate", "monsoon", 
                           "sunshine", "wind", "temperature forecast", "precipitation"],
                "responses": [
                    "🌤️ **Weather Dashboard Features:**\n\n📅 **7-Day Forecast**: Temperature, rainfall, humidity, wind\n🌧️ **Monsoon Tracking**: Kerala receives 3000mm annually\n☀️ **UV Index**: Crop sunburn prevention\n💨 **Wind Speed**: Spray application timing\n🌡️ **Heat Stress**: Heat index warnings\n\n**Planning Guide:**\n• ☔ Rain forecast → Delay fertilizer/pesticide\n• 🌞 Sunny days → Irrigation scheduling\n• 💨 High wind → Postpone spraying\n• 🌡️ High temp → Extra watering needed",
                    
                    "🌦️ **Kerala Climate Patterns:**\n\n**Monsoon (June-Sept):**\n• Heavy rainfall (2000-3000mm)\n• High humidity (85-95%)\n• Lower temperatures (23-28°C)\n• Best for: Rice, vegetables, tubers\n\n**Summer (March-May):**\n• Hot & dry (28-35°C)\n• Low humidity (50-70%)\n• Irrigation critical\n• Best for: Melons, cucurbits\n\n**Winter (Dec-Feb):**\n• Mild & pleasant (20-28°C)\n• Dry season\n• Best for: Vegetables, flowers\n\nUse Weather Dashboard to plan all activities!",
                    
                    "⚡ **Weather-Based Action Guide:**\n\n**Before Rain:**\n✅ Harvest mature crops\n✅ Apply quick-acting fertilizers\n✅ Ensure drainage channels clear\n\n**During Rain:**\n❌ No spraying (waste + runoff)\n❌ No fertilizer application\n✅ Monitor for fungal diseases\n\n**After Rain:**\n✅ Check for waterlogging\n✅ Apply fungicides if needed\n✅ Resume normal operations\n\n**Hot Days:**\n✅ Early morning watering\n✅ Mulch to retain moisture\n✅ Shade nets for sensitive crops"
                ]
            },
            
            # =====================================================================
            # CROP RECOMMENDATION & SELECTION
            # =====================================================================
            "crop_recommendation": {
                "keywords": ["crop", "recommend", "selection", "which crop", "what to grow", 
                           "best crop", "suitable", "cultivation", "planting"],
                "responses": [
                    "🌾 **AI Crop Recommendation System:**\n\nEnter parameters:\n• **Soil NPK**: N(0-140), P(5-145), K(5-205) ppm\n• **pH**: 4-9 (optimal 6-7.5)\n• **Temperature**: 10-45°C\n• **Humidity**: 10-100%\n• **Rainfall**: 20-300 cm annually\n\n**AI suggests top 5 crops with:**\n✅ Confidence scores (85-98%)\n✅ Expected yield estimates\n✅ Growing season duration\n✅ Market demand indicators\n\n🎯 Machine Learning trained on 2200+ crop records!",
                    
                    "🌱 **Top Kerala Crops by Season:**\n\n**Kharif (June-Oct):**\n1. **Rice**: NPK 80:40:40, 120 days, 4-6 tons/ha\n2. **Cotton**: NPK 120:60:60, 180 days\n3. **Vegetables**: Tomato, beans, okra\n\n**Rabi (Nov-March):**\n1. **Wheat**: NPK 120:60:40, 130 days\n2. **Mustard**: NPK 60:40:20, 90 days\n3. **Chickpea**: NPK 20:40:20, 120 days\n\n**Summer (March-June):**\n1. **Watermelon**: NPK 100:50:50, 90 days\n2. **Cucumber**: NPK 120:60:60, 60 days\n\n**Year-Round:**\n• Banana, Coconut, Rubber, Spices",
                    
                    "🔄 **Crop Rotation Strategies:**\n\n**Principle**: Don't grow same family consecutively\n\n**Example Rotation:**\n1. **Year 1**: Legumes (Cowpea) → Add nitrogen\n2. **Year 2**: Heavy feeders (Tomato) → Use nitrogen\n3. **Year 3**: Root crops (Carrot) → Different depth\n4. **Year 4**: Leafy greens (Spinach) → Light feeders\n\n**Benefits:**\n✅ Soil health improvement\n✅ Pest/disease cycle break\n✅ Nutrient balance maintenance\n✅ Weed suppression\n✅ 15-20% yield increase\n\nUse Crop Recommendation tool to plan rotations!"
                ]
            },
            
            # =====================================================================
            # DISEASE DETECTION & PLANT HEALTH
            # =====================================================================
            "disease": {
                "keywords": ["disease", "pest", "infection", "fungus", "blight", "spots", 
                           "wilting", "yellowing", "leaf", "pathogen", "virus", "bacteria"],
                "responses": [
                    "🔬 **AI Disease Detection System:**\n\n**Upload Plant Images for Instant Diagnosis:**\n\n**Detectable Diseases (85% accuracy):**\n1. **Early Blight**: Brown spots with yellow halo\n2. **Late Blight**: Black/brown lesions, rapid spread\n3. **Powdery Mildew**: White powder coating\n4. **Leaf Spot**: Circular brown/black spots\n5. **Downy Mildew**: Yellow patches + white fuzz\n6. **Rust**: Orange/brown pustules\n7. **Bacterial Wilt**: Sudden wilting\n8. **Mosaic Virus**: Yellow/green mottling\n\n📸 **Upload clear, well-lit leaf images for best results!**",
                    
                    "🌿 **Common Kerala Plant Diseases:**\n\n**Fungal (70% of issues):**\n• **Early Blight**: Tomato, potato - copper spray\n• **Powdery Mildew**: Beans, cucurbits - sulfur dust\n• **Anthracnose**: Mango, banana - bordeaux mix\n\n**Bacterial:**\n• **Bacterial Leaf Spot**: Peppers - copper compounds\n• **Soft Rot**: Vegetables - improve drainage\n\n**Viral:**\n• **Mosaic Virus**: Cucumber, tomato - remove infected plants\n\n**Treatment Priority:**\n1. Remove infected parts\n2. Improve air circulation\n3. Reduce humidity\n4. Apply fungicides/bactericides\n5. Practice crop rotation",
                    
                    "💊 **Disease Prevention & Management:**\n\n**Prevention (Better than cure!):**\n✅ Use disease-resistant varieties\n✅ Proper plant spacing (air circulation)\n✅ Drip irrigation (avoid wet leaves)\n✅ Crop rotation (3-4 years)\n✅ Clean tools between plants\n✅ Remove crop debris\n\n**Organic Treatments:**\n• **Neem Oil**: 5ml/L water, spray weekly\n• **Baking Soda**: 1 tbsp/L for powdery mildew\n• **Copper Sulfate**: Bordeaux mixture for fungal\n• **Garlic Spray**: Natural antifungal\n\n**Chemical Treatments:**\n• **Mancozeb**: Broad spectrum fungicide\n• **Carbendazim**: Systemic fungicide\n• **Copper Oxychloride**: Bacterial diseases\n\n⚠️ Follow label instructions, wear protection!"
                ]
            },
            
            # =====================================================================
            # SOIL MANAGEMENT & FERTILITY
            # =====================================================================
            "soil": {
                "keywords": ["soil", "fertility", "nutrients", "npk", "ph", "compost", 
                           "manure", "organic matter", "texture", "drainage"],
                "responses": [
                    "🌍 **Comprehensive Soil Management:**\n\n**Optimal Soil Parameters:**\n• **pH**: 6.0-7.5 (slightly acidic to neutral)\n• **Organic Matter**: 3-5% (improves structure)\n• **NPK Levels**:\n  - Nitrogen (N): 40-80 ppm\n  - Phosphorus (P): 30-60 ppm\n  - Potassium (K): 40-80 ppm\n• **Moisture**: 60-80% field capacity\n• **Texture**: Loamy (ideal balance)\n\n📊 **Check Sensor Monitoring for real-time soil data!**\n\n🔬 **Get professional soil test every 6 months**",
                    
                    "🪴 **Soil Improvement Strategies:**\n\n**Add Organic Matter:**\n• **Compost**: 5-10 tons/hectare annually\n• **FYM**: Well-rotted cow dung, 20 tons/ha\n• **Vermicompost**: 3-5 tons/ha (nutrient-rich)\n• **Green Manure**: Cowpea, sunhemp (60 days before crop)\n\n**pH Correction:**\n• **Too Acidic** (<6): Add lime (CaCO₃) 500kg/ha\n• **Too Alkaline** (>7.5): Add sulfur 200kg/ha\n\n**Structure Improvement:**\n✅ Reduce tillage (no-till farming)\n✅ Add gypsum for clay soils\n✅ Mulch to prevent erosion\n✅ Cover crops in off-season\n\n**Result**: 30% yield increase in 2-3 years!",
                    
                    "🧪 **NPK Management Guide:**\n\n**Nitrogen (N) - Leafy Growth:**\n• **Deficiency**: Yellow leaves, stunted growth\n• **Sources**: Urea (46% N), ammonium sulfate\n• **Organic**: Blood meal, fish emulsion\n• **Application**: Split doses (avoid leaching)\n\n**Phosphorus (P) - Roots & Flowers:**\n• **Deficiency**: Purple leaves, poor flowering\n• **Sources**: DAP (18-46-0), single super phosphate\n• **Organic**: Bone meal, rock phosphate\n• **Application**: Apply at planting (immobile)\n\n**Potassium (K) - Fruit & Disease Resistance:**\n• **Deficiency**: Brown leaf edges, weak stems\n• **Sources**: MOP (60% K), potassium sulfate\n• **Organic**: Wood ash, kelp meal\n• **Application**: Side-dress during fruiting\n\n📱 Sensor monitoring tracks NPK levels continuously!"
                ]
            },
            
            # =====================================================================
            # IRRIGATION & WATER MANAGEMENT
            # =====================================================================
            "irrigation": {
                "keywords": ["irrigation", "water", "watering", "drip", "sprinkler", 
                           "moisture", "drought", "flooding", "water stress"],
                "responses": [
                    "💧 **Smart Irrigation Management:**\n\n**System Types:**\n\n1. **Drip Irrigation** (Best efficiency):\n   • 60% water savings vs flood\n   • 20-25% yield increase\n   • Reduced weed growth\n   • Precise fertilizer application\n   • Cost: ₹35,000-50,000/acre\n\n2. **Sprinkler**:\n   • 40% water savings\n   • Suitable for vegetables\n   • Uniform distribution\n   • Cost: ₹25,000-35,000/acre\n\n3. **Flood/Furrow** (Traditional):\n   • Simple but wasteful\n   • High labor requirement\n   • 50% water loss\n\n🎯 **Recommendation**: Drip for most crops!",
                    
                    "⏰ **Irrigation Scheduling:**\n\n**Based on Sensor Monitoring:**\n• **Soil Moisture < 60%**: Irrigate immediately\n• **Soil Moisture 60-80%**: Optimal (no action)\n• **Soil Moisture > 80%**: Stop irrigation (overwatering)\n\n**Time of Day:**\n• ✅ **Best**: Early morning (6-8 AM)\n  - Low evaporation, plants absorb well\n• ✅ **Good**: Evening (5-7 PM)\n  - But risk of fungal diseases\n• ❌ **Avoid**: Midday (10 AM-3 PM)\n  - 50% water loss to evaporation\n\n**Crop Water Requirements:**\n• **Vegetables**: 1-2 inches/week\n• **Rice**: Continuous flooding (5-7 cm)\n• **Coconut**: 200L/tree/week\n• **Banana**: 150L/plant/week",
                    
                    "💡 **Water Conservation Techniques:**\n\n**Drip System Optimization:**\n✅ Use soil moisture sensors (automated)\n✅ Maintain 0.5-1 bar pressure\n✅ Flush laterals weekly\n✅ Check for clogged emitters\n✅ Mulch around drip lines\n\n**Rainwater Harvesting:**\n• Collect from roofs, greenhouses\n• 1000 sq ft roof = 15,000L/100mm rain\n• Use for irrigation during dry spells\n\n**Mulching Benefits:**\n• 50% evaporation reduction\n• Soil temperature regulation\n• Weed suppression\n• Organic matter addition\n\n**Result**: 40-60% water savings + better yields!"
                ]
            },
            
            # =====================================================================
            # FERTILIZER MANAGEMENT
            # =====================================================================
            "fertilizer": {
                "keywords": ["fertilizer", "fertiliser", "npk", "urea", "dap", "organic", 
                           "chemical", "nutrients", "application"],
                "responses": [
                    "🧪 **Complete Fertilizer Management:**\n\n**Rice Fertilization Schedule:**\n• **Basal (Day 0)**: 50% N, 100% P, 50% K\n• **Tillering (Day 21)**: 25% N\n• **Panicle (Day 45)**: 25% N, 50% K\n\n**Vegetable Schedule:**\n• **Week 1**: Transplanting + NPK 19:19:19\n• **Week 3**: Vegetative growth + High N\n• **Week 5**: Flowering + High P\n• **Week 7**: Fruiting + High K\n\n**Banana Schedule:**\n• **Month 1-2**: NPK 100:50:100 g/plant\n• **Month 3-4**: NPK 150:75:150\n• **Month 5-6**: NPK 200:100:200\n\n📊 Monitor NPK via sensors, apply as needed!",
                    
                    "♻️ **Organic vs Chemical Fertilizers:**\n\n**Organic (Long-term soil health):**\n✅ **Compost**: 2-1-1 NPK, 5-10 tons/ha\n✅ **Vermicompost**: 3-1-2 NPK, 3-5 tons/ha\n✅ **FYM**: 0.5-0.2-0.5 NPK, 20 tons/ha\n✅ **Neem Cake**: 6-1-2 NPK + pest repellent\n✅ **Bone Meal**: 3-15-0 NPK (phosphorus)\n\n**Chemical (Quick results):**\n✅ **Urea**: 46% N (fast-acting)\n✅ **DAP**: 18-46-0 NPK (P boost)\n✅ **MOP**: 0-0-60 NPK (K boost)\n✅ **NPK 19:19:19**: Balanced all-purpose\n\n**Best Approach**: Combine both!\n• 70% organic (base nutrition)\n• 30% chemical (targeted deficiency)",
                    
                    "⚠️ **Fertilizer Application Best Practices:**\n\n**Timing:**\n✅ Apply early morning/evening (avoid heat)\n✅ After watering (prevents root burn)\n✅ Before rain (for granular types)\n❌ Never on dry soil\n❌ Avoid hot midday application\n\n**Method:**\n• **Broadcasting**: Even distribution, mix in soil\n• **Band Application**: Beside plant rows\n• **Side-Dressing**: During growth stages\n• **Fertigation**: Through drip system (best!)\n\n**Safety:**\n⚠️ Wear gloves, mask when handling\n⚠️ Store in cool, dry place\n⚠️ Keep away from children/animals\n⚠️ Follow label instructions exactly\n\n**Over-fertilization Risks:**\n❌ Nutrient burn (leaf tips brown)\n❌ Salt accumulation in soil\n❌ Groundwater pollution\n❌ Reduced beneficial microbes"
                ]
            },
            
            # =====================================================================
            # PEST CONTROL (COMPREHENSIVE)
            # =====================================================================
            "pest_control": {
                "keywords": ["pest", "insect", "bug", "caterpillar", "aphid", "whitefly", 
                           "control", "spray", "pesticide", "infestation"],
                "responses": [
                    "🐛 **Integrated Pest Management (IPM):**\n\n**4-Tier Approach:**\n\n1. **Prevention** (Best strategy):\n   • Use pest-resistant varieties\n   • Proper plant spacing\n   • Crop rotation (3-4 years)\n   • Remove crop residues\n   • Maintain healthy soil\n\n2. **Monitoring**:\n   • Yellow sticky traps (whiteflies)\n   • Pheromone traps (moths)\n   • Weekly visual inspection\n   • Action threshold: 5% damage\n\n3. **Biological Control**:\n   • Ladybugs (eat aphids)\n   • Parasitic wasps (control caterpillars)\n   • Neem oil spray\n\n4. **Chemical Control** (Last resort):\n   • Target-specific pesticides\n   • Rotate chemicals (prevent resistance)",
                    
                    "🌿 **Natural Pest Control Methods:**\n\n**Neem Oil Spray:**\n• 5ml neem oil + 2ml dish soap per liter\n• Spray evening (avoid beneficial insects)\n• Weekly application\n• Controls: Aphids, whiteflies, mealybugs\n\n**Garlic-Chili Spray:**\n• Blend 10 cloves garlic + 5 green chilies\n• Mix with 1L water, strain\n• Spray on affected plants\n• Repels: Most soft-bodied insects\n\n**Companion Planting:**\n• **Marigold**: Repels aphids, whiteflies\n• **Basil**: Repels mosquitoes, flies\n• **Mint**: Deters ants, aphids\n• **Nasturtium**: Trap crop for aphids\n\n**Physical Barriers:**\n• Row covers (prevent egg-laying)\n• Mulch (reduces soil pests)\n• Sticky traps (monitoring + control)",
                    
                    "☠️ **Common Pests & Solutions:**\n\n**Aphids** (Small green/black insects):\n• Spray water to dislodge\n• Neem oil 5ml/L\n• Introduce ladybugs\n\n**Whiteflies** (Tiny white flies):\n• Yellow sticky traps\n• Neem oil spray\n• Insecticidal soap\n\n**Caterpillars** (Leaf eaters):\n• Handpick if few\n• BT spray (Bacillus thuringiensis)\n• Neem cake in soil\n\n**Stem Borer** (Rice pest):\n• Pheromone traps\n• Remove dead tillers\n• Carbofuran granules (chemical)\n\n**Leaf Folder** (Roll leaves):\n• Chlorpyriphos spray\n• Deep water flooding\n• Early planting\n\n⚠️ **Chemical pesticides - Last resort only!**"
                ]
            },
            
            # =====================================================================
            # HARVEST & POST-HARVEST
            # =====================================================================
            "harvest": {
                "keywords": ["harvest", "harvesting", "yield", "storage", "post-harvest", 
                           "losses", "grading", "packaging"],
                "responses": [
                    "🌾 **Harvest Management:**\n\n**Optimal Harvest Timing:**\n\n**Rice:**\n• 80% grains golden yellow\n• 20-25% moisture content\n• Early morning harvest\n\n**Vegetables:**\n• Tomato: Breaker to pink stage\n• Cucumber: Dark green, firm\n• Okra: 3-4 inches, tender\n\n**Fruits:**\n• Banana: 75% maturity (green harvest)\n• Mango: Color break, firm\n\n**General Rules:**\n✅ Harvest early morning (less heat stress)\n✅ Use clean, sharp tools\n✅ Handle gently (avoid bruising)\n✅ Sort by size/quality immediately\n✅ Cool quickly (pre-cooling)\n\n⏰ Use Task Scheduler to plan harvest dates!",
                    
                    "📦 **Post-Harvest Loss Prevention:**\n\n**Current Losses: 20-30% in India!**\n\n**Storage Best Practices:**\n\n**Grains (Rice, Wheat):**\n• Dry to 12% moisture\n• Store in airtight bags\n• Fumigate if needed\n• Check monthly for pests\n• Expected storage: 6-12 months\n\n**Vegetables:**\n• Cool immediately (4-7°C)\n• High humidity (85-95%)\n• Good ventilation\n• Storage: 7-21 days\n\n**Fruits:**\n• Sort by ripeness\n• Temperature: 10-15°C\n• Avoid direct sunlight\n• Storage: 5-30 days (varies)\n\n💡 **Tip**: Sell within 2-3 days for best prices!",
                    
                    "💰 **Value Addition & Marketing:**\n\n**Processing Options:**\n• **Drying**: Extends shelf life 6-12 months\n• **Pickling**: Traditional preservation\n• **Juice/Pulp**: Higher value products\n• **Organic Certification**: 20-50% premium\n\n**Grading Standards:**\n1. **Grade A**: Premium (export quality)\n2. **Grade B**: Good (retail markets)\n3. **Grade C**: Fair (processing)\n\n**Marketing Channels:**\n• **Direct to Consumer**: Highest margin\n• **Farmer Markets**: Good prices\n• **FPOs**: Collective bargaining\n• **Processors**: Contract farming\n• **Mandi**: Traditional (lower prices)\n\n📊 Use Finance Tracker to compare channels!"
                ]
            },
            
            # =====================================================================
            # MARKET & FINANCE
            # =====================================================================
            "market": {
                "keywords": ["market", "price", "sell", "profit", "cost", "income", 
                           "mandi", "trading", "finance", "economics"],
                "responses": [
                    "💰 **Finance & Market Management:**\n\n**Use Finance Tracker Module:**\n\n**Track Expenses:**\n• Seeds: ₹5,000-15,000/ha\n• Fertilizers: ₹10,000-25,000/ha\n• Pesticides: ₹5,000-12,000/ha\n• Irrigation: ₹8,000-20,000/ha\n• Labor: ₹15,000-40,000/ha\n• **Total**: ₹43,000-1,12,000/ha\n\n**Track Income:**\n• Crop yield × Market price\n• Government subsidies\n• Insurance claims\n\n**Calculate Profit:**\n• Net Profit = Income - Expenses\n• ROI = (Profit/Investment) × 100\n• Target ROI: 40-60%",
                    
                    "📈 **Market Intelligence:**\n\n**Price Information Sources:**\n• **e-NAM Portal**: Real-time mandi prices\n• **Agmarknet**: Historical price data\n• **Kisan App**: Government platform\n• **Farmer Apps**: Market linkages\n\n**Selling Strategies:**\n\n1. **Immediate Sale** (Post-harvest):\n   • ✅ Quick cash flow\n   • ❌ Lower prices (supply glut)\n   • Best for: Perishables\n\n2. **Stored Sale** (After 2-3 months):\n   • ✅ 20-40% higher prices\n   • ❌ Storage costs + risks\n   • Best for: Grains, pulses\n\n3. **Contract Farming**:\n   • ✅ Guaranteed price\n   • ✅ Input support\n   • ❌ Fixed price (no upside)\n\n💡 **Tip**: Check prices in 3-4 mandis before selling!",
                    
                    "🤝 **Farmer Producer Organizations (FPOs):**\n\n**Benefits:**\n✅ **Better Prices**: 15-20% higher through collective bargaining\n✅ **Input Savings**: Bulk purchase discounts\n✅ **Market Access**: Direct B2B connections\n✅ **Quality Premium**: Certification support\n✅ **Reduced Middlemen**: More profit share\n✅ **Shared Resources**: Equipment, storage\n\n**How to Join:**\n1. Check local FPOs in your district\n2. Membership fee: ₹1,000-5,000\n3. Minimum 10 farmers required\n4. Register under Companies Act\n\n**Success Stories:**\n• Kerala FPO increased pepper prices by 25%\n• Karnataka vegetable FPO exports to Dubai\n\n🚀 Collective strength = Better profits!"
                ]
            },
            
            # =====================================================================
            # ORGANIC FARMING
            # =====================================================================
            "organic": {
                "keywords": ["organic", "natural", "chemical-free", "bio", "sustainable", 
                           "certification", "biodynamic"],
                "responses": [
                    "♻️ **Organic Farming Essentials:**\n\n**Core Principles:**\n✅ No synthetic chemicals (pesticides/fertilizers)\n✅ Soil health focus\n✅ Biodiversity conservation\n✅ Natural pest management\n✅ Crop rotation mandatory\n\n**Permitted Inputs:**\n• **Fertilizers**: Compost, FYM, vermicompost, green manure\n• **Pesticides**: Neem, BT, pheromone traps\n• **Amendments**: Rock phosphate, lime, gypsum\n\n**Kerala Organic Crops:**\n• **Spices**: Pepper, cardamom, turmeric (high demand)\n• **Vegetables**: Premium in urban markets\n• **Fruits**: Banana, pineapple (export potential)\n• **Coconut**: Organic virgin oil premium",
                    
                    "📜 **Organic Certification Process:**\n\n**Timeline: 2-3 Years**\n\n**Year 1-2: Conversion Period**\n• Stop all chemical use\n• Document all practices\n• Soil testing (quarterly)\n• Cannot label as organic yet\n\n**Year 3: First Certification**\n• Apply to certification agency\n• On-site inspection\n• Soil/water testing\n• Certificate valid 1 year\n\n**Certification Agencies in India:**\n• NPOP (National Program)\n• PGS (Participatory Guarantee System)\n• IMO (India Organic)\n• Ecocert, USDA Organic (export)\n\n**Costs:**\n• Certification: ₹15,000-30,000 annually\n• Inspection: ₹5,000-10,000\n\n**Market Premium:**\n• Vegetables: 20-30% higher\n• Spices: 40-50% higher\n• Export: 2x premium\n\n🌱 Worth the investment for serious farmers!"
                ]
            },
            
            # =====================================================================
            # TECHNOLOGY & SMART FARMING
            # =====================================================================
            "technology": {
                "keywords": ["technology", "smart", "ai", "drone", "app", "digital", 
                           "automation", "iot", "machine learning", "artificial intelligence"],
                "responses": [
                    "🤖 **Smart Agriculture Technology:**\n\n**Our Platform Features:**\n\n1. **IoT Sensors** (Real-time monitoring):\n   • DHT22: Temperature + Humidity\n   • Capacitive: Soil moisture\n   • BH1750: Light intensity\n   • RS485: NPK nutrients\n   • pH sensors: Soil acidity\n\n2. **AI/ML Modules**:\n   • Crop Recommendation (85% accuracy)\n   • Disease Detection (image recognition)\n   • Weather Forecasting (7-day)\n   • Yield Prediction (historical data)\n\n3. **Automation**:\n   • Smart irrigation scheduling\n   • Alert notifications\n   • Task reminders\n   • Finance tracking",
                    
                    "📊 **Impact of Smart Farming:**\n\n**Resource Optimization:**\n✅ **30% Water Savings**: Sensor-based irrigation\n✅ **20% Fertilizer Reduction**: Precise application\n✅ **25% Energy Savings**: Automated systems\n\n**Productivity Gains:**\n✅ **20-30% Yield Increase**: Optimal conditions\n✅ **40% Labor Reduction**: Automation\n✅ **50% Faster Disease Detection**: AI imaging\n\n**Financial Benefits:**\n✅ **15-25% Cost Reduction**: Resource efficiency\n✅ **30-40% Profit Increase**: Better yields + lower costs\n✅ **ROI**: 18-24 months\n\n**Environmental:**\n✅ Reduced chemical runoff\n✅ Lower carbon footprint\n✅ Sustainable practices",
                    
                    "🚁 **Future Technologies:**\n\n**Drones** (Coming soon):\n• Crop health monitoring (NDVI imaging)\n• Precision spraying (90% chemical savings)\n• Seed planting in remote areas\n• Cost: ₹50,000-2,00,000\n\n**Satellite Imaging**:\n• Monitor entire farm from space\n• Detect stress before visible\n• Water stress mapping\n• Services: ₹5,000-15,000/year\n\n**Blockchain** (Supply chain):\n• Farm-to-fork traceability\n• Fair price transparency\n• Prevent fraud\n• Export documentation\n\n**AI Robots**:\n• Autonomous weeding\n• Selective harvesting\n• 24/7 operations\n\n💡 Technology adoption = Competitive advantage!"
                ]
            },
            
            # =====================================================================
            # KERALA-SPECIFIC AGRICULTURE
            # =====================================================================
            "kerala_farming": {
                "keywords": ["kerala", "kochi", "trivandrum", "calicut", "monsoon", 
                           "tropical", "spices", "coconut", "rubber"],
                "responses": [
                    "🌴 **Kerala Agriculture Overview:**\n\n**Climate:**\n• **Tropical**: Hot + humid year-round\n• **Rainfall**: 3000mm annually (heavy monsoons)\n• **Temperature**: 23-33°C (minimal variation)\n• **Two Monsoons**: SW (June-Sept), NE (Oct-Nov)\n\n**Major Crops:**\n\n**Plantation:**\n• Coconut (33% of India's production)\n• Rubber (90% of production)\n• Tea (Munnar, Wayanad)\n• Coffee (Arabica + Robusta)\n\n**Spices:**\n• Black Pepper (50% production)\n• Cardamom (70% production)\n• Ginger, Turmeric, Cinnamon\n\n**Food Crops:**\n• Rice (Kuttanad paddy fields)\n• Tapioca, Banana, Vegetables",
                    
                    "⚠️ **Kerala Farming Challenges:**\n\n**Issues:**\n1. **Heavy Rainfall**: Soil erosion, waterlogging\n2. **High Humidity**: Fungal disease pressure\n3. **Small Holdings**: Average 0.5 ha/farmer\n4. **Labor Shortage**: Migration to cities\n5. **Wild Animal Attacks**: Elephants, boar\n6. **Climate Change**: Erratic weather patterns\n\n**Solutions:**\n✅ **Terrace Farming**: Prevent erosion\n✅ **Drainage Systems**: Manage water\n✅ **Disease-Resistant Varieties**: Hybrid seeds\n✅ **Mechanization**: Reduce labor dependency\n✅ **High-Value Crops**: Spices, organics\n✅ **Smart Farming**: Technology adoption\n\n📱 Our platform addresses these challenges!"
                ]
            },
            
            # =====================================================================
            # GENERAL FARMING QUERIES
            # =====================================================================
            "general": {
                "keywords": ["farming", "agriculture", "cultivation", "farm", "grow", "plant"],
                "responses": [
                    "🌾 **Smart Agriculture Platform Overview:**\n\n**Available Modules:**\n\n📊 **Sensor Monitoring**: Real-time farm data\n🌤️ **Weather Dashboard**: 7-day forecasts\n🌱 **Crop Recommendation**: AI crop selection\n🔬 **Disease Detection**: Image-based diagnosis\n💧 **Irrigation Scheduler**: Smart watering\n🧪 **Fertilizer Planner**: NPK management\n🐛 **Pest Alert System**: Early warnings\n💰 **Finance Tracker**: Profit/loss analysis\n📈 **Analytics Dashboard**: Data insights\n🎯 **Task Scheduler**: Activity planning\n🤖 **AI Chat Assistant**: 24/7 support\n\n**How to Start:**\n1. Complete profile setup\n2. Enter farm details\n3. Connect sensors (if available)\n4. Explore modules\n5. Get recommendations!"
                ]
            }
        }
        
        # Greetings
        self.greetings = {
            "keywords": ["hello", "hi", "hey", "namaste", "good morning", "good afternoon", "good evening", "vanakkam"],
            "responses": [
                "🙏 Namaste! Welcome to Smart Agriculture Assistant. How can I help with your farming needs today?",
                "👋 Hello! I'm your AI Agriculture Expert. What would you like to know about farming?",
                "Hi there! 🌾 Ready to help with crops, sensors, weather, diseases, or any farming question!"
            ]
        }
        
        # Thanks
        self.thanks = {
            "keywords": ["thank", "thanks", "thankyou", "appreciate", "grateful"],
            "responses": [
                "You're welcome! 😊 Happy farming! Feel free to ask more questions anytime.",
                "Glad I could help! 🌱 Wishing you abundant harvests! Don't hesitate to reach out.",
                "My pleasure! 🌾 Remember, I'm here 24/7 for all your agricultural queries!"
            ]
        }
    
    def get_response(self, user_input):
        """Generate intelligent response"""
        user_input_lower = user_input.lower()
        
        # Greetings
        if any(kw in user_input_lower for kw in self.greetings["keywords"]):
            return random.choice(self.greetings["responses"])
        
        # Thanks
        if any(kw in user_input_lower for kw in self.thanks["keywords"]):
            return random.choice(self.thanks["responses"])
        
        # Find best match
        best_match = None
        max_score = 0
        
        for topic, data in self.knowledge_base.items():
            score = sum(1 for kw in data["keywords"] if kw in user_input_lower)
            if score > max_score:
                max_score = score
                best_match = topic
        
        if best_match and max_score > 0:
            return random.choice(self.knowledge_base[best_match]["responses"])
        
        # Context-specific responses
        if "how" in user_input_lower and ("increase" in user_input_lower or "improve" in user_input_lower):
            return "🚀 **To Improve Farm Productivity:**\n\n✅ Use **Sensor Monitoring** for optimal conditions\n✅ Check **Weather Dashboard** before activities\n✅ Select right crops via **Crop Recommendation**\n✅ **Early disease detection** saves crops\n✅ **Smart irrigation** saves water\n✅ Track finances with **Profit Tracker**\n\n**Result**: 20-30% yield increase with integrated approach!"
        
        if "problem" in user_input_lower or "issue" in user_input_lower:
            return "🔍 **I Can Help Diagnose Issues!**\n\nPlease provide:\n🌱 What crop are you growing?\n📍 What symptoms? (yellowing, spots, wilting)\n🌡️ Current conditions? (hot, wet, dry)\n📸 Upload image to **Disease Detection** module!\n\nI'll guide you to the solution!"
        
        if "module" in user_input_lower or "feature" in user_input_lower:
            return "📱 **Platform Features:**\n\n📊 Sensor Monitoring\n🌤️ Weather Dashboard\n🌱 Crop Recommendation\n🔬 Disease Detection\n💧 Irrigation Scheduler\n🧪 Fertilizer Planner\n🐛 Pest Management\n💰 Finance Tracker\n📈 Analytics\n🎯 Task Scheduler\n🤖 AI Chat (me!)\n\nWhich would you like to explore?"
        
        # Default
        defaults = [
            "🤔 Could you be more specific? I can help with:\n• Crops & planting\n• Soil & fertilizers\n• Water & irrigation\n• Pests & diseases\n• Weather planning\n• Market prices\n• Sensor data\n\nWhat interests you?",
            "I'm here to help! Try asking about:\n✅ Specific crops\n✅ Disease problems\n✅ Soil management\n✅ Irrigation scheduling\n✅ Platform modules\n\nWhat would you like to know?"
        ]
        
        return random.choice(defaults)
    
    def get_quick_questions(self):
        """Return quick questions"""
        return [
            "How do I check sensor readings?",
            "What crops are best for Kerala?",
            "How to detect plant diseases?",
            "When should I apply fertilizers?",
            "How to save water with drip irrigation?",
            "What is the weather forecast?",
            "How to control pests naturally?",
            "How to improve soil fertility?",
            "What is NPK and why important?",
            "How to increase crop yield?"
        ]

# Global instance
agriculture_kb = AgricultureKnowledgeBase()
