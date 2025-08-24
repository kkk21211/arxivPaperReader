import os
import sys
from workflow import create_workflow

def main():
    # 从环境变量读取参数
    query = os.getenv('QUERY')
    max_results = int(os.getenv('MAX_RESULTS', 1))
    days_back = int(os.getenv('DAYS_BACK', 30))
    
    # 检查必要参数
    if not query:
        print("错误：缺少搜索查询参数")
        sys.exit(1)
    
    # 更新配置
    import config
    config.MAX_RESULTS = max_results
    config.DAYS_BACK = days_back
    config.QUERY = query
    
    # 创建工作流并执行
    workflow = create_workflow()
    
    initial_state = {
        "query": query,
        "papers": [],
        "summaries": [],
        "final_output": {},
        "state_history": []
    }
    
    final_state = workflow.invoke(initial_state)
    
    print("Workflow completed successfully!")
    print(f"Results saved to:")
    print(f"- Detailed summaries: {final_state['final_output']['detailed_file']}")
    print(f"- Concise summaries: {final_state['final_output']['concise_file']}")
    print(f"- Workflow visualization: {final_state['final_output']['workflow_graph']}")
    print(f"- Execution timeline: {final_state['final_output']['timeline_graph']}")
    print(f"- Execution log: {final_state['final_output']['execution_log']}")

if __name__ == "__main__":
    main()
