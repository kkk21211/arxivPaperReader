import os
import json
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import Dict, List
from config import OUTPUT_DIR

class WorkflowVisualizer:
    def __init__(self):
        self.visualizations_dir = os.path.join(OUTPUT_DIR, "visualizations")
        os.makedirs(self.visualizations_dir, exist_ok=True)
        
    def create_workflow_graph(self, state_history: List[Dict], query: str) -> str:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        node_positions = {
            'start': (0.1, 0.5),
            'search': (0.3, 0.5),
            'summarize': (0.5, 0.5),
            'save': (0.7, 0.5),
            'end': (0.9, 0.5)
        }
        
        for node, pos in node_positions.items():
            if node in ['start', 'end']:
                circle = patches.Circle(pos, 0.05, fill=True, color='green' if node == 'start' else 'red')
                ax.add_patch(circle)
            else:
                rect = patches.Rectangle((pos[0]-0.1, pos[1]-0.05), 0.2, 0.1, fill=True, color='lightblue')
                ax.add_patch(rect)
            
            label = node.capitalize()
            ax.text(pos[0], pos[1], label, ha='center', va='center')
        
        edges = [('start', 'search'), ('search', 'summarize'), ('summarize', 'save'), ('save', 'end')]
        for start, end in edges:
            start_pos = node_positions[start]
            end_pos = node_positions[end]
            ax.annotate("", xy=end_pos, xytext=start_pos,
                       arrowprops=dict(arrowstyle="->", color="black"))
        
        if state_history:
            final_state = state_history[-1]
            metrics = {
                'Papers Found': len(final_state.get('papers', [])),
                'Summaries Generated': len(final_state.get('summaries', [])),
                'Query': query
            }
            
            metrics_text = "\n".join([f"{k}: {v}" for k, v in metrics.items()])
            ax.text(0.5, 0.2, metrics_text, ha='center', va='center',
                   bbox=dict(facecolor='white', alpha=0.8))
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Paper Recommendation Workflow')
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"workflow_{timestamp}.png"
        filepath = os.path.join(self.visualizations_dir, filename)
        plt.savefig(filepath, bbox_inches='tight', dpi=300)
        plt.close()
        
        return filepath
    
    def create_execution_timeline(self, state_history: List[Dict]) -> str:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        num_states = len(state_history)
        y_positions = [i * 0.2 for i in range(num_states)]
        
        ax.plot([0.1, 0.9], [0, 0], 'k-', linewidth=2)
        
        for i, state in enumerate(state_history):
            circle = patches.Circle((0.1 + (i * 0.8 / (num_states-1)), 0), 0.02, fill=True, color='blue')
            ax.add_patch(circle)
            
            info = f"State {i}\n"
            if 'papers' in state:
                info += f"Papers: {len(state['papers'])}\n"
            if 'summaries' in state:
                info += f"Summaries: {len(state['summaries'])}"
            
            ax.text(0.1 + (i * 0.8 / (num_states-1)), -0.1, info,
                   ha='center', va='top', fontsize=8)
        
        ax.set_xlim(0, 1)
        ax.set_ylim(-0.3, 0.3)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Execution Timeline')
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"timeline_{timestamp}.png"
        filepath = os.path.join(self.visualizations_dir, filename)
        plt.savefig(filepath, bbox_inches='tight', dpi=300)
        plt.close()
        
        return filepath
    
    def save_execution_log(self, state_history: List[Dict], query: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(self.visualizations_dir, f"execution_log_{timestamp}.json")
        
        clean_history = []
        for state in state_history:
            clean_state = {
                'query': state['query'],
                'papers_count': len(state.get('papers', [])),
                'summaries_count': len(state.get('summaries', [])),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            clean_history.append(clean_state)
        
        log_data = {
            'query': query,
            'timestamp': timestamp,
            'states': clean_history
        }
        
        with open(log_file, 'w') as f:
            json.dump(log_data, f, indent=2)
        
        return log_file 