import pandas as pd
import numpy as np
from datetime import datetime
import random

# 部门配置
DEPARTMENTS = ['财务中心', '人力资源中心', '营销中心', '生产中心']
SUB_DEPARTMENTS = {
    '财务中心': ['会计核算部', '财务分析部', '资金管理部', '税务部'],
    '人力资源中心': ['招聘部', '薪酬绩效部', '培训发展部', '员工关系部'],
    '营销中心': ['销售一部', '销售二部', '市场部', '客服部'],
    '生产中心': ['生产车间A', '生产车间B', '质量管理部', '设备维护部']
}
PERSON_TYPES = ['正式员工', '劳务', '实习生']

def random_between(min_val, max_val):
    """生成指定范围内的随机整数"""
    return random.randint(int(min_val), int(max_val))

def get_salary_by_level(person_type, dept):
    """根据职级和部门生成薪资数据（整数）"""
    if person_type == '实习生':
        return {
            '固定工资': random_between(3000, 5000),
            '津贴补贴': random_between(200, 500),
            '销售奖金': 0,
            '季度奖': 0,
            '年终奖': 0
        }
    
    if person_type == '劳务':
        return {
            '固定工资': random_between(4000, 6000),
            '津贴补贴': random_between(300, 800),
            '销售奖金': random_between(2000, 8000) if dept == '营销中心' else 0,
            '季度奖': 0,
            '年终奖': 0
        }
    
    # 正式员工
    base_salary = {
        '营销中心': random_between(8000, 15000),
        '生产中心': random_between(5000, 9000),
        '财务中心': random_between(7000, 12000),
        '人力资源中心': random_between(6000, 11000)
    }.get(dept, random_between(6000, 10000))
    
    return {
        '固定工资': base_salary,
        '津贴补贴': random_between(500, 2000),
        '销售奖金': random_between(3000, 15000) if dept == '营销中心' else random_between(0, 2000),
        '季度奖': random_between(2000, 8000),
        '年终奖': random_between(10000, 50000)
    }

def get_monthly_headcount(month_str):
    """生成每月部门人数配置"""
    month = int(month_str.split('-')[1])
    year = int(month_str.split('-')[0])
    
    # 模拟人员增长趋势：2025年比2024年增长约10%
    base_factor = 1.1 if year == 2025 else 1.0
    growth_factor = base_factor * (1 + (month - 1) * 0.015)
    
    return {
        '财务中心': {
            '正式员工': int(25 * growth_factor),
            '劳务': 3,
            '实习生': 4 if month <= 6 or month >= 9 else 2
        },
        '人力资源中心': {
            '正式员工': int(18 * growth_factor),
            '劳务': 2,
            '实习生': 3 if month <= 6 or month >= 9 else 1
        },
        '营销中心': {
            '正式员工': int(45 * growth_factor),
            '劳务': int(8 * growth_factor),
            '实习生': 6 if month <= 6 or month >= 9 else 3
        },
        '生产中心': {
            '正式员工': int(80 * growth_factor),
            '劳务': int(25 * growth_factor),
            '实习生': 10 if month <= 6 or month >= 9 else 5
        }
    }

def generate_employee(month, emp_no, dept, person_type):
    """生成单条员工数据"""
    salary = get_salary_by_level(person_type, dept)
    sub_dept_list = SUB_DEPARTMENTS[dept]
    sub_dept = random.choice(sub_dept_list)
    
    # 福利和费用计算（整数）
    welfare_ratio = 0.4 if person_type == '正式员工' else 0.1 if person_type == '劳务' else 0
    company_welfare_ratio = 0.15 if person_type == '正式员工' else 0
    
    return {
        '计算月份': month,
        '工号': f'EMP{str(emp_no).zfill(5)}',
        '姓名': f'员工{emp_no}',
        '分类': dept,
        '二级部门': sub_dept,
        '三级部门': f'{sub_dept}-小组{random.randint(1, 3)}',
        '人员性质': person_type,
        '固定工资': salary['固定工资'],
        '津贴补贴': salary['津贴补贴'],
        '销售奖金': salary['销售奖金'],
        '季度奖': salary['季度奖'],
        '年终奖': salary['年终奖'],
        '法定福利': int((salary['固定工资'] + salary['津贴补贴']) * welfare_ratio),
        '公司福利': int((salary['固定工资'] + salary['津贴补贴']) * company_welfare_ratio),
        '培训费用': random_between(200, 1000) if person_type == '正式员工' else 0,
        '招聘费用': random_between(1000, 5000) if emp_no % 12 == 0 else 0,
        '发展费用': random_between(500, 3000) if person_type == '正式员工' and emp_no % 5 == 0 else 0,
        '代理费': random_between(500, 1500) if person_type == '劳务' else 0,
        '人头数': 1
    }

def generate_sample_data():
    """生成完整示例数据：2024年1-12月 + 2025年1-12月"""
    data = []
    emp_no = 1001
    
    # 生成2024年1-12月数据
    for month in range(1, 13):
        month_str = f'2024-{str(month).zfill(2)}'
        headcount = get_monthly_headcount(month_str)
        
        for dept in DEPARTMENTS:
            counts = headcount[dept]
            
            for _ in range(counts['正式员工']):
                data.append(generate_employee(month_str, emp_no, dept, '正式员工'))
                emp_no += 1
            for _ in range(counts['劳务']):
                data.append(generate_employee(month_str, emp_no, dept, '劳务'))
                emp_no += 1
            for _ in range(counts['实习生']):
                data.append(generate_employee(month_str, emp_no, dept, '实习生'))
                emp_no += 1
    
    # 生成2025年1-12月数据
    for month in range(1, 13):
        month_str = f'2025-{str(month).zfill(2)}'
        headcount = get_monthly_headcount(month_str)
        
        for dept in DEPARTMENTS:
            counts = headcount[dept]
            
            for _ in range(counts['正式员工']):
                data.append(generate_employee(month_str, emp_no, dept, '正式员工'))
                emp_no += 1
            for _ in range(counts['劳务']):
                data.append(generate_employee(month_str, emp_no, dept, '劳务'))
                emp_no += 1
            for _ in range(counts['实习生']):
                data.append(generate_employee(month_str, emp_no, dept, '实习生'))
                emp_no += 1
    
    return pd.DataFrame(data)

def export_sample_to_csv():
    """导出示例数据为CSV"""
    df = generate_sample_data()
    return df.to_csv(index=False, encoding='utf-8-sig')

def export_sample_to_excel():
    """导出示例数据为Excel"""
    df = generate_sample_data()
    return df.to_excel(index=False)

if __name__ == '__main__':
    df = generate_sample_data()
    print(f"生成数据量: {len(df)} 条")
    print(df.head())
