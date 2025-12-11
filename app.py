import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from supabase import create_client, Client
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="لوحة تحكم المصرف - الإدارة",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="auto"  # Changed to auto for better mobile experience
)

# Custom CSS with responsive design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');

    * {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
    }

    .main {
        direction: rtl;
    }

    .stMetric {
        background: linear-gradient(135deg, #5B7A5E 0%, #4A6449 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin-bottom: 1rem;
    }

    .stMetric label {
        color: white !important;
        font-size: clamp(0.875rem, 2vw, 1rem);
    }

    .stMetric [data-testid="stMetricValue"] {
        color: white !important;
        font-size: clamp(1.25rem, 4vw, 2rem);
    }

    h1, h2, h3 {
        color: #5B7A5E;
        font-weight: 700;
    }

    h1 {
        font-size: clamp(1.5rem, 5vw, 2.5rem);
    }

    h2 {
        font-size: clamp(1.25rem, 4vw, 2rem);
    }

    h3 {
        font-size: clamp(1rem, 3vw, 1.5rem);
    }

    .reportview-container .main .block-container {
        padding-top: 2rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    /* Sidebar RTL fix - keep sidebar on right side */
    [data-testid="stSidebar"] {
        right: 0;
        left: auto !important;
    }

    [data-testid="stSidebar"][aria-expanded="true"] {
        transform: translateX(0) !important;
    }

    [data-testid="stSidebar"][aria-expanded="false"] {
        transform: translateX(100%) !important;
    }

    section[data-testid="stSidebar"] > div {
        direction: rtl;
    }

    /* Mobile responsive styles */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem 0.5rem !important;
            max-width: 100% !important;
        }

        .stMetric {
            padding: 15px;
            margin-bottom: 0.75rem;
        }

        [data-testid="stHorizontalBlock"] {
            flex-direction: column;
            gap: 0.5rem;
        }

        [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            flex-wrap: wrap;
            gap: 0.25rem;
        }

        .stTabs [data-baseweb="tab"] {
            font-size: 0.875rem;
            padding: 0.5rem 0.75rem;
        }

        .stDataFrame {
            font-size: 0.75rem;
            overflow-x: auto;
        }

        /* Better touch targets for mobile */
        button {
            min-height: 44px;
            padding: 0.5rem 1rem;
        }

        .stSelectbox, .stMultiSelect, .stTextInput {
            margin-bottom: 0.75rem;
        }

        /* Sidebar improvements */
        [data-testid="stSidebar"] {
            min-width: 280px;
        }

        [data-testid="stSidebar"] img {
            max-width: 150px;
            margin: 0 auto;
            display: block;
        }

        /* Fix sidebar position - always on right side for RTL */
        [data-testid="stSidebar"] {
            right: 0;
            left: auto !important;
        }

        [data-testid="stSidebar"][aria-expanded="false"] {
            transform: translateX(100%) !important;
        }

        [data-testid="stSidebar"][aria-expanded="true"] {
            transform: translateX(0) !important;
        }

        /* Chart containers */
        .js-plotly-plot {
            width: 100% !important;
        }

        /* Medal boxes on mobile */
        .medal-box {
            margin-bottom: 1rem;
        }
    }

    /* Extra small screens (phones in portrait) */
    @media (max-width: 480px) {
        .main .block-container {
            padding: 0.5rem 0.25rem !important;
        }

        h1 {
            font-size: 1.5rem;
        }

        h2 {
            font-size: 1.25rem;
        }

        h3 {
            font-size: 1rem;
        }

        .stMetric {
            padding: 10px;
        }

        .stTabs [data-baseweb="tab"] {
            font-size: 0.75rem;
            padding: 0.4rem 0.5rem;
        }

        [data-testid="stSidebar"] {
            min-width: 260px;
        }
    }

    /* Tablet landscape */
    @media (min-width: 769px) and (max-width: 1024px) {
        .main .block-container {
            padding: 1.5rem 1rem !important;
        }

        [data-testid="column"] {
            min-width: 45% !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize Supabase
@st.cache_resource
def init_supabase():
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        st.error("⚠️ خطأ: تأكد من إعداد SUPABASE_URL و SUPABASE_KEY في ملف .env")
        st.stop()
    
    return create_client(supabase_url, supabase_key)

supabase = init_supabase()

# Fetch data
@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_data():
    """جلب جميع البيانات من Supabase"""
    
    # جلب بيانات المستخدمين
    users_response = supabase.table('users').select('*').execute()
    users_df = pd.DataFrame(users_response.data)
    
    # جلب بيانات اللوحة
    leaderboard_response = supabase.table('leaderboard').select('*').execute()
    leaderboard_df = pd.DataFrame(leaderboard_response.data)
    
    # دمج البيانات
    if not users_df.empty and not leaderboard_df.empty:
        merged_df = leaderboard_df.merge(
            users_df[['id', 'full_name', 'nickname', 'age']], 
            left_on='user_id', 
            right_on='id',
            how='left'
        )
        
        # ترتيب حسب النقاط
        merged_df = merged_df.sort_values('total_score', ascending=False).reset_index(drop=True)
        merged_df['rank'] = range(1, len(merged_df) + 1)
        
        return merged_df, users_df, leaderboard_df
    
    return pd.DataFrame(), users_df, leaderboard_df

# Load data
try:
    df, users_df, leaderboard_df = fetch_data()
except Exception as e:
    st.error(f"❌ خطأ في تحميل البيانات: {str(e)}")
    st.stop()

# Header
st.title("🏆 لوحة تحكم المصرف - الإدارة")
col1, col2 = st.columns([2, 1])
with col1:
    st.caption(f"آخر تحديث: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
with col2:
    if st.button("🔄 تحديث البيانات", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# Sidebar
st.sidebar.image("https://via.placeholder.com/200x200/5B7A5E/FFFFFF?text=المصرف", width=200)
st.sidebar.title("القائمة")

page = st.sidebar.radio(
    "اختر الصفحة:",
    ["📊 نظرة عامة", "🏆 المتصدرين", "⭐ المتميزين", "📈 التحليلات", "📋 البيانات الكاملة"]
)

st.sidebar.markdown("---")
st.sidebar.info(f"**عدد المتسابقين:** {len(users_df)}\n\n**المشاركين:** {len(df[df['total_score'] > 0])}")

# Main content
if page == "📊 نظرة عامة":
    st.header("📊 نظرة عامة")

    # Key metrics - Responsive grid
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="إجمالي المتسابقين",
            value=len(users_df),
            delta=None
        )

    with col2:
        participating = len(df[df['total_score'] > 0])
        st.metric(
            label="المشاركين فعلياً",
            value=participating,
            delta=f"{(participating/len(users_df)*100):.1f}%" if len(users_df) > 0 else "0%"
        )

    col3, col4 = st.columns(2)

    with col3:
        excellent_count = len(df[df['excellent_issues'] != 'لا يوجد'])
        st.metric(
            label="عدد المتميزين",
            value=excellent_count,
            delta=None
        )

    with col4:
        avg_score = df['total_score'].mean() if not df.empty else 0
        st.metric(
            label="متوسط النقاط",
            value=f"{avg_score:,.0f}",
            delta=None
        )
    
    st.markdown("---")
    
    # Charts - Stack on mobile
    st.subheader("📊 توزيع المشاركات")
    if not df.empty:
        participation_counts = df['participation_count'].value_counts().sort_index()
        fig = px.bar(
            x=participation_counts.index,
            y=participation_counts.values,
            labels={'x': 'عدد المشاركات', 'y': 'عدد المتسابقين'},
            title="عدد المتسابقين حسب عدد المشاركات"
        )
        fig.update_traces(marker_color='#5B7A5E')
        fig.update_layout(
            xaxis_title="عدد المشاركات",
            yaxis_title="عدد المتسابقين",
            showlegend=False,
            height=400,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("لا توجد بيانات")

    st.subheader("🎯 توزيع الفئات العمرية")
    if not users_df.empty and 'age' in users_df.columns:
        age_bins = [0, 20, 30, 40, 50, 60, 100]
        age_labels = ['أقل من 20', '20-30', '30-40', '40-50', '50-60', 'أكثر من 60']
        users_df['age_group'] = pd.cut(users_df['age'], bins=age_bins, labels=age_labels)
        age_dist = users_df['age_group'].value_counts()

        fig = px.pie(
            values=age_dist.values,
            names=age_dist.index,
            title="توزيع المتسابقين حسب العمر"
        )
        fig.update_traces(marker=dict(colors=['#5B7A5E', '#6B8A6E', '#7B9A7E', '#8BAA8E', '#9BBA9E', '#ABCAAE']))
        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("لا توجد بيانات عمرية")
    
    st.markdown("---")
    
    # Issues participation
    st.subheader("📈 المشاركة في كل عدد")
    
    if not df.empty:
        issues_data = {
            'العدد': [f'العدد {i}' for i in range(1, 9)],
            'المشاركين': [
                len(df[df[f'issue_{i}'] > 0]) for i in range(1, 9)
            ],
            'النقاط الكاملة': [
                len(df[df[f'issue_{i}'] >= (600000 if i in [1, 3] else 800000)]) for i in range(1, 9)
            ]
        }
        
        issues_df = pd.DataFrame(issues_data)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='المشاركين',
            x=issues_df['العدد'],
            y=issues_df['المشاركين'],
            marker_color='#5B7A5E'
        ))
        fig.add_trace(go.Bar(
            name='النقاط الكاملة',
            x=issues_df['العدد'],
            y=issues_df['النقاط الكاملة'],
            marker_color='#FFD700'
        ))
        
        fig.update_layout(
            barmode='group',
            xaxis_title='العدد',
            yaxis_title='عدد المتسابقين',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            margin=dict(l=20, r=20, t=40, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("لا توجد بيانات")

elif page == "🏆 المتصدرين":
    st.header("🏆 قائمة المتصدرين")

    # Filters
    top_n = st.selectbox("عرض أفضل:", [10, 20, 50, 100, "الكل"], index=0)
    
    if not df.empty:
        display_df = df.head(top_n) if top_n != "الكل" else df
        
        # Top 3 highlights
        if len(display_df) >= 3:
            st.subheader("🥇🥈🥉 المراكز الثلاثة الأولى")

            medals = ["🥇", "🥈", "🥉"]
            colors = ["#FFD700", "#C0C0C0", "#CD7F32"]

            for idx in range(min(3, len(display_df))):
                row = display_df.iloc[idx]
                medal = medals[idx]
                color = colors[idx]
                st.markdown(f"""
                <div class='medal-box' style='background: linear-gradient(135deg, {color} 0%, {color}80 100%);
                            padding: 20px; border-radius: 15px; text-align: center; color: white; margin-bottom: 1rem;'>
                    <h1 style='margin: 0; color: white; font-size: clamp(2rem, 5vw, 3rem);'>{medal}</h1>
                    <h3 style='margin: 10px 0; color: white; font-size: clamp(1.2rem, 3vw, 1.5rem);'>{row['full_name']}</h3>
                    <p style='margin: 5px 0; color: white; font-size: clamp(0.9rem, 2vw, 1rem);'>{row['nickname']}</p>
                    <h2 style='margin: 10px 0; color: white; font-size: clamp(1.5rem, 4vw, 2rem);'>{row['total_score']:,}</h2>
                    <p style='margin: 0; color: white; font-size: clamp(0.9rem, 2vw, 1rem);'>مشاركات: {row['participation_count']}</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
        
        # Full leaderboard table
        st.subheader("📋 القائمة الكاملة")
        
        # Prepare display columns
        display_columns = {
            'rank': 'الترتيب',
            'full_name': 'الاسم',
            'nickname': 'الكنية',
            'total_score': 'مجموع النقاط',
            'participation_count': 'المشاركات',
            'excellent_issues': 'المتميز فيها'
        }
        
        table_df = display_df[list(display_columns.keys())].copy()
        table_df.columns = list(display_columns.values())
        table_df['مجموع النقاط'] = table_df['مجموع النقاط'].apply(lambda x: f"{x:,}")
        
        st.dataframe(
            table_df,
            use_container_width=True,
            hide_index=True,
            height=600
        )
        
        # Download button
        csv = table_df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 تحميل القائمة (CSV)",
            data=csv,
            file_name=f"المتصدرين_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("لا توجد بيانات")

elif page == "⭐ المتميزين":
    st.header("⭐ المتميزون في كل عدد")
    
    if not df.empty:
        # Statistics
        excellent_df = df[df['excellent_issues'] != 'لا يوجد'].copy()

        col1, col2 = st.columns(2)
        with col1:
            st.metric("عدد المتميزين", len(excellent_df))
        with col2:
            if not excellent_df.empty:
                avg_excellent = excellent_df['excellent_issues'].apply(lambda x: len(x.split('،'))).mean()
                st.metric("متوسط الأعداد المتميز فيها", f"{avg_excellent:.1f}")

        col3, col4 = st.columns([1, 1])
        with col3:
            max_excellent = excellent_df['participation_count'].max() if not excellent_df.empty else 0
            st.metric("أقصى عدد تميز", max_excellent)
        
        st.markdown("---")
        
        # By issue
        st.subheader("📊 المتميزون في كل عدد")
        
        issues_excellent = {}
        for i in range(1, 9):
            issues_excellent[f'العدد {i}'] = []
        
        for _, row in excellent_df.iterrows():
            issues = row['excellent_issues'].split('،')
            for issue in issues:
                issue = issue.strip()
                if issue in issues_excellent:
                    issues_excellent[issue].append({
                        'الاسم': row['full_name'],
                        'الكنية': row['nickname'],
                        'النقاط': row['total_score']
                    })
        
        # Display in tabs
        tabs = st.tabs([f"العدد {i}" for i in range(1, 9)])
        
        for idx, tab in enumerate(tabs, 1):
            with tab:
                issue_key = f'العدد {idx}'
                if issues_excellent[issue_key]:
                    st.success(f"**عدد المتميزين: {len(issues_excellent[issue_key])}**")
                    
                    issue_df = pd.DataFrame(issues_excellent[issue_key])
                    issue_df = issue_df.sort_values('النقاط', ascending=False).reset_index(drop=True)
                    issue_df.index += 1
                    issue_df['النقاط'] = issue_df['النقاط'].apply(lambda x: f"{x:,}")
                    
                    st.dataframe(issue_df, use_container_width=True)
                else:
                    st.info("لا يوجد متميزون في هذا العدد بعد")
    else:
        st.info("لا توجد بيانات")

elif page == "📈 التحليلات":
    st.header("📈 التحليلات المتقدمة")
    
    if not df.empty:
        # Score distribution
        st.subheader("📊 توزيع النقاط")
        
        fig = px.histogram(
            df[df['total_score'] > 0],
            x='total_score',
            nbins=20,
            labels={'total_score': 'مجموع النقاط', 'count': 'العدد'},
            title='توزيع المتسابقين حسب النقاط'
        )
        fig.update_traces(marker_color='#5B7A5E')
        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Score by issue
        st.subheader("📈 متوسط النقاط لكل عدد")
        
        avg_scores = {
            'العدد': [f'العدد {i}' for i in range(1, 9)],
            'متوسط النقاط': [
                df[df[f'issue_{i}'] > 0][f'issue_{i}'].mean() if len(df[df[f'issue_{i}'] > 0]) > 0 else 0
                for i in range(1, 9)
            ]
        }
        
        avg_df = pd.DataFrame(avg_scores)
        
        fig = px.line(
            avg_df,
            x='العدد',
            y='متوسط النقاط',
            markers=True,
            title='متوسط النقاط في كل عدد'
        )
        fig.update_traces(line_color='#5B7A5E', marker=dict(size=10))
        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Correlation analysis
        st.subheader("🔗 تحليل العلاقات")

        # Participation vs Score
        fig = px.scatter(
            df[df['total_score'] > 0],
            x='participation_count',
            y='total_score',
            hover_data=['full_name'],
            labels={'participation_count': 'عدد المشاركات', 'total_score': 'مجموع النقاط'},
            title='العلاقة بين المشاركات والنقاط'
        )
        fig.update_traces(marker=dict(color='#5B7A5E', size=10))
        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)

        # Age vs Score
        if 'age' in df.columns:
            fig = px.scatter(
                df[df['total_score'] > 0],
                x='age',
                y='total_score',
                hover_data=['full_name'],
                labels={'age': 'العمر', 'total_score': 'مجموع النقاط'},
                title='العلاقة بين العمر والنقاط'
            )
            fig.update_traces(marker=dict(color='#5B7A5E', size=10))
            fig.update_layout(
                height=400,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("لا توجد بيانات")

elif page == "📋 البيانات الكاملة":
    st.header("📋 البيانات الكاملة")
    
    if not df.empty:
        # Filters - Stack vertically on mobile
        search_name = st.text_input("🔍 بحث بالاسم:")

        col1, col2 = st.columns(2)
        with col1:
            min_score = st.number_input("الحد الأدنى للنقاط:", min_value=0, value=0, step=100000)

        with col2:
            participation_filter = st.multiselect(
                "عدد المشاركات:",
                options=sorted(df['participation_count'].unique()),
                default=None
            )
        
        # Apply filters
        filtered_df = df.copy()
        
        if search_name:
            filtered_df = filtered_df[
                filtered_df['full_name'].str.contains(search_name, case=False, na=False) |
                filtered_df['nickname'].str.contains(search_name, case=False, na=False)
            ]
        
        if min_score > 0:
            filtered_df = filtered_df[filtered_df['total_score'] >= min_score]
        
        if participation_filter:
            filtered_df = filtered_df[filtered_df['participation_count'].isin(participation_filter)]
        
        st.info(f"**عدد النتائج:** {len(filtered_df)} من {len(df)}")
        
        # Display all columns
        display_cols = [
            'rank', 'user_id', 'full_name', 'nickname', 'age',
            'issue_1', 'issue_2', 'issue_3', 'issue_4',
            'issue_5', 'issue_6', 'issue_7', 'issue_8',
            'total_score', 'participation_count', 'excellent_issues'
        ]
        
        available_cols = [col for col in display_cols if col in filtered_df.columns]
        
        st.dataframe(
            filtered_df[available_cols],
            use_container_width=True,
            hide_index=True,
            height=600
        )
        
        # Download
        csv = filtered_df[available_cols].to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 تحميل البيانات (CSV)",
            data=csv,
            file_name=f"البيانات_الكاملة_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    else:
        st.info("لا توجد بيانات")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #5B7A5E; padding: 20px;'>
    <p><strong>لوحة تحكم المصرف</strong></p>
    <p>صنع بـ ❤️ باستخدام Streamlit</p>
</div>
""", unsafe_allow_html=True)
