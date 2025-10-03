import re

import akshare as ak
import pandas as pd
import time


# 参考资料： https://akshare.akfamily.xyz/data/stock/stock.html#id58
def get_strict_ah_companies():
    # 获取所有A + H股公司，包含对应的上市日期
    print("正在从腾讯财经网获取A+H股公司列表（仅包含双地同时上市且正常交易的公司）...")

    try:
        # 获取AH股溢价指数成分股
        ah_df = ak.stock_zh_ah_spot()
    except Exception as e:
        raise Exception(f"获取AH股溢价指数成分股失败: {e}")

    if ah_df.empty:
        print("返回数据为空，请检查网络")
        return None

    print(f"✅ 成功获取 {len(ah_df)} 家 A+H 股公司")

    print(f"获取A股所有的名称和股票代码")
    try:
        # 获取A股所有的名称和股票代码
        a_all_df = ak.stock_info_a_code_name()
        # 需要针对name做格式处理
        # 复制DataFrame 避免修改原数据
        # df_clean = a_all_df.copy()
        #
        # #清理name列：去掉前后和中间所有加空格
        # df_clean['name_clean'] = df_clean['name'].str.strip().str.replace(r'\s+', '', regex=True)
        # a_all_df_dict = df_clean.set_index('name_clean')['code'].to_dict()
        a_all_df_dict = a_all_df.set_index('name')['code'].to_dict()
    except Exception as e:
        raise Exception(f"获取A股名称和代码失败: {e}")

    result = []

    count = 0
    for _, row in ah_df.iterrows():
        name = row['名称']
        h_code = row['代码']
        a_code = a_all_df_dict.get(name, None)
        if a_code is None:
            print(f"⚠️ 未找到对应的A股代码，跳过: {name} ({h_code})")
            count += 1

        result.append({
            '公司名称': name,
            'A股股票代码': a_code,
            'H股股票代码': h_code
        })

        time.sleep(0.1)  # 避免请求过快

    print(f"未找到对应A股代码的公司数量:{count}")
    df = pd.DataFrame(result)
    df.sort_values('公司名称', inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


"""
  获取A股和H股公司对应的市盈率，为A股和H股代码添加正确的前缀（适用于雪球接口）找出A股市盈率低于H股市盈率的公司
"""


def process_ah_stocks(file_path):
    # 1. 读取csv文件
    try:
        df = pd.read_csv(file_path, encoding="utf-8-sig")
        print(f"成功读取文件，共{len(df)}行")
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(file_path, encoding="gbk")
            print(f"使用GBK编码成功读取文件，共{len(df)}行")
        except Exception as e:
            raise Exception(f"读取文件失败: {e}")

    # 检查必要的列是否存在
    required_columns = ['公司名称', 'A股股票代码', 'H股股票代码']
    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        print(f"缺少必要的列: {missing_columns}")
        print(f"现有列: {list(df.columns)}")
        return None

    # 显示原始数据信息
    print(f"\n原始数据预览:")
    print(f"总行数: {len(df)}")
    print(f"公司名称非空: {df['公司名称'].notna().sum()}")
    print(f"A股股票代码非空: {df['A股股票代码'].notna().sum()}")
    print(f"H股股票代码非空: {df['H股股票代码'].notna().sum()}")

    # 过滤三个字段都不为空的行
    mask = (df['公司名称'].notna()) & (df['A股股票代码'].notna()) & (df['H股股票代码'].notna())
    filtered_df = df[mask].copy()

    print(f"\n三个字段都不为空的有效行数: {len(filtered_df)}")

    # 应用处理函数
    print("\n正在处理股票代码...")
    filtered_df['A股代码_雪球'] = filtered_df['A股股票代码'].apply(add_s_share_prefix)
    filtered_df['H股代码_雪球'] = filtered_df['H股股票代码'].apply(add_h_share_prefix)

    # 生成配对代码（用于价差交易等策略）
    filtered_df['配对代码'] = filtered_df['公司名称'] + '(' + filtered_df['A股代码_雪球'] + '-' + filtered_df[
        'H股代码_雪球'] + ')'

    # 显示处理结果
    print(f"\n处理后数据预览:")
    preview_columns = ['公司名称', 'A股股票代码', 'A股代码_雪球', 'H股股票代码', 'H股代码_雪球']
    print(filtered_df[preview_columns].head(10))

    return filtered_df


def save_processed_data_to_new_file(df, original_file_path=None, output_file_name=None):
    """
    将处理后的数据写入到新的csv文件
    """

    if df is None or len(df) == 0:
        print("没有数据可保存")
        return

    # 确实输出文件路径
    if output_file_name is None:
        if original_file_path:
            output_file_name = original_file_path.replace('.csv', '_Processed.csv')
        else:
            output_file_name = 'D:\\量化\\Processed_AH_Stocks.csv'

    try:
        # 选择要保存的列（只包含需要的列）
        save_columns = [
            '公司名称',
            'A股股票代码',
            'H股股票代码',
            'A股代码_雪球',
            'H股代码_雪球',
            '配对代码'
        ]

        # 只保存存在的列
        available_columns = [col for col in save_columns if col in df.columns]

        # 创建新的DataFrame 只包含需要的列
        output_df = df[available_columns].copy()

        output_df.to_csv(output_file_name, index=False, encoding='utf-8-sig')
        print(f"\n✅ 处理后的数据已成功写入新文件")

    except Exception as e:
        raise Exception(f"保存文件失败: {e}")






"""
  为A股股票编码添加前缀（雪球格式）
"""


def add_s_share_prefix(stock_code):
    if pd.isna(stock_code):
        return None

    # 转换为字符串并清理
    stock_code = str(stock_code).strip()

    # 移除可能已经存在的前缀和空格
    code_str = str(stock_code).strip()

    # 移除可能已经存在的前缀和空格
    code_str = re.sub(r'^(SH|SZ|sh|sz|\s+)+', '', code_str)

    # 处理浮点数情况
    if '.' in code_str:
        code_str = code_str.split('.')[0]

    # 补零到6位
    code_str = code_str.zfill(6)

    # 根据代码规则添加前缀（雪球格式）
    if code_str.startswith(('600', '601', '603', '605', '688', '689')):
        return f"SH{code_str}"  # 上海证券交易所
    elif code_str.startswith(('000', '001', '002', '003', '300')):
        return f"SZ{code_str}"  # 深圳证券交易所
    else:
        print(f"未知A股代码格式: {code_str}")
        return f"UNKNOWN{code_str}"


"""
    为H股股票编码添加前缀（雪球格式）
"""


def add_h_share_prefix(stock_code):
    if pd.isna(stock_code):
        return None

    # 转换为字符串并清理
    code_str = str(stock_code).strip()

    # 移除可能已经存在的前缀
    code_str = re.sub(r'^(HK|hk|0)+', '', code_str)

    # 处理浮点数情况
    if '.' in code_str:
        code_str = code_str.split('.')[0]

    # 港股代码通常是5位数字，补零到5位
    code_str = code_str.zfill(5)

    # 港股前缀规则（雪球格式）
    return f"HK{code_str}"


# 执行
if __name__ == "__main__":
    # import akshare as ak
    # print(ak.__version__)

    # 1. 获取所有A股和H股公司列表
    targetPath = "/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List.csv"
    try:
        df = get_strict_ah_companies()
        if df is not None:
            print(f"\n✅ 最终获取：{len(df)} 家 A+H 股公司")
            print(df.head(10))

            # 显示基本信息
            print(f"\n📊 数据概览:")
            print(f"总记录数: {len(df)}")

            # 保存为 CSV
            df.to_csv(targetPath, index=False, encoding="utf-8-sig")
            print(f"✅ 数据已保存至：A_H_Strict_List.csv")
        else:
            print(f"❌ 未获取到数据")

    except Exception as e:
        print(f"❌ 执行失败：{e}")

    # 2. 查询A股和H股公司对应的市盈率，找出A股市盈率低于H股的公司
    process_df = process_ah_stocks(targetPath)

    if process_df is not None:
        #保存到新的csv文件中
        output_csv_path = save_processed_data_to_new_file(
            df=process_df,
            original_file_path=targetPath,
            output_file_name="/Users/xumingyang/Desktop/tradeStrategy/A_H_Strict_List_雪球格式.csv"
        )
        print(f"\n✅ 处理后的数据已保存至: {output_csv_path}")