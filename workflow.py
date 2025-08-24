from typing import Dict, List, TypedDict, Annotated
from langgraph.graph import StateGraph
from langchain_core.messages import HumanMessage, AIMessage
import arxiv
from datetime import datetime, timedelta
import json
import pandas as pd
from config import MAX_RESULTS, DAYS_BACK, PAPER_SUMMARIES_DIR, RECOMMENDATIONS_DIR
import ollama
from visualizer import WorkflowVisualizer
from summarizer import PaperSummarizer
from arxiv_client import ArxivClient

class WorkflowState(TypedDict):
    query: str
    papers: List[Dict]
    summaries: List[Dict]
    final_output: Dict
    state_history: List[Dict]

def search_papers(state: WorkflowState) -> WorkflowState:
    print("Searching for papers...")
    
    # 使用ArxivClient类
    client = ArxivClient()
    papers = client.search_papers(state['query'], MAX_RESULTS)
    
    state['papers'] = papers
    state_copy = {
        'query': state['query'],
        'papers': papers,
        'summaries': [],
        'final_output': {}
    }
    state['state_history'].append(state_copy)
    return state

def summarize_papers(state: WorkflowState) -> WorkflowState:
    print("Generating summaries...")

    summarizer = PaperSummarizer()
    summaries = []
    for paper in state['papers']:
        paper_with_summary = summarizer.generate_summary(paper)
        summaries.append(paper_with_summary)
    
    state['summaries'] = summaries
    state_copy = {
        'query': state['query'],
        'papers': state['papers'],
        'summaries': summaries,
        'final_output': {}
    }
    state['state_history'].append(state_copy)
    return state

def save_results(state: WorkflowState) -> WorkflowState:
    print("Saving results...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    detailed_summaries = []
    for paper in state['summaries']:
        if 'summary' in paper and isinstance(paper['summary'], dict):
            paper_entry = {
                'title': paper['title'],
                'authors': paper['authors'],
                'published': paper['published'],
                'abstract': paper['abstract'],
                'pdf_url': paper['pdf_url'],
                'arxiv_id': paper['arxiv_id'],
                'categories': paper['categories'],
                'summary': paper['summary']
            }
            detailed_summaries.append(paper_entry)
    
    detailed_filename = f"{PAPER_SUMMARIES_DIR}/detailed_summaries_{timestamp}.json"
    with open(detailed_filename, 'w') as f:
        json.dump(detailed_summaries, f, indent=2)
    
    concise_summaries = []
    for paper in state['summaries']:
        if 'summary' in paper and isinstance(paper['summary'], dict):
            paper_entry = {
                'title': paper['title'],
                'authors': paper['authors'],
                'published': paper['published'],
                'summary': paper['summary'],
                'pdf_url': paper['pdf_url']
            }
            concise_summaries.append(paper_entry)
    
    concise_filename = f"{RECOMMENDATIONS_DIR}/concise_summaries_{timestamp}.json"
    with open(concise_filename, 'w') as f:
        json.dump(concise_summaries, f, indent=2)
    
    visualizer = WorkflowVisualizer()
    workflow_graph = visualizer.create_workflow_graph(state['state_history'], state['query'])
    timeline_graph = visualizer.create_execution_timeline(state['state_history'])
    execution_log = visualizer.save_execution_log(state['state_history'], state['query'])
    
    state['final_output'] = {
        'detailed_file': detailed_filename,
        'concise_file': concise_filename,
        'workflow_graph': workflow_graph,
        'timeline_graph': timeline_graph,
        'execution_log': execution_log
    }
    
    # 添加state_copy，保持与其他函数的一致性
    state_copy = {
        'query': state['query'],
        'papers': state['papers'],
        'summaries': state['summaries'],
        'final_output': state['final_output']
    }
    state['state_history'].append(state_copy)
    
    print(f"Results saved to:")
    print(f"- Detailed summaries: {detailed_filename}")
    print(f"- Concise summaries: {concise_filename}")
    print(f"- Workflow visualization: {workflow_graph}")
    print(f"- Execution timeline: {timeline_graph}")
    print(f"- Execution log: {execution_log}")
    
    return state

def create_workflow():
    workflow = StateGraph(WorkflowState)
    
    workflow.add_node("search", search_papers)
    workflow.add_node("summarize", summarize_papers)
    workflow.add_node("save", save_results)
    
    workflow.add_edge("search", "summarize")
    workflow.add_edge("summarize", "save")
    
    workflow.set_entry_point("search")
    
    return workflow.compile() 