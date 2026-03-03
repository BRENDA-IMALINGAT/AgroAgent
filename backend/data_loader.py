# AgroAgent Uganda: Multi-Source Dataset Integration Hub
# This module maps the core public datasets to the respective AI agents and provides 
# API access points for real-time agricultural intelligence.

import requests
import json
import os

class AgriDataLoader:
    def __init__(self):
        self.sources = {
            "FAOSTAT": {
                "purpose": "Crop yields, production trends, food security",
                "portal": "https://www.fao.org/faostat/en/#data",
                "api_info": "https://www.fao.org/faostat/en/#api",
                "agents": ["ImpactAgent", "AgroAgent"]
            },
            "World Bank": {
                "purpose": "Socio-economic & agricultural development analysis",
                "portal": "https://data.worldbank.org/",
                "api_endpoint": "https://api.worldbank.org/v2/country/UGA/indicator/AG.YLD.CREL.KG?format=json",
                "agents": ["TrustAgent", "ImpactAgent"]
            },
            "CGIAR": {
                "purpose": "Advanced agricultural research (Disease, Soil, Seeds)",
                "portal": "https://data.cgiar.org/",
                "agents": ["AgroAgent", "SentinelAgent"]
            },
            "NASA Earth Data": {
                "purpose": "Climate risk modeling (Rainfall, Soil Moisture, NDVI)",
                "search": "https://search.earthdata.nasa.gov/",
                "agents": ["SentinelAgent", "RiskAgent"]
            },
            "NOAA": {
                "purpose": "Weather & climate forecasting",
                "portal": "https://www.ncei.noaa.gov/access",
                "agents": ["SentinelAgent"]
            },
            "OpenGov": {
                "purpose": "Governance, transparency & trust studies",
                "portal": "https://www.data.gov/",
                "agents": ["TrustAgent", "DAO"]
            },
            "UCI ML": {
                "purpose": "Trust, fraud & behavioral datasets",
                "portal": "https://archive.ics.uci.edu/ml/index.php",
                "agents": ["TrustAgent"]
            },
            "Hugging Face": {
                "purpose": "NLP & Conversational AI (Multilingual)",
                "portal": "https://huggingface.co/datasets",
                "agents": ["LinguistAgent"]
            },
            "Kaggle": {
                "purpose": "Model benchmarking & Rapid Prototyping",
                "portal": "https://www.kaggle.com/datasets",
                "agents": ["Supervisors", "All Agents"]
            },
            "GEOGLAM": {
                "purpose": "Crop monitoring for food security (Early Warning)",
                "portal": "https://cropmonitor.org/",
                "agents": ["SentinelAgent", "ImpactAgent"]
            },
            "FEWS NET": {
                "purpose": "Famine early warning & agricultural trade trends",
                "portal": "https://fews.net/east-africa/uganda",
                "agents": ["BrokerAgent", "ImpactAgent"]
            }
        }

    def get_world_bank_data(self, indicator="AG.YLD.CREL.KG", country="UGA"):
        """
        Fetches agricultural data from World Bank API.
        Example: AG.YLD.CREL.KG (Cereal yield kg per hectare)
        """
        url = f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            return {"error": str(e)}
        return None

    def get_faostat_sample(self):
        """
        Instructions for FAOSTAT: Use the 'Download Data' button on the portal
        to get CSV/JSON dumps for specific crop production metrics.
        """
        return "Visit https://www.fao.org/faostat/en/#data for CSV downloads."

    def load_hf_dataset(self, dataset_name="squad"):
        """
        Snippet to load Hugging Face datasets in Python.
        """
        return f"from datasets import load_dataset\ndataset = load_dataset('{dataset_name}')"

    def map_datasets_to_agents(self):
        """
        Prints a mapping of datasets to internal project agents.
        """
        mapping = {}
        for source, info in self.sources.items():
            for agent in info["agents"]:
                if agent not in mapping:
                    mapping[agent] = []
                mapping[agent].append(source)
        return mapping

if __name__ == "__main__":
    loader = AgriDataLoader()
    print("Dataset Agent Mapping:")
    print(json.dumps(loader.map_datasets_to_agents(), indent=4))
