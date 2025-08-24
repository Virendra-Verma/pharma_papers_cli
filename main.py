import argparse
import csv
import sys
from Bio import Entrez

# Configure Entrez API
Entrez.email = "your_email@example.com"  # Replace with your email (NCBI requires it)

# Keywords for pharma/biotech affiliation detection
COMPANY_KEYWORDS = ["pharma", "biotech", "therapeutics", "pharmaceutical", "biosciences", "inc", "ltd", "corp", "company"]


def fetch_pubmed_papers(query, max_results=50, debug=False):
    if debug:
        print(f"[DEBUG] Searching PubMed for query: {query}")

    # Search PubMed
    handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
    record = Entrez.read(handle)
    handle.close()
    id_list = record["IdList"]

    if debug:
        print(f"[DEBUG] Found {len(id_list)} papers")

    if not id_list:
        return []

    # Fetch details
    handle = Entrez.efetch(db="pubmed", id=",".join(id_list), rettype="medline", retmode="xml")
    records = Entrez.read(handle)
    handle.close()

    papers = []
    for article in records["PubmedArticle"]:
        pmid = article["MedlineCitation"]["PMID"]
        title = article["MedlineCitation"]["Article"]["ArticleTitle"]
        pub_date = article["MedlineCitation"]["Article"]["Journal"]["JournalIssue"].get("PubDate", {})
        pub_date_str = " ".join(pub_date.get(k, "") for k in ["Year", "Month", "Day"]).strip()

        authors = article["MedlineCitation"]["Article"].get("AuthorList", [])
        non_academic_authors = []
        company_affiliations = []
        corresponding_email = None

        for author in authors:
            aff_info = author.get("AffiliationInfo", [])
            if aff_info:
                aff_text = aff_info[0]["Affiliation"]
                # Detect company affiliation
                if any(keyword in aff_text.lower() for keyword in COMPANY_KEYWORDS):
                    full_name = f"{author.get('ForeName', '')} {author.get('LastName', '')}".strip()
                    non_academic_authors.append(full_name)
                    company_affiliations.append(aff_text)

                # Extract email if present
                if "@" in aff_text:
                    corresponding_email = aff_text.split()[0]

        if non_academic_authors:
            papers.append({
                "PubmedID": pmid,
                "Title": title,
                "Publication Date": pub_date_str,
                "Non-academic Author(s)": ", ".join(non_academic_authors),
                "Company Affiliation(s)": "; ".join(company_affiliations),
                "Corresponding Author Email": corresponding_email or ""
            })
    return papers


def save_to_csv(papers, filename):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["PubmedID", "Title", "Publication Date", "Non-academic Author(s)", "Company Affiliation(s)", "Corresponding Author Email"])
        writer.writeheader()
        for paper in papers:
            writer.writerow(paper)


def main():
    parser = argparse.ArgumentParser(description="Fetch PubMed papers with pharma/biotech author affiliations.")
    parser.add_argument("query", help="Search query for PubMed (supports full PubMed syntax).")
    parser.add_argument("-d", "--debug", action="store_true", help="Enable debug output.")
    parser.add_argument("-f", "--file", help="Output filename (CSV). If not provided, prints to console.")

    args = parser.parse_args()

    papers = fetch_pubmed_papers(args.query, debug=args.debug)

    if not papers:
        print("No pharma/biotech papers found.")
        return

    if args.file:
        save_to_csv(papers, args.file)
        print(f"Saved {len(papers)} papers to {args.file}")
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=["PubmedID", "Title", "Publication Date", "Non-academic Author(s)", "Company Affiliation(s)", "Corresponding Author Email"])
        writer.writeheader()
        for paper in papers:
            writer.writerow(paper)


if __name__ == "__main__":
    main()
