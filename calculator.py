import pandas as pd
import numpy as np

# 成本指标字段映射
METRIC_FIELDS = {
    '固定工资': ['固定工资'],
    '津贴补贴': ['津贴补贴'],
    '销售奖金': ['销售奖金'],
    '季度奖': ['季度奖'],
    '年终奖': ['年终奖'],
    '法定福利': ['法定福利'],
    '公司福利': ['公司福利'],
    '培训费用': ['培训费用'],
    '招聘费用': ['招聘费用'],
    '发展费用': ['发展费用'],
    '代理费': ['代理费'],
    '人工成本总额': ['固定工资', '津贴补贴', '销售奖金', '季度奖', '年终奖',
                   '法定福利', '公司福利', '培训费用', '招聘费用', '发展费用', '代理费']
}

def filter_by_person_types(df, person_types):
    """根据人员性质筛选"""
    if not person_types or len(person_types) == 0:
        return df
    return df[df['人员性质'].isin(person_types)]

def calculate_headcount(df, person_types=None):
    """计算人数"""
    filtered = df if person_types is None else filter_by_person_types(df, person_types)
    return filtered['工号'].nunique()

def calculate_metric_amount(df, metric, person_types=None):
    """计算指标金额"""
    filtered = df if person_types is None else filter_by_person_types(df, person_types)
    
    if metric == '人工成本总额':
        fields = METRIC_FIELDS[metric]
    else:
        fields = METRIC_FIELDS.get(metric, [metric])
    
    return int(filtered[fields].sum().sum())

def get_period_data(df, year, month=None, departments=None, person_types=None):
    """获取指定期间的数据"""
    filtered = df.copy()
    
    # 按年份筛选
    filtered = filtered[filtered['计算月份'].str.startswith(str(year))]
    
    # 按月份筛选（如果是当月模式）
    if month is not None:
        month_str = f"{year}-{str(month).zfill(2)}"
        filtered = filtered[filtered['计算月份'] == month_str]
    
    # 按部门筛选
    if departments and len(departments) > 0:
        filtered = filtered[filtered['分类'].isin(departments)]
    
    return filtered

def calculate_ytd_data(df, year, end_month, departments=None, person_types=None):
    """计算YTD数据（从年初到指定月份）"""
    filtered = df.copy()
    
    # 按年份和月份范围筛选
    filtered = filtered[
        (filtered['计算月份'].str.startswith(str(year))) &
        (filtered['计算月份'].str.split('-').str[1].astype(int) <= end_month)
    ]
    
    # 按部门筛选
    if departments and len(departments) > 0:
        filtered = filtered[filtered['分类'].isin(departments)]
    
    return filtered

