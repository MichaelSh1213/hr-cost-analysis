import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
from sample_data import generate_sample_data, export_sample_to_csv
from calculator import (
    calculate_analysis_new, 
    calculate_headcount_trend_by_dept, 
    get_available_years, 
    get_available_months,
    calculate_headcount,
    calculate_metric_amount
)

# 页面配置
st.set_page_config(
    page_title="人力资源成本分析系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 样式设置
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .positive {
        color: #52c41a;
        font-weight: bold;
    }
    .negative {
        color: #f5222d;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# 初始化session state
if 'data' not in st.session_state:
    st.session_state.data = generate_sample_data()
    st.session_state.data_loaded = True
if 'uploaded_data_preview' not in st.session_state:
    st.session_state.uploaded_data_preview = None
if 'upload_error' not in st.session_state:
    st.session_state.upload_error = None

# 侧边栏
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/combo-chart--v1.png", width=80)
    st.title("📊 分析配置")
    
    # ========== 数据导入 ==========
    st.subheader("📁 数据导入")
    
    uploaded_file = st.file_uploader(
        "上传CSV或Excel文件",
        type=['csv', 'xlsx', 'xls'],
        help="支持CSV、Excel格式，需包含所有必需字段"
    )
    
    # 处理文件上传（预览阶段）
    if uploaded_file is not None and st.session_state.uploaded_data_preview is None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df_preview = pd.read_csv(uploaded_file, encoding='utf-8')
            else:
                df_preview = pd.read_excel(uploaded_file)
            
            # 验证必要字段
            required_fields = [
                '计算月份', '工号', '姓名', '分类', '二级部门', '三级部门', '人员性质',
                '固定工资', '津贴补贴', '销售奖金', '季度奖', '年终奖',
                '法定福利', '公司福利', '培训费用', '招聘费用', '发展费用', '代理费', '人头数'
            ]
            
            missing = [f for f in required_fields if f not in df_preview.columns]
            if missing:
                st.session_state.upload_error = f"缺少字段: {', '.join(missing)}"
                st.session_state.uploaded_data_preview = None
            else:
                st.session_state.uploaded_data_preview = df_preview
                st.session_state.upload_error = None
        except Exception as e:
            st.session_state.upload_error = f"读取失败: {str(e)}"
            st.session_state.uploaded_data_preview = None
    
    # 显示错误信息
    if st.session_state.upload_error:
        st.error(st.session_state.upload_error)
    
    # 显示数据预览和确认按钮
    if st.session_state.uploaded_data_preview is not None:
        df_preview = st.session_state.uploaded_data_preview
        
        st.info(f"📊 待导入数据: **{len(df_preview)}** 条记录")
        
        with st.expander("👁️ 点击预览数据（前5行）"):
            st.dataframe(df_preview.head(), use_container_width=True, hide_index=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 确认导入", type="primary", use_container_width=True):
                st.session_state.data = df_preview
                st.session_state.data_loaded = True
                st.session_state.uploaded_data_preview = None
                st.success(f"✅ 成功导入 {len(df_preview)} 条数据")
                st.rerun()
        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.session_state.uploaded_data_preview = None
                st.session_state.upload_error = None
                st.rerun()
    
    # 下载示例模板
    sample_csv = export_sample_to_csv()
    st.download_button(
        label="⬇️ 下载示例模板",
        data=sample_csv,
        file_name="人力资源成本数据模板.csv",
        mime="text/csv"
    )
    
    # 显示当前数据状态
    if st.session_state.data_loaded and st.session_state.uploaded_data_preview is None:
        st.success(f"✅ 当前已加载 {len(st.session_state.data)} 条数据")
    
    # 重置数据按钮
    if st.session_state.data_loaded and st.session_state.uploaded_data_preview is None:
        if st.button("🔄 恢复示例数据", use_container_width=True):
            st.session_state.data = generate_sample_data()
            st.session_state.data_loaded = True
            st.success("已恢复示例数据")
            st.rerun()
    
    st.divider()
    
    # ========== 筛选配置 ==========
    st.subheader("⚙️ 筛选条件")
    
    # 年份选择
    available_years = get_available_years(st.session_state.data)
    selected_year = st.selectbox(
        "📅 年份",
        options=available_years,
        index=len(available_years) - 1
    )
    
    # 月份选择
    available_months = get_available_months(st.session_state.data, selected_year)
    selected_month = st.selectbox(
        "📅 月份",
        options=available_months,
        format_func=lambda x: f"{x}月",
        index=len(available_months) - 1
    )
    
    # 部门选择
    departments = ['财务中心', '人力资源中心', '营销中心', '生产中心']
    selected_departments = st.multiselect(
        "🏢 部门范围",
        options=departments,
        default=departments
    )
    
    # 人员性质选择
    st.subheader("👤 人员性质")
    person_types = ['正式员工', '劳务', '实习生']
    selected_person_types = st.multiselect(
        "选择人员性质",
        options=person_types,
        default=['正式员工']
    )
    
    st.divider()
    
    # ========== 分析指标配置 ==========
    st.subheader("📈 分析指标")
    
    # 分析维度 - 单选
    metric_item = st.radio(
        "指标",
        options=['总额', '人均'],
        horizontal=True
    )
    
    # 范围 - 单选
    metric_scope = st.radio(
        "范围",
        options=['YTD', 'MTD'],
        horizontal=True
    )
    
    # 对比类型 - 单选
    comparison_type = st.radio(
        "对比",
        options=['YOY', 'MOM'],
        horizontal=True,
        help="YOY=同比(去年同期)，MOM=环比(上期)"
    )
    
    # 成本指标选择
    st.subheader("💰 成本项目")
    cost_metrics = [
        '人工成本总额', '固定工资', '津贴补贴', '销售奖金', '季度奖', '年终奖',
        '法定福利', '公司福利', '培训费用', '招聘费用', '发展费用', '代理费'
    ]
    selected_cost_metric = st.selectbox(
        "选择成本指标",
        options=cost_metrics
    )

# ========== 主页面 ==========
st.markdown('<p class="main-header">人力资源成本分析系统</p>', unsafe_allow_html=True)

# 计算筛选后的数据概览（整数显示）
filtered_data = st.session_state.data.copy()
if selected_departments:
    filtered_data = filtered_data[filtered_data['分类'].isin(selected_departments)]
if selected_person_types:
    filtered_data = filtered_data[filtered_data['人员性质'].isin(selected_person_types)]

# 按年份和月份进一步筛选
period_data = filtered_data[
    (filtered_data['计算月份'].str.startswith(str(selected_year))) &
    (filtered_data['计算月份'].str.split('-').str[1].astype(int) <= selected_month)
]

# 数据概览（整数显示）
st.subheader("📊 筛选数据概览")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📊 数据总量", f"{len(period_data):,} 条")
with col2:
    months_count = period_data['计算月份'].nunique()
    st.metric("📅 月份数量", f"{months_count} 个月")
with col3:
    depts_count = period_data['分类'].nunique() if len(period_data) > 0 else 0
    st.metric("🏢 部门数量", f"{depts_count} 个")
with col4:
    employees_count = period_data['工号'].nunique() if len(period_data) > 0 else 0
    st.metric("👥 员工数量", f"{employees_count:,} 人")

# 人数趋势分析（根据人员性质筛选联动）
st.subheader("📈 人数趋势分析")

trend_df = calculate_headcount_trend_by_dept(
    st.session_state.data, 
    selected_departments, 
    int(selected_year), 
    selected_month,
    selected_person_types
)

if len(trend_df) > 0:
    fig_trend = go.Figure()
    
    # 颜色配置
    colors = ['#1890ff', '#52c41a', '#faad14', '#f5222d']
    
    # 添加各部门柱状图（堆叠）
    for i, dept in enumerate(selected_departments):
        fig_trend.add_trace(go.Bar(
            name=dept,
            x=trend_df['月份'],
            y=trend_df[dept],
            marker_color=colors[i % len(colors)],
            hovertemplate=f'{dept}: %{{y}}人<extra></extra>'
        ))
    
    # 添加总人数折线
    fig_trend.add_trace(go.Scatter(
        x=trend_df['月份'],
        y=trend_df['总人数'],
        mode='lines+markers',
        name='总人数',
        line=dict(color='#722ed1', width=3, dash='solid'),
        marker=dict(size=10, symbol='circle'),
        hovertemplate='总人数: %{y}人<extra></extra>'
    ))
    
    fig_trend.update_layout(
        title=f"人数变化趋势 - {', '.join(selected_person_types)}",
        xaxis_title="月份",
        yaxis_title="人数",
        height=450,
        barmode='stack',
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig_trend, use_container_width=True)
    
    # 显示趋势数据表格
    with st.expander("📋 查看趋势数据"):
        display_trend_df = trend_df.copy()
        # 整数格式化
        for col in display_trend_df.columns:
            if col != '月份':
                display_trend_df[col] = display_trend_df[col].apply(lambda x: f"{int(x):,} 人")
        st.dataframe(display_trend_df, use_container_width=True, hide_index=True)

# 执行分析
if selected_departments and selected_person_types:
    with st.spinner("正在分析数据..."):
        results_df = calculate_analysis_new(
            st.session_state.data,
            metric_item,
            metric_scope,
            comparison_type,
            int(selected_year),
            selected_month,
            selected_departments,
            selected_person_types,
            selected_cost_metric
        )
    
    # 结果显示
    st.divider()
    st.subheader(f"📊 {selected_cost_metric} - {metric_item} - {metric_scope} - {comparison_type}对比")
    
    # 显示对比说明
    if comparison_type == 'YOY':
        compare_text = f"对比 {int(selected_year)-1}年"
    else:
        if selected_month == 1:
            compare_text = f"对比 {int(selected_year)-1}年12月"
        else:
            compare_text = f"对比 {selected_year}年{selected_month-1}月"
    
    st.caption(f"当前: {selected_year}年{selected_month}月 | {compare_text}")
    
    # 统计卡片
    total_current = results_df['current_value'].sum()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        unit = "元" if metric_item == '总额' else "元/人"
        st.metric(
            f"当前{metric_scope}{metric_item}",
            f"{total_current:,} {unit}"
        )
    
    if 'compare_value' in results_df.columns and results_df['compare_value'].notna().any():
        total_compare = results_df['compare_value'].sum()
        total_diff = total_current - total_compare
        total_rate = (total_current / total_compare - 1) * 100 if total_compare > 0 else 0
        
        with col2:
            st.metric(
                f"对比期{metric_scope}{metric_item}",
                f"{total_compare:,} {unit}"
            )
        with col3:
            diff_class = "positive" if total_diff >= 0 else "negative"
            rate_arrow = "↑" if total_rate >= 0 else "↓"
            st.markdown(f"""
                <div>
                    <div style="font-size: 0.875rem; color: #666;">差异</div>
                    <div class="{diff_class}" style="font-size: 1.5rem;">
                        {total_diff:+,} {unit} ({rate_arrow}{abs(total_rate):.1f}%)
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    # 部门对比柱状图
    st.markdown("**📊 部门对比**")
    
    fig_bar = go.Figure()
    
    fig_bar.add_trace(go.Bar(
        name=f'当前{metric_scope}',
        x=results_df['department'],
        y=results_df['current_value'],
        text=[f"{v:,}" for v in results_df['current_value']],
        textposition='auto',
        marker_color='#1890ff'
    ))
    
    if 'compare_value' in results_df.columns and results_df['compare_value'].notna().any():
        fig_bar.add_trace(go.Bar(
            name=f'对比期{metric_scope}',
            x=results_df['department'],
            y=results_df['compare_value'],
            text=[f"{v:,}" for v in results_df['compare_value']],
            textposition='auto',
            marker_color='#d9d9d9'
        ))
    
    fig_bar.update_layout(
        barmode='group',
        height=400,
        yaxis_title=f"金额 ({'元' if metric_item == '总额' else '元/人'})",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig_bar, use_container_width=True)
    
    # 差异分析
    if 'diff_amount' in results_df.columns and results_df['diff_amount'].notna().any():
        st.markdown("**📈 差异分析**")
        
        fig_diff = go.Figure()
        
        colors = ['#52c41a' if x >= 0 else '#f5222d' for x in results_df['diff_amount']]
        
        fig_diff.add_trace(go.Bar(
            x=results_df['department'],
            y=results_df['diff_amount'],
            text=[f"{v:+,.0f}" for v in results_df['diff_amount']],
            textposition='auto',
            marker_color=colors
        ))
        
        fig_diff.update_layout(
            height=350,
            yaxis_title=f"差异金额 ({'元' if metric_item == '总额' else '元/人'})",
            showlegend=False
        )
        
        fig_diff.add_hline(y=0, line_dash="dash", line_color="gray")
        
        st.plotly_chart(fig_diff, use_container_width=True)
    
    # 详细数据表格
    st.markdown("**📋 详细数据**")
    
    display_df = results_df.copy()
    display_df.columns = ['部门', '当前值', '指标类型', '范围', '对比类型', '对比值', '差异金额', '差异率(%)']
    
    # 格式化显示
    unit = '元' if metric_item == '总额' else '元/人'
    for col in ['当前值', '对比值', '差异金额']:
        if col in display_df.columns:
            display_df[col] = display_df[col].apply(lambda x: f"{int(x):,} {unit}" if pd.notna(x) else '-')
    
    if '差异率(%)' in display_df.columns:
        display_df['差异率(%)'] = display_df['差异率(%)'].apply(lambda x: f"{x:+.1f}%" if pd.notna(x) else '-')
    
    # 隐藏不必要的列
    display_df = display_df[['部门', '当前值', '对比值', '差异金额', '差异率(%)']]
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # 导出结果
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        export_df = results_df.copy()
        export_df['period'] = f"{selected_year}-{str(selected_month).zfill(2)}"
        csv = export_df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 导出分析结果 (CSV)",
            data=csv,
            file_name=f"分析结果_{selected_cost_metric}_{selected_year}{str(selected_month).zfill(2)}.csv",
            mime="text/csv"
        )

else:
    st.info("👈 请在左侧选择部门和人员性质")

# 页脚
st.divider()
st.caption("💡 提示：所有金额单位为整数（元），人数单位为整数（人）")
