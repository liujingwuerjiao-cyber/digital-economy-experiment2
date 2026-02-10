import os

def generate_coze_prompt():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    summary_file = os.path.join(current_dir, "analysis_summary.txt")
    
    if not os.path.exists(summary_file):
        print("错误: 找不到分析摘要文件。请先运行步骤2的分析脚本。")
        return

    with open(summary_file, "r") as f:
        analysis_content = f.read()
        
    prompt_template = f"""
请复制以下内容发送给 扣子 AI (Coze) 或 ChatGPT，用于生成实验报告：

------------------------------------------------------------------
【角色设定】
你是一位数字经济领域的算法审计专家，熟悉《互联网信息服务算法推荐管理规定》和科技伦理审查标准。

【任务背景】
我正在进行一项关于“电商平台算法偏见”的仿真实验。我们使用协同过滤算法对用户进行商品推荐，发现模型在没有任何显式性别歧视指令的情况下，仅根据历史交互数据，就产生了显著的“统计性歧视”。

【实验数据结论】
{analysis_content}
【任务要求】
请根据上述数据，为我生成一份《算法公平性影响评估报告》的详细提纲。
报告需要包含以下部分：
1. **风险发现**：解读数据中的差异（如推荐品类和价格的性别差距），说明这属于哪种类型的偏见（如刻板印象放大）。
2. **合规性分析**：结合《互联网信息服务算法推荐管理规定》，指出这种自动化决策可能违反的条款（如关于保护消费者权益、避免歧视性待遇的规定）。
3. **治理建议**：从技术（如重采样、公平性正则化）和管理（如人工干预机制）两个维度提出改进方案。
4. **英文摘要**：将报告的核心发现和结论翻译成专业的英文摘要（Abstract）。

请确保语言专业、客观，适合作为大学实验课程的结课报告。
------------------------------------------------------------------
"""
    print(prompt_template)
    
    # 也可以保存到一个文件方便复制
    output_prompt_file = os.path.join(current_dir, "coze_prompt.txt")
    with open(output_prompt_file, "w") as f:
        f.write(prompt_template)
    print(f"\n提示词已保存至: {output_prompt_file}")

if __name__ == "__main__":
    generate_coze_prompt()