def calculate_analysis_new(df, metric_item, metric_scope, comparison_type, 
                          year, month, departments, person_types, selected_metric='人工成本总额'):
    """
    新的分析计算逻辑
    
    参数:
    - metric_item: '人均' 或 '总额'
    - metric_scope: 'YTD' 或 '当月'
    - comparison_type: 'YOY' 或 'MOM' 或 None
    - year: 当前年份
    - month: 当前月份
    - departments: 部门列表
    - person_types: 人员性质列表
    - selected_metric: 选择的成本指标
    """
    results = []
    
    # 计算当前期数据
    if metric_scope == 'YTD':
        current_data = calculate_ytd_data(df, year, month, departments, person_types)
        # 对比数据
        if comparison_type == 'YOY':
            compare_data = calculate_ytd_data(df, year - 1, month, departments, person_types)
        elif comparison_type == 'MOM':
            if month == 1:
                # 1月的MOM对比去年12月
                compare_data = calculate_ytd_data(df, year - 1, 12, departments, person_types)
            else:
                compare_data = calculate_ytd_data(df, year, month - 1, departments, person_types)
        else:
            compare_data = None
    else:  # MTD
        current_data = get_period_data(df, year, month, departments, person_types)
        if comparison_type == 'YOY':
            compare_data = get_period_data(df, year - 1, month, departments, person_types)
        elif comparison_type == 'MOM':
            if month == 1:
                compare_data = get_period_data(df, year - 1, 12, departments, person_types)
            else:
                compare_data = get_period_data(df, year, month - 1, departments, person_types)
        else:
            compare_data = None
    
    # 按部门计算
    depts_to_calculate = departments if departments else current_data['分类'].unique().tolist()
    
    for dept in depts_to_calculate:
        dept_current = current_data[current_data['分类'] == dept] if dept != '全部' else current_data
        
        # 计算当前期
        if metric_item == '人均':
            current_headcount = calculate_headcount(dept_current, person_types)
            current_amount = calculate_metric_amount(dept_current, selected_metric, person_types)
            current_value = int(current_amount / current_headcount) if current_headcount > 0 else 0
        else:  # 总额
            current_value = calculate_metric_amount(dept_current, selected_metric, person_types)
        
        result = {
            'department': dept,
            'current_value': current_value,
            'metric_item': metric_item,
            'metric_scope': metric_scope,
            'comparison_type': comparison_type
        }
        
        # 计算对比数据
        if compare_data is not None and comparison_type:
            dept_compare = compare_data[compare_data['分类'] == dept] if dept != '全部' else compare_data
            
            if metric_item == '人均':
                compare_headcount = calculate_headcount(dept_compare, person_types)
                compare_amount = calculate_metric_amount(dept_compare, selected_metric, person_types)
                compare_value = int(compare_amount / compare_headcount) if compare_headcount > 0 else 0
            else:
                compare_value = calculate_metric_amount(dept_compare, selected_metric, person_types)
            
            # 计算差异
            diff_amount = current_value - compare_value
            diff_rate = (current_value / compare_value - 1) * 100 if compare_value > 0 else 0
            
            result['compare_value'] = compare_value
            result['diff_amount'] = diff_amount
            result['diff_rate'] = round(diff_rate, 2)
        else:
            result['compare_value'] = None
            result['diff_amount'] = None
            result['diff_rate'] = None
        
        results.append(result)
    
    return pd.DataFrame(results)

def calculate_headcount_trend_by_dept(df, departments, year, end_month, person_types=None):
    """计算各部门月度人数趋势（用于堆叠柱状图）"""
    filtered = df.copy()
    
    # 按部门筛选
    if departments and len(departments) > 0:
        filtered = filtered[filtered['分类'].isin(departments)]
    
    # 按期间筛选（从当年1月到指定月份）
    filtered = filtered[
        (filtered['计算月份'].str.startswith(str(year))) &
        (filtered['计算月份'].str.split('-').str[1].astype(int) <= end_month)
    ]
    
    # 计算每月各部门人数
    monthly_stats = []
    for month in sorted(filtered['计算月份'].unique()):
        month_data = filtered[filtered['计算月份'] == month]
        
        row = {'月份': month}  # 保持 2024-01 格式
        total = 0
        
        for dept in departments:
            dept_data = month_data[month_data['分类'] == dept]
            
            # 根据人员性质筛选计算人数
            if person_types:
                dept_data = dept_data[dept_data['人员性质'].isin(person_types)]
            
            headcount = dept_data['工号'].nunique()
            row[dept] = headcount
            total += headcount
        
        row['总人数'] = total
        monthly_stats.append(row)
    
    return pd.DataFrame(monthly_stats)

def get_available_years(df):
    """获取可用年份列表"""
    years = df['计算月份'].str.split('-').str[0].unique()
    return sorted(years.tolist())

def get_available_months(df, year):
    """获取指定年份的月份列表"""
    year_data = df[df['计算月份'].str.startswith(str(year))]
    months = year_data['计算月份'].str.split('-').str[1].unique()
    return sorted([int(m) for m in months])
