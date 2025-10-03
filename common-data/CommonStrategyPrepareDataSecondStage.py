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
        print(f"a_data的形状: {a_data.shape}")
        print(f"a_data的所有列:{list(a_data.columns)}")
        print(f"a_data内容:\n{a_data}")

        #将数据转换为字典格式，方便查找
        a_data_dict = dict(zip(a_data['item'], a_data['value']))
        print(f"转换后的字段: {a_data_dict}")
        for metric in METRICS:
            field_name = '股息率(TTM)' if metric == '股息率(TTM)' else \
                '市盈率(TTM)' if metric == '市盈率(TTM)' else \
                    '市盈率(静)' if metric == '市盈率（静）' else \
                        '市盈率(动)' if metric == '市盈率（动）' else '市净率'

            print(f"field_name:{field_name}")
            print(f"field_name 在 a_data.columns 中: {field_name in a_data.columns}")

            # 从字段中获取对应的值
            value = a_data_dict.get(field_name, None)

            df.at[i, f'A股{metric}'] = value
            print(f"赋值结果: df.at[{i}, 'A股{metric}'] = {df.at[i, f'A股{metric}']}")
    except Exception as e:
        print(f"执行报错")
        print(f"错误类型:{type(e).__name__}")
        import traceback
        traceback.print_exc()

        pass
    time.sleep(0.5)

    # H股
    try:
        # 特殊处理，雪球针对港股不需要加HK开头
        h_symbol = str(row['H股代码_雪球']).replace('HK', '')
        h_data = ak.stock_individual_spot_xq(symbol=h_symbol, token=TOKEN)

        h_data_dict = dict(zip(h_data['item'], h_data['value']))
        print(f"转换后的字典:{h_data_dict}")

        for metric in METRICS:
            field_name = '股息率(TTM)' if metric == '股息率(TTM)' else \
                '市盈率(TTM)' if metric == '市盈率(TTM)' else \
                    '市盈率(静)' if metric == '市盈率（静）' else \
                        '市盈率(动)' if metric == '市盈率（动）' else '市净率'

            value = h_data_dict.get(field_name, None)

            df.at[i, f'H股{metric}'] = value
    except Exception as e:
        print(f"执行报错")
        print(f"错误类型:{type(e).__name__}")
        import traceback

        traceback.print_exc()

    time.sleep(0.5)

# 保存结果
df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
print("✅ 估值数据已保存至：", OUTPUT_FILE)