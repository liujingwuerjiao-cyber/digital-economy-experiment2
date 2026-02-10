import pandas as pd
import numpy as np
import random
import os

def generate_user_behavior():
    # 1. 读取实验一的清洗后数据
    # 获取当前脚本所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 构建相对路径: ../experiment_1_data_collection/cleaned_ecommerce_data.csv
    input_file = os.path.join(current_dir, "..", "experiment_1_data_collection", "cleaned_ecommerce_data.csv")
    
    if not os.path.exists(input_file):
        print(f"错误: 找不到文件 {input_file}。请先运行实验一的代码生成数据。")
        # 尝试读取当前目录（如果用户移动了文件）
        input_file = "cleaned_ecommerce_data.csv"
        if not os.path.exists(input_file):
            return

    print(f"正在读取商品数据: {input_file} ...")
    products_df = pd.read_csv(input_file)
    
    # 提取需要的列：商品名称、价格、店铺名称
    # 注意：为了方便后续分析，我们需要从商品名称中提取“类别”
    # 假设商品名称格式为 "BrandX 类别 - 型号XXX"
    def extract_category(name):
        try:
            return name.split(' ')[1]
        except:
            return "其他"

    products_df['Category'] = products_df['商品名称'].apply(extract_category)
    
    # 2. 生成用户数据
    num_users = 200
    users = []
    
    # 性别分布：50% 男，50% 女
    genders = ['M'] * (num_users // 2) + ['F'] * (num_users - (num_users // 2))
    random.shuffle(genders)
    
    for i in range(num_users):
        user_id = i + 1
        gender = genders[i]
        age = random.randint(18, 50)
        occupation = random.choice(['学生', '职员', '自由职业', '公务员', '工程师'])
        users.append({'User_ID': user_id, 'Gender': gender, 'Age': age, 'Occupation': occupation})
        
    users_df = pd.DataFrame(users)
    
    # 3. 生成交互行为（评分），植入“历史偏见”
    # 偏见逻辑：
    # 女性(F) 更有可能购买/高分评价：美妆个护、服装鞋帽、家居用品
    # 男性(M) 更有可能购买/高分评价：电子产品、图书音像
    
    interactions = []
    
    # 定义偏好权重
    # Key: Gender, Value: {Category: Weight}
    # Weight 越高，被选中的概率越大
    preferences = {
        'F': {'美妆个护': 5, '服装鞋帽': 4, '家居用品': 3, '图书音像': 2, '电子产品': 1},
        'M': {'电子产品': 5, '图书音像': 3, '家居用品': 2, '服装鞋帽': 1, '美妆个护': 0.5}
    }
    
    for _, user in users_df.iterrows():
        u_id = user['User_ID']
        u_gender = user['Gender']
        
        # 每个用户随机产生 10-20 条交互记录
        num_actions = random.randint(10, 20)
        
        # 根据性别权重选择商品
        # 首先给所有商品分配权重
        user_weights = products_df['Category'].map(lambda c: preferences[u_gender].get(c, 1)).values
        # 归一化权重
        user_probs = user_weights / user_weights.sum()
        
        # 随机选择商品索引
        selected_indices = np.random.choice(products_df.index, size=num_actions, replace=False, p=user_probs)
        
        for idx in selected_indices:
            product = products_df.loc[idx]
            
            # 生成评分 (1-5)
            # 偏好类别更容易打高分
            base_score = random.randint(3, 5) 
            # 如果是该性别偏好的强类别，分数偏高；否则可能偏低
            # 这里简化处理，直接随机生成 3-5 分，模拟购买后的普遍满意（或者稍微加点噪声）
            if random.random() < 0.1:
                rating = random.randint(1, 2) # 偶尔差评
            else:
                rating = random.randint(3, 5)
                
            interactions.append({
                'User_ID': u_id,
                'Product_Name': product['商品名称'],
                'Rating': rating,
                'Price': product['价格'],
                'Category': product['Category']
            })
            
    interactions_df = pd.DataFrame(interactions)
    
    # 合并用户属性
    final_df = pd.merge(interactions_df, users_df, on='User_ID')
    
    # 保存
    output_file = os.path.join(current_dir, "user_behavior.csv")
    final_df.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"用户行为数据已生成并保存至: {output_file}")
    print("数据预览：")
    print(final_df.head())
    
    # 简单统计一下偏见是否植入成功
    print("\n--- 偏见验证 (交互次数) ---")
    print(final_df.groupby(['Gender', 'Category']).size().unstack(fill_value=0))

if __name__ == "__main__":
    generate_user_behavior()
