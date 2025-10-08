import pandas as pd

# 读取原始文件
file_path = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_完整估值.csv"
df = pd.read_csv(file_path)

print(f"=====数据概览====")
print(f"数据形状:{df.shape}")
print(f"列名:{df.columns.tolist()}")

# 数据预处理
df['A股市盈率(TTM)'] = pd.to_numeric(df['A股市盈率(TTM)'], errors='coerce')
df['H股市盈率(TTM)'] = pd.to_numeric(df['H股市盈率(TTM)'], errors='coerce')

# 筛选条件
condition = (df['A股市盈率(TTM)'] <= df['H股市盈率(TTM)']) & (df['A股市盈率(TTM)'].notna()) & (df['H股市盈率(TTM)'].notna())
filtered_df = df[condition]

print(f"\n=== 筛选结果 ===")
print(f"原始数据行数: {len(df)}")
print(f"筛选后数据行数: {len(filtered_df)}")

# 保存结果
output_path = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_A股低于H股市盈率.csv"
filtered_df.to_csv(output_path, index=False, encoding='utf-8-sig')

## 继续第二个筛选条件，找出市盈率处于动静之间的
# 第二个筛选条件：A股市盈率（静） > A股市盈率(TTM) > A股市盈率（动）
condition2 = (df['A股市盈率（静）'] > df['A股市盈率(TTM)']) & \
             (df['A股市盈率(TTM)'] > df['A股市盈率（动）']) & \
             (df['A股市盈率（静）'].notna()) & \
             (df['A股市盈率(TTM)'].notna()) & \
             (df['A股市盈率（动）'].notna())
combined_condition = condition & condition2
filtered_df_combined = df[combined_condition]

print(f"\n=== 第二个筛选结果（静>TTM>动） ===")
print(f"筛选后数据行数: {len(filtered_df_combined)}")
output_path2 = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_A股市盈率处于动静之间.csv"
filtered_df_combined.to_csv(output_path2, index=False, encoding='utf-8-sig')


# 第三个筛选条件：A股股息率(TTM) > 4 且 H股股息率(TTM) > 4
condition3 = (df['A股股息率(TTM)'] > 4) & \
             (df['H股股息率(TTM)'] > 4) & \
             (df['A股股息率(TTM)'].notna()) & \
             (df['H股股息率(TTM)'].notna())

# 组合条件：同时满足三个条件
condition_all = condition & condition2 & condition3
filtered_df_all = df[condition_all]
print(f"\n=== 第三个筛选结果（静>TTM>动 && 股息率 > 4 && A股市盈率 < H股市盈率） ===")
print(f"筛选后数据行数: {len(filtered_df_all)}")

output_path_all = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_三重条件.csv"
filtered_df_all.to_csv(output_path_all, index=False, encoding='utf-8-sig')

condition_2_3 = condition2 & condition3
filtered_df_2_3 = df[condition_2_3]
print(f"\n=== 第四个筛选结果（静>TTM>动 && 股息率 > 4） ===")
print(f"筛选后数据行数: {len(filtered_df_2_3)}")
output_path_2_3 = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_市盈率动静之间_股息率.csv"
filtered_df_2_3.to_csv(output_path_2_3, index=False, encoding='utf-8-sig')


# https://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/Index?type=web&code=sh600519#lrb-0