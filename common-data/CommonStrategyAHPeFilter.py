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
