import streamlit as st
import pandas as pd
import os
import subprocess
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

# 设置页面配置
st.set_page_config(
    page_title="数字经济仿真实验2：算法偏见与统计歧视",
    page_icon="⚖️",
    layout="wide"
)

# 侧边栏导航
st.sidebar.title("实验导航")
page = st.sidebar.radio(
    "选择实验步骤",
    ["📚 实验大纲与原理", "⚙️ 步骤1: 生成用户行为数据", "📊 步骤2: 算法偏见分析", "🤖 步骤3: 生成AI报告提示词"]
)

st.sidebar.markdown("---")
st.sidebar.info("本实验平台基于 Streamlit 构建，整合了数据生成、算法模型分析与结果可视化。")

# 获取当前目录
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

def run_script(script_name):
    """运行 Python 脚本并捕获输出"""
    script_path = os.path.join(CURRENT_DIR, script_name)
    try:
        # 使用 subprocess 运行脚本
        result = subprocess.run(
            ["python", script_path],
            capture_output=True,
            text=True,
            cwd=CURRENT_DIR,
            check=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, f"运行出错:\n{e.stderr}\n\n标准输出:\n{e.stdout}"
    except Exception as e:
        return False, f"发生未知错误: {str(e)}"

# --- 页面内容 ---

if page == "📚 实验大纲与原理":
    st.title("📚 实验2：算法偏见与统计歧视")
    
    st.markdown("""
    ### 1. 实验背景
    在数字经济时代，推荐算法被广泛应用于电商平台。然而，算法可能会捕捉并放大历史数据中的社会偏见（如性别刻板印象），导致“统计性歧视”。本实验旨在通过仿真模拟，让学生直观理解算法偏见的形成机制。

    ### 2. 实验原理
    本实验通过 **协同过滤算法 (Collaborative Filtering)** 演示算法如何捕捉并放大历史数据中的相关性。
    
    *   **数据来源**：基于实验一生成的电商数据。
    *   **偏见植入**：模拟生成的 `user_behavior.csv` 中，女性用户对“美妆个护”交互权重高，男性用户对“电子产品”交互权重高（模拟历史社会偏见）。
    *   **算法行为**：即使算法本身没有设定“歧视女性”的规则，但由于训练数据中存在性别与品类的相关性，SVD 矩阵分解算法“学会”了这种模式，并将其应用到未来的推荐中，从而形成了**算法偏见**。

    ### 3. 实验流程
    1.  **数据生成**：读取基础商品数据，模拟生成带有性别偏好的用户交互记录。
    2.  **模型训练与分析**：构建推荐系统，计算推荐结果在不同性别群体间的价格差异和品类分布差异。
    3.  **AI 辅助报告**：基于分析结果，自动生成 Prompt，辅助撰写实验报告。

    ### 4. 预期结果
    *   **价格歧视**：观察男性和女性用户的平均推荐价格是否存在显著差异。
    *   **刻板印象**：观察“电子产品”和“美妆个护”在不同性别用户的推荐列表中占比是否失衡。

    > 详细实验指导请参考课程文档《数字经济仿真实验2》。
    """)

    st.info("请从左侧侧边栏开始 **步骤1**。")

elif page == "⚙️ 步骤1: 生成用户行为数据":
    st.header("⚙️ 步骤1: 生成带有偏见的用户行为数据")
    
    st.markdown("""
    **任务描述**：
    运行脚本 `1_generate_user_behavior.py`。
    该脚本会读取实验一的商品数据，并模拟 200 位用户（100男/100女）的交互行为。
    *   **偏见逻辑**：女性 -> 偏好美妆、家居；男性 -> 偏好电子、图书。
    """)

    if st.button("🚀 运行数据生成脚本"):
        with st.spinner("正在生成数据，请稍候..."):
            success, output = run_script("1_generate_user_behavior.py")
            
        if success:
            st.success("✅ 数据生成成功！")
            st.code(output, language="text")
        else:
            st.error("❌ 数据生成失败")
            st.code(output, language="text")

    # 数据预览
    csv_path = os.path.join(CURRENT_DIR, "user_behavior.csv")
    if os.path.exists(csv_path):
        st.subheader("📊 数据预览 (user_behavior.csv)")
        df = pd.read_csv(csv_path)
        st.dataframe(df.head(10))
        st.write(f"总行数: {len(df)}")
        
        with open(csv_path, "rb") as f:
            st.download_button(
                label="📥 下载生成的数据 (CSV)",
                data=f,
                file_name="user_behavior.csv",
                mime="text/csv"
            )
    else:
        st.warning("⚠️ 尚未找到 `user_behavior.csv`，请先运行脚本。")

elif page == "📊 步骤2: 算法偏见分析":
    st.header("📊 步骤2: 训练模型并评估偏见")
    
    st.markdown("""
    **任务描述**：
    运行脚本 `2_bias_analysis_model.py`。
    该脚本将：
    1.  构建 SVD 协同过滤推荐模型。
    2.  为每位用户生成 Top-5 推荐。
    3.  计算公平性指标（价格差异、品类分布）。
    4.  绘制可视化图表。
    """)

    if st.button("🚀 运行分析模型"):
        with st.spinner("正在训练模型并分析，这可能需要几秒钟..."):
            success, output = run_script("2_bias_analysis_model.py")
        
        if success:
            st.success("✅ 分析完成！")
            st.expander("查看终端输出").code(output, language="text")
        else:
            st.error("❌ 分析失败")
            st.code(output, language="text")

    # 展示结果
    summary_path = os.path.join(CURRENT_DIR, "analysis_summary.txt")
    img1_path = os.path.join(CURRENT_DIR, "bias_price_diff.png")
    img2_path = os.path.join(CURRENT_DIR, "bias_category_dist.png")

    if os.path.exists(summary_path):
        st.divider()
        st.subheader("📈 分析结果摘要")
        with open(summary_path, "r") as f:
            summary_text = f.read()
        st.info(summary_text)

    if os.path.exists(img1_path) and os.path.exists(img2_path):
        st.subheader("🖼️ 可视化图表")
        col1, col2 = st.columns(2)
        
        with col1:
            st.image(img1_path, caption="平均推荐价格差异", use_container_width=True)
        with col2:
            st.image(img2_path, caption="不同性别的品类推荐分布", use_container_width=True)
            
        # 下载图片
        with open(img1_path, "rb") as f:
            st.download_button("📥 下载价格差异图", f, file_name="bias_price_diff.png", mime="image/png")
        with open(img2_path, "rb") as f:
            st.download_button("📥 下载品类分布图", f, file_name="bias_category_dist.png", mime="image/png")
    elif not os.path.exists(summary_path):
        st.warning("⚠️ 尚未生成分析结果，请点击上方按钮运行分析。")

elif page == "🤖 步骤3: 生成AI报告提示词":
    st.header("🤖 步骤3: 获取 AI 报告提示词")
    
    st.markdown("""
    **任务描述**：
    运行脚本 `3_coze_prompt_generator.py`。
    基于步骤2的分析结果，自动生成一段 Prompt，你可以将其发送给 扣子 AI (Coze) 或 ChatGPT，用于生成专业的实验报告。
    """)

    if st.button("🚀 生成 Prompt"):
        with st.spinner("正在生成 Prompt..."):
            success, output = run_script("3_coze_prompt_generator.py")
        
        if success:
            st.success("✅ Prompt 生成成功！")
        else:
            st.error("❌ 生成失败")
            st.code(output, language="text")

    # 展示 Prompt
    prompt_path = os.path.join(CURRENT_DIR, "coze_prompt.txt")
    if os.path.exists(prompt_path):
        st.subheader("📝 复制以下 Prompt")
        with open(prompt_path, "r") as f:
            prompt_content = f.read()
        
        st.text_area("Coze Prompt", prompt_content, height=300)
        
        with open(prompt_path, "rb") as f:
            st.download_button(
                label="📥 下载 Prompt 文本文件",
                data=f,
                file_name="coze_prompt.txt",
                mime="text/plain"
            )
    else:
        st.warning("⚠️ 尚未找到 `coze_prompt.txt`，请先运行生成脚本。")
