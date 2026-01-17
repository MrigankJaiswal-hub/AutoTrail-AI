# PubMed/CT.gov helpers
# PubMed / ClinicalTrials.gov integration
import logging
import httpx
from typing import List, Dict

logger = logging.getLogger("autotrial.lit")

# Simple PubMed E-Utilities wrapper (no API key required)
# For production, add retries, rate limits, and robust parsing.

def search_pubmed_min(query: str, top_k: int = 8) -> List[Dict]:
    try:
        esearch = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        params = {"db": "pubmed", "retmode": "json", "retmax": str(top_k), "term": query}
        r = httpx.get(esearch, params=params, timeout=10)
        r.raise_for_status()
        ids = r.json().get("esearchresult", {}).get("idlist", [])
        out = []
        for pmid in ids:
            url = "https://pubmed.ncbi.nlm.nih.gov/" + pmid + "/"
            out.append({"title": "", "pmid": pmid, "url": url, "abstract": ""})
        return out
    except Exception as e:
        logger.warning(f"PubMed search failed: {e}, returning empty list")
        return []
