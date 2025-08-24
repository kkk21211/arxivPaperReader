import arxiv
from datetime import datetime, timedelta
from typing import List, Dict
import pandas as pd
from config import MAX_RESULTS, DAYS_BACK

class ArxivClient:
    def __init__(self):
        self.client = arxiv.Client()

    def search_papers(self, query: str, max_results: int = MAX_RESULTS) -> List[Dict]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=DAYS_BACK)
        
        date_range = f"[{start_date.strftime('%Y%m%d')} TO {end_date.strftime('%Y%m%d')}]"
        
        full_query = f"{query} AND submittedDate:{date_range}"
        
        search = arxiv.Search(
            query=full_query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending
        )
        
        papers = []
        for result in self.client.results(search):
            paper_info = {
                "title": result.title,
                "authors": [author.name for author in result.authors],
                "abstract": result.summary,
                "pdf_url": result.pdf_url,
                "published": result.published.strftime('%Y-%m-%d %H:%M:%S'),
                "arxiv_id": result.entry_id.split('/')[-1],
                "categories": result.categories
            }
            papers.append(paper_info)
            
        return papers

    def save_papers_to_csv(self, papers: List[Dict], filename: str):
        df = pd.DataFrame(papers)
        df.to_csv(filename, index=False) 