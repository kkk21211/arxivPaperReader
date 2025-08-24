import ollama
from typing import Dict
import json
from config import SKIP_AI_SUMMARY

class PaperSummarizer:
    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name

    def generate_summary(self, paper: Dict) -> Dict:
        if SKIP_AI_SUMMARY:
            paper['summary'] = {
                "Main research question/problem": "AI summary disabled",
                "Key methodology/approach": "AI summary disabled", 
                "Main findings/results": "AI summary disabled",
                "Significance/contribution": "AI summary disabled"
            }
            return paper
            
        prompt = f"""
        Please provide a concise summary of the following research paper:
        
        Title: {paper['title']}
        Abstract: {paper['abstract']}
        
        You MUST respond with ONLY a valid JSON object containing exactly these 4 fields:
        {{
            "Main research question/problem": "Brief description of the main research question or problem addressed",
            "Key methodology/approach": "Brief description of the key methods or approaches used",
            "Main findings/results": "Brief description of the main findings or results",
            "Significance/contribution": "Brief description of the significance or contribution of the work"
        }}
        
        CRITICAL REQUIREMENTS:
        1. Return ONLY the JSON object, no other text
        2. Use exact field names as shown above
        3. Keep each field concise (1-2 sentences maximum)
        4. Do not include any explanations, comments, or additional text
        5. Ensure the JSON is valid and parseable
        """
        
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a research paper summarizer. Provide clear, concise summaries in JSON format."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            content = response['message']['content']
            
            try:
                # 清理内容，移除多余的换行符和空格
                cleaned_content = content.strip()
                # 尝试直接解析
                summary = json.loads(cleaned_content)
            except json.JSONDecodeError:
                # 如果直接解析失败，尝试提取JSON部分
                try:
                    start_idx = cleaned_content.find('{')
                    end_idx = cleaned_content.rfind('}') + 1
                    if start_idx != -1 and end_idx != 0:
                        json_str = cleaned_content[start_idx:end_idx]
                        summary = json.loads(json_str)
                    else:
                        raise json.JSONDecodeError("No JSON object found", cleaned_content, 0)
                except json.JSONDecodeError:
                    # 如果还是失败，使用默认摘要
                    summary = {
                        "Main research question/problem": "N/A",
                        "Key methodology/approach": "N/A",
                        "Main findings/results": "N/A",
                        "Significance/contribution": "N/A",
                        "raw_response": content
                    }
            
            paper['summary'] = summary
            return paper
            
        except Exception as e:
            print(f"Error generating summary: {str(e)}")
            paper['summary'] = {
                "error": "Failed to generate summary",
                "details": str(e)
            }
            return paper 