# Deep Agricultural Knowledge Base for AgroAgent Uganda
# Contains technical details on soil, pests, treatments, and post-harvest handling.

AGRI_KNOWLEDGE = {
    "English": {
        "datasets": {
            "core_agriculture": {
                "name": "FAOSTAT (FAO)",
                "desc": "Crop yields, production trends, and food security analysis.",
                "url": "https://www.fao.org/faostat/en/#data",
                "learned_insight": "Latest FAOSTAT trends show a 15% increase in maize productivity in East Africa over the last 5 years due to improved seed varieties."
            },
            "socio_economic": {
                "name": "World Bank Open Data",
                "desc": "Poverty indicators and agricultural development statistics.",
                "url": "https://data.worldbank.org/",
                "learned_insight": "World Bank data indicates that 1 in 4 Ugandan households rely on coffee as their primary cash crop, emphasizing the need for robust price negotiation."
            },
            "research": {
                "name": "CGIAR",
                "desc": "Advanced research on crop diseases, soil health, and climate-resilient farming.",
                "url": "https://data.cgiar.org/",
                "learned_insight": "CGIAR research confirms that intercropping bananas with coffee reduces pest pressure and increases soil nitrogen retention."
            },
            "climate_risk": {
                "name": "NASA Earth Data & NOAA",
                "desc": "Rainfall, soil moisture, drought indices (NDVI), and historical weather trends.",
                "url": "https://search.earthdata.nasa.gov/",
                "learned_insight": "NASA satellite data shows that late-season rains in Uganda are becoming more volatile, making post-harvest drying critical to avoid rot."
            },
            "governance_trust": {
                "name": "Open Government Data & UCI",
                "desc": "Public service delivery, transparency, and fraud detection datasets.",
                "url": "https://www.data.gov/",
                "uci_url": "https://archive.ics.uci.edu/ml/index.php"
            },
            "nlp_knowledge": {
                "name": "Hugging Face & Common Crawl",
                "desc": "Natural language corpora (SQuAD, multilingual) and web-scale agricultural knowledge.",
                "url": "https://huggingface.co/datasets",
                "common_crawl": "https://commoncrawl.org/the-data/get-started/"
            },
            "benchmarking": {
                "name": "Kaggle",
                "desc": "Ready-to-use datasets for crop yield prediction and weather-yield modeling.",
                "url": "https://www.kaggle.com/datasets"
            },
            "early_warning": {
                "name": "GEOGLAM & FEWS NET",
                "desc": "Crop monitoring for food security and early warning on drought or yield failure.",
                "url": "https://cropmonitor.org/",
                "fews_net": "https://fews.net/east-africa/uganda",
                "learned_insight": "FEWS NET reports highlight that early warning signals for drought in North Uganda allow for proactive storage of grain reserves."
            }
        },
        "soil": {
            "acidic": "Soil pH is low (acidic). Apply Lime (500kg/acre) and organic compost.",
            "nutrient_deficiency": "Yellow veins: Magnesium; Purple leaves: Phosphorus. Use NPK 17:17:17.",
            "testing": "Test soil every 2 seasons (Makerere/DAO Lab).",
            "default": "Add organic matter (mulching/green manure) to retain moisture.",
            "resources": "For detailed soil maps, visit [Uganda Soil Portal](http://soil.agriculture.go.ug/) and [CGIAR Soil Health](https://data.cgiar.org/)."
        },
        "post_harvest": {
            "maize": "Dry maize below 13.5% moisture to avoid Aflatoxins. Use salt test.",
            "coffee": "Wash/ferment coffee; dry on raised mesh beds (not bare ground).",
            "cassava": "Peel/chip immediately. Dry on clean platforms.",
            "storage": "Use PICS bags for hermetic, chemical-free storage.",
            "default": "Airtight storage reduces 30% harvest losses.",
            "resources": "Check [FAO Post-Harvest Guidelines](http://www.fao.org/faostat/en/#data) and [World Bank Agriculture Data](https://data.worldbank.org/) for development metrics."
        },
        "market": {
            "coffee": "Mbarara Robusta: 8,200 UGX; Masaka: 8,500 UGX. Dry well.",
            "matooke": "Nakasero: 28,500 UGX per bunch.",
            "maize": "Kisenyi Market: 1,200 UGX per kg.",
            "beans": "Kalerwe Market: 3,500 UGX per kg.",
            "cocoa": "Bundibugyo (ICCO): 12,000 UGX per kg.",
            "vanilla": "Export price: ~50,000 UGX (Volatile).",
            "uganda_hubs": "Kisenyi (Maize: 1,200), Nakasero (Matooke: 28,500), Mbarara (Coffee: 8,500).",
            "export_intel": "Cocoa prices in Bundibugyo follow the ICCO daily price. Vanilla targets the European export window (Dec-Feb).",
            "resources": "Official daily prices can be tracked at [Uganda Coffee Development Authority (UCDA)](https://ugandacoffee.go.ug/) and [World Bank Open Data](https://data.worldbank.org/)."
        },
        "new_crops": {
            "cocoa": "Cocoa takes 3-5 years to fruit. It requires shade when young (use bananas as shade). Prune regularly to prevent Black Pod disease.",
            "hass_avocado": "Hass is for export. Grafted trees fruit in 2-3 years. Ensure your farm is certified for Global GAP if you want to sell to elite exporters.",
            "macadamia": "Plant Macadamia at 8m x 8m spacing. It is highly drought resistant once established. Yields increase significantly after year 7.",
            "resources": "Refer to [CGIAR Research](https://data.cgiar.org/) for specialized crop modules and climate-resilient seeds."
        }
    },
    "Luganda": {
        "datasets": {
            "core_agriculture": {
                "name": "FAOSTAT",
                "desc": "Bbeeyi y'ebirime n'obutebenkevu bw'emmere mu nsi yonna.",
                "url": "https://www.fao.org/faostat/en/#data"
            },
            "climate_risk": {
                "name": "NASA Earth Data",
                "desc": "Okulondoola obulwadde bw'ebirime n'obudde nga okozesa satelayiti.",
                "url": "https://search.earthdata.nasa.gov/"
            }
        },
        "soil": {
            "acidic": "Ettaka lyo lirimu asidi mungi. Kozesa Nakavundira (Lime) okutereeza ettaka. Yongeramu ebigimusa eby'obutonde.",
            "testing": "Pima ettaka lyo okumanya obugimu bwayo. Genda ku Makerere University oba ofune aba DAO abakuyambe.",
            "default": "Ettaka eggimu lyetaaga okubikka (mulching) n'okukozesa ebisubi ebivunda okukuuma amazzi mu ttaka.",
            "resources": "Laba ebiragiro ebipya ku [NASA Earth Data](https://search.earthdata.nasa.gov/) oba [CGIAR Research](https://data.cgiar.org/)."
        },
        "post_harvest": {
            "maize": "Okutangira obulwadde bwa Aflatoxin, kaza kasooli wo amale okukala ddala (omuyungule). Kozesa mabaasi amakalu (PICS bags).",
            "coffee": "Ekawa erina okukazibwa ku butanda era otyo tesaana ku genda ku ttaka kutangira kuvunda.",
            "default": "Okutereka emmere mu ngeri ennungi kwongera ku bbeeyi n'okutangira ebiwuka okuyingira mu mmere.",
            "resources": "Laba obuyambi ku [FAOSTAT Open Portal](http://www.fao.org/faostat/en/#data)."
        },
        "market": {
            "coffee": "Bbeeyi mu **Mbarara**: Kawa 8,200 UGX. Mu **Masaka**: Kawa 8,500 UGX.",
            "matooke": "Amatooke mu **Nakasero**: 28,500 UGX.",
            "maize": "Kasooli mu **Kisenyi**: 1,200 UGX.",
            "beans": "Bijanjaalo mu **Kalerwe**: 3,500 UGX.",
            "default": "Bbeeyi mu **Kisenyi**: Kasooli 1,200 UGX. **Nakasero**: Amatooke 28,500 UGX. **Mbarara**: Kawa 8,500 UGX.",
            "resources": "Soma ku [World Bank Agriculture](https://data.worldbank.org/) okumanya bbeeyi n'embeera y'ebyenfuna mu Uganda."
        },
        "new_crops": {
            "cocoa": "Kakawa ayagala ekisikirize nga akyali muto. Simbira mu bitooke afune ekisikirze.",
            "hass_avocado": "Ovakedo (Hass) alina akatale kungi mu nsi yonna. Simba ensigo enzibe (grafted) efune emmere mangu.",
            "resources": "Genda ku [CGIAR Research](https://data.cgiar.org/) ofune obuyambi."
        }
    }
}
