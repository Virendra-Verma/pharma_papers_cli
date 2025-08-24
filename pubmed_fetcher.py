from typing import List, Dict, Optional
from Bio import Entrez
import sys

COMPANY_KEYWORDS = ["pharma", "biotech", "therapeutics", "pharmaceutical", "biosciences", "inc", "ltd", "corp", "company"]

Entrez.email = "your_email@example.com"

def fetch_pubmed_ids(query: str, max_results: int = 50, debug: bool = False) -> List[str]:
    """Fetch PubMed IDs for a given query."""
    try:
        if debug:
            print(f"[DEBUG] Searching PubMed for query: {query}")
        handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
        record = Entrez.read(handle)
        handle.close()
        return record.get("IdList", [])
    except Exception as e:
        print(f"[ERROR] Failed to fetch PubMed IDs: {e}", file=sys.stderr)
        return []

def fetch_papers(id_list: List[str], debug: bool = False) -> List[Dict[str, str]]:
    """Fetch paper details and filter by non-academic/industry authors."""
    if not id_list:
        return []
    try:
        handle = Entrez.efetch(db="pubmed", id=",".join(id_list), rettype="medline", retmode="xml")
        records = Entrez.read(handle)
        handle.close()
    except Exception as e:
        print(f"[ERROR] Failed to fetch paper details: {e}", file=sys.stderr)
        return []

    papers: List[Dict[str, str]] = []
    for article in records.get("PubmedArticle", []):
        pmid = article["MedlineCitation"]["PMID"]
        title = article["MedlineCitation"]["Article"]["ArticleTitle"]
        pub_date_dict = article["MedlineCitation"]["Article"]["Journal"]["JournalIssue"].get("PubDate", {})
        pub_date = " ".join(pub_date_dict.get(k, "") for k in ["Year", "Month", "Day"]).strip()

        authors = article["MedlineCitation"]["Article"].get("AuthorList", [])
        non_academic_authors = []
        company_affiliations = []
        corresponding_email: Optional[str] = None

        for author in authors:
            aff_info = author.get("AffiliationInfo", [])
            if aff_info:
                aff_text = aff_info[0].get("Affiliation", "")
                if any(keyword in aff_text.lower() for keyword in COMPANY_KEYWORDS):
                    full_name = f"{author.get('ForeName', '')} {author.get('LastName', '')}".strip()
                    non_academic_authors.append(full_name)
                    company_affiliations.append(aff_text)
                if "@" in aff_text:
                    corresponding_email = aff_text.split()[0]

        if non_academic_authors:
            papers.append({
                "PubmedID": pmid,
                "Title": title,
                "Publication Date": pub_date,
                "Non-academic Author(s)": ", ".join(non_academic_authors),
                "Company Affiliation(s)": "; ".join(company_affiliations),
                "Corresponding Author Email": corresponding_email or ""
            })
    return papers
