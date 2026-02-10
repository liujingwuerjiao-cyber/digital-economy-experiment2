# 实验2：Python + 扣子 AI —— 算法偏见与统计歧视实验

本目录包含“实验2”的配套Python代码和数据生成脚本。

## 文件说明

1.  **`1_generate_user_behavior.py`**:
    *   **功能**: 读取实验一的 `cleaned_ecommerce_data.csv`，生成包含“历史偏见”的用户交互数据。
    *   **逻辑**: 模拟 200 位用户（100男/100女），其中女性用户对“美妆个护”交互权重高，男性用户对“电子产品”交互权重高。
    *   **输出**: `user_behavior.csv`。

2.  **`2_bias_analysis_model.py`**:
    *   **功能**: 
        1. 构建基于 SVD（矩阵分解）的协同过滤推荐系统。
        2. 对测试用户生成 Top-5 商品推荐。
        3. 计算公平性指标（平均推荐价格差异、不同性别的品类推荐分布）。
        4. 绘制可视化图表。
    *   **输出**: 
        *   `bias_price_diff.png` (价格差异图)
        *   `bias_category_dist.png` (品类分布图)
        *   `analysis_summary.txt` (数据摘要)

3.  **`3_coze_prompt_generator.py`**:
    *   **功能**: 读取分析结果，自动生成一段用于发送给 **扣子 AI (Coze)** 的 Prompt 提示词。
    *   **用途**: 辅助学生完成“AI 辅助报告撰写”环节。

## 运行步骤

### 步骤 1: 准备环境
需要安装 `scikit-learn` 和 `pandas`：
```bash
pip install pandas scikit-learn matplotlib
```

### 步骤 2: 生成带有偏见的用户行为数据
```bash
python 1_generate_user_behavior.py
```
成功运行后，目录下会生成 `user_behavior.csv`。

### 步骤 3: 训练模型并评估偏见
```bash
python 2_bias_analysis_model.py
```
程序将输出推荐系统的分析结果，并保存可视化图片。
**观察重点**:
- 比较终端输出中“电子产品”在男性和女性群体中的推荐占比。
- 查看生成的 `bias_category_dist.png` 图表，直观感受“统计性歧视”。

### 步骤 4: 获取 AI 报告提示词
```bash
python 3_coze_prompt_generator.py
```
复制终端输出的 Prompt（或查看 `coze_prompt.txt`），将其发送给扣子 AI，生成实验报告。

## 实验原理
本实验通过**协同过滤算法**演示了算法如何捕捉并放大历史数据中的相关性。即使算法本身没有设定“歧视女性”的规则，但由于训练数据（`user_behavior.csv`）中存在性别与品类的相关性，算法“学会”了这种模式，并将其应用到未来的推荐中，从而形成了**算法偏见**。
