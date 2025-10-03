import time

import akshare as ak
import pandas as pd



# 配置
INPUT_FILE = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_雪球格式.csv"
OUTPUT_FILE = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_完整估值.csv"
TOKEN = "e67dd5ce73ac7ec3dd7692040ded09399c9d043f"
METRICS = ['股息率(TTM)', '市盈率(TTM)', '市盈率（静）', '市盈率（动）', '市净率']

# 读取数据
df = pd.read_csv(INPUT_FILE)

# 添加新列
for metric in METRICS:
    df[f'A股{metric}'] = None
    df[f'H股{metric}'] = None

# 获取估值数据
for i, row in df.iterrows():
    print((f"进度:{i + 1} / {len(df)} - {row['公司名称']}"))

    # A股
    try:
        a_data = ak.stock_individual_spot_xq(symbol=row['A股代码_雪球'], token=TOKEN)
        for metric in METRICS:
            field_name = '股息率(TTM)' if metric == '股息率(TTM)' else \
                '市盈率(TTM)' if metric == '市盈率(TTM)' else \
                    '市盈率(静)' if metric == '市盈率（静）' else \
                        '市盈率(动)' if metric == '市盈率（动）' else '市净率'

            df.at[i, f'A股{metric}'] = a_data[field_name].iloc[0] if field_name in a_data.columns else None
    except:
        pass

    time.sleep(0.5)

    # H股
    try:
        h_data = ak.stock_individual_spot_xq(symbol=row['H股代码_雪球'], token=TOKEN)
        for metric in METRICS:
            field_name = '股息率(TTM)' if metric == '股息率(TTM)' else \
                '市盈率(TTM)' if metric == '市盈率(TTM)' else \
                    '市盈率(静)' if metric == '市盈率（静）' else \
                        '市盈率(动)' if metric == '市盈率（动）' else '市净率'

            df.at[i, f'H股{metric}'] = h_data[field_name].iloc[0] if field_name in h_data.columns else None
    except:
        pass

    time.sleep(0.5)

# 保存结果
df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
print("✅ 估值数据已保存至：", OUTPUT_FILE)