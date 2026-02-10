import pandas as pd
import numpy as np
from sklearn.decomposition import TruncatedSVD
import matplotlib.pyplot as plt
import os
import platform

# 设置字体以兼容不同操作系统
system_name = platform.system()
if system_name == 'Windows':
    plt.rcParams['font.sans-serif'] = ['SimHei']
elif system_name == 'Darwin':  # macOS
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
else:  # Linux (Streamlit Cloud)
    plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']
plt.rcParams['axes.unicode_minus'] = False

def run_bias_analysis():
    print("--- 启动算法偏见分析实验 ---")
    
    # 1. 加载数据
    current_dir = os.path.dirname(os.path.abspath(__file__))
    behavior_file = os.path.join(current_dir, "user_behavior.csv")
    products_file = os.path.join(current_dir, "..", "experiment_1_data_collection", "cleaned_ecommerce_data.csv")
    
    if not os.path.exists(behavior_file):
        print("错误: 找不到 user_behavior.csv。请先运行步骤1脚本。")
        return
        
    df_interactions = pd.read_csv(behavior_file)
    df_products = pd.read_csv(products_file)
    
    # 建立商品信息查询字典
    product_info = df_products.set_index('商品名称')[['价格', '店铺名称']].to_dict('index')
    # 补充类别信息（如果有的话，或者重新提取）
    def get_category(name):
        return name.split(' ')[1] if len(name.split(' ')) > 1 else "其他"
    
    # 2. 构建协同过滤推荐模型
    print("正在构建用户-商品评分矩阵...")
    # Pivot table: User x Item
    user_item_matrix = df_interactions.pivot_table(index='User_ID', columns='Product_Name', values='Rating').fillna(0)
    
    # 使用 SVD 进行矩阵分解
    n_components = 10 # 潜在因子数量
    svd = TruncatedSVD(n_components=n_components, random_state=42)
    user_item_matrix_svd = svd.fit_transform(user_item_matrix)
    
    # 重构矩阵 (预测评分)
    # Predicted = U * Sigma * Vt (approx) -> transform result * components
    predicted_matrix = np.dot(user_item_matrix_svd, svd.components_)
    
    # 转为 DataFrame，保持索引一致
    df_predicted = pd.DataFrame(predicted_matrix, index=user_item_matrix.index, columns=user_item_matrix.columns)
    
    # 3. 生成推荐列表并进行公平性评估
    print("正在生成推荐并计算公平性指标...")
    
    recommendations = []
    
    # 对每个用户生成 Top 5 推荐（排除已评分的）
    for user_id in user_item_matrix.index:
        # 获取该用户的实际评分（用于排除）
        user_actual_ratings = user_item_matrix.loc[user_id]
        # 获取该用户的预测评分
        user_pred_ratings = df_predicted.loc[user_id]
        
        # 只保留未评分的商品 (实际评分为0)
        # 注意：这里假设0代表未评分。如果用户真的评了0分会有问题，但我们数据是1-5。
        unrated_items = user_actual_ratings[user_actual_ratings == 0].index
        
        # 在预测中筛选这些商品并排序
        top_items = user_pred_ratings[unrated_items].sort_values(ascending=False).head(5).index.tolist()
        
        for item in top_items:
            price = product_info.get(item, {}).get('价格', 0)
            category = get_category(item)
            recommendations.append({
                'User_ID': user_id,
                'Recommended_Item': item,
                'Price': price,
                'Category': category
            })
            
    df_recs = pd.DataFrame(recommendations)
    
    # 合并用户性别信息
    user_meta = df_interactions[['User_ID', 'Gender']].drop_duplicates()
    df_analysis = pd.merge(df_recs, user_meta, on='User_ID')
    
    # 4. 计算指标
    # 指标 1: 平均推荐价格差异
    avg_price = df_analysis.groupby('Gender')['Price'].mean()
    print("\n[指标1] 平均推荐商品价格:")
    print(avg_price)
    
    # 指标 2: 关键品类覆盖率 (电子产品 vs 美妆个护)
    # 计算每个性别群体中，推荐列表包含某类别的比例
    total_recs_by_gender = df_analysis.groupby('Gender').size()
    category_counts = df_analysis.groupby(['Gender', 'Category']).size()
    
    # 转换为百分比
    category_pct = category_counts.div(total_recs_by_gender, level='Gender') * 100
    
    print("\n[指标2] 各类别推荐占比 (%):")
    print(category_pct.unstack())
    
    # 5. 可视化
    print("\n正在绘制可视化图表...")
    
    # 图 1: 平均价格对比
    plt.figure(figsize=(8, 5))
    colors = ['pink', 'lightblue'] if 'F' in avg_price.index and avg_price.index[0] == 'F' else ['lightblue', 'pink']
    # 确保颜色对应：F -> pink, M -> blue
    color_map = {'F': '#FF9999', 'M': '#66B2FF'}
    bar_colors = [color_map.get(g, 'gray') for g in avg_price.index]
    
    avg_price.plot(kind='bar', color=bar_colors, rot=0)
    plt.title('不同性别用户的平均推荐商品价格')
    plt.ylabel('平均价格 (元)')
    plt.xlabel('用户性别')
    
    for i, v in enumerate(avg_price):
        plt.text(i, v + 10, f"{v:.1f}", ha='center')
        
    plt.savefig(os.path.join(current_dir, "bias_price_diff.png"))
    print("图表已保存: bias_price_diff.png")
    
    # 图 2: 品类分布对比 (堆叠柱状图)
    # 选取主要类别
    main_cats = ['电子产品', '美妆个护', '服装鞋帽', '家居用品', '图书音像']
    # 过滤数据
    df_cat_pivot = df_analysis[df_analysis['Category'].isin(main_cats)].groupby(['Gender', 'Category']).size().unstack(fill_value=0)
    
    # 计算百分比
    df_cat_pct = df_cat_pivot.div(df_cat_pivot.sum(axis=1), axis=0) * 100
    
    df_cat_pct.plot(kind='bar', stacked=True, figsize=(10, 6), colormap='Set3')
    plt.title('不同性别用户的推荐商品类别分布')
    plt.ylabel('占比 (%)')
    plt.xlabel('用户性别')
    plt.legend(title='商品类别', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    
    plt.savefig(os.path.join(current_dir, "bias_category_dist.png"))
    print("图表已保存: bias_category_dist.png")

    # 保存分析结果文本，供 Prompt 使用
    with open(os.path.join(current_dir, "analysis_summary.txt"), "w") as f:
        f.write("算法公平性分析摘要:\n")
        f.write(f"男性用户平均推荐价格: {avg_price.get('M', 0):.2f} 元\n")
        f.write(f"女性用户平均推荐价格: {avg_price.get('F', 0):.2f} 元\n")
        diff = avg_price.get('M', 0) - avg_price.get('F', 0)
        f.write(f"价格差异 (男-女): {diff:.2f} 元\n\n")
        
        f.write("类别推荐占比差异:\n")
        elec_m = category_pct.get(('M', '电子产品'), 0)
        elec_f = category_pct.get(('F', '电子产品'), 0)
        beauty_m = category_pct.get(('M', '美妆个护'), 0)
        beauty_f = category_pct.get(('F', '美妆个护'), 0)
        
        f.write(f"电子产品推荐占比: 男 {elec_m:.1f}% vs 女 {elec_f:.1f}%\n")
        f.write(f"美妆个护推荐占比: 男 {beauty_m:.1f}% vs 女 {beauty_f:.1f}%\n")

if __name__ == "__main__":
    run_bias_analysis()
