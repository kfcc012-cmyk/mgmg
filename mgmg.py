import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="업무지원요청 데이터 시각화 대시보드",
    page_icon="📊",
    layout="wide"
)

st.title("📊 업무지원요청 데이터 시각화 대시보드")
st.markdown("CSV 파일을 업로드하면 데이터 분석 및 시각화 결과를 한눈에 확인하실 수 있습니다.")

# 2. 파일 업로더
uploaded_file = st.file_uploader("`업무지원요청_합성자료.csv` 형식의 CSV 파일을 업로드하세요.", type=["csv"])

if uploaded_file is not None:
    try:
        # 데이터 불러오기
        df = pd.read_csv(uploaded_file)
        
        # 필수 컬럼 검증
        required_cols = {'request_id', 'request_date', 'category', 'summary', 'urgency', 'status', 'ai_handling'}
        if not required_cols.issubset(df.columns):
            st.error(f"업로드된 파일에 필요한 컬럼이 없습니다. (필수 컬럼: {', '.join(required_cols)})")
            st.stop()
            
        df['request_date'] = pd.to_datetime(df['request_date'])

        # ------------------------------------
        # 3. 사이드바 - 필터링 옵션
        # ------------------------------------
        st.sidebar.header("🔍 데이터 필터")
        
        # 카테고리 필터
        categories = ["전체"] + list(df['category'].unique())
        selected_category = st.sidebar.selectbox("카테고리 선택", categories)
        
        # 긴급도 필터
        urgencies = ["전체"] + list(df['urgency'].unique())
        selected_urgency = st.sidebar.selectbox("긴급도 선택", urgencies)
        
        # 처리상태 필터
        statuses = ["전체"] + list(df['status'].unique())
        selected_status = st.sidebar.selectbox("처리 상태 선택", statuses)

        # 필터링 적용
        filtered_df = df.copy()
        if selected_category != "전체":
            filtered_df = filtered_df[filtered_df['category'] == selected_category]
        if selected_urgency != "전체":
            filtered_df = filtered_df[filtered_df['urgency'] == selected_urgency]
        if selected_status != "전체":
            filtered_df = filtered_df[filtered_df['status'] == selected_status]

        # ------------------------------------
        # 4. 상단 요약 지표 (KPI Cards)
        # ------------------------------------
        total_requests = len(filtered_df)
        completed_requests = len(filtered_df[filtered_df['status'] == '완료'])
        completion_rate = (completed_requests / total_requests * 100) if total_requests > 0 else 0
        high_urgency_cnt = len(filtered_df[filtered_df['urgency'] == '상'])
        ai_usable_cnt = len(filtered_df[filtered_df['ai_handling'] == '전용AI가능'])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("총 요청 건수", f"{total_requests} 건")
        m2.metric("완료율", f"{completion_rate:.1f}%")
        m3.metric("긴급(상) 건수", f"{high_urgency_cnt} 건")
        m4.metric("전용 AI 활용 가능", f"{ai_usable_cnt} 건")

        st.divider()

        # ------------------------------------
        # 5. 차트 시각화 영역
        # ------------------------------------
        row1_col1, row1_col2 = st.columns(2)

        with row1_col1:
            st.subheader("📌 카테고리별 요청 건수")
            cat_counts = filtered_df['category'].value_counts().reset_index()
            cat_counts.columns = ['category', 'count']
            fig_cat = px.bar(
                cat_counts, 
                x='category', 
                y='count', 
                text='count',
                labels={'category': '카테고리', 'count': '건수'},
                color='category',
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_cat.update_traces(textposition='outside')
            st.plotly_chart(fig_cat, use_container_width=True)

        with row1_col2:
            st.subheader("🔄 처리 상태 비율")
            status_counts = filtered_df['status'].value_counts().reset_index()
            status_counts.columns = ['status', 'count']
            fig_status = px.pie(
                status_counts, 
                names='status', 
                values='count', 
                hole=0.4,
                color='status',
                color_discrete_map={'완료': '#2ecc71', '처리중': '#f39c12', '대기': '#e74c3c'}
            )
            st.plotly_chart(fig_status, use_container_width=True)

        row2_col1, row2_col2 = st.columns(2)

        with row2_col1:
            st.subheader("🚨 긴급도별 분포")
            urgency_counts = filtered_df['urgency'].value_counts().reset_index()
            urgency_counts.columns = ['urgency', 'count']
            fig_urgency = px.pie(
                urgency_counts, 
                names='urgency', 
                values='count',
                color='urgency',
                color_discrete_map={'상': '#e74c3c', '보통': '#3498db', '하': '#95a5a6'}
            )
            st.plotly_chart(fig_urgency, use_container_width=True)

        with row2_col2:
            st.subheader("🤖 AI 처리 구분")
            ai_counts = filtered_df['ai_handling'].value_counts().reset_index()
            ai_counts.columns = ['ai_handling', 'count']
            fig_ai = px.bar(
                ai_counts, 
                y='ai_handling', 
                x='count', 
                orientation='h',
                text='count',
                labels={'ai_handling': 'AI 처리 구분', 'count': '건수'},
                color='ai_handling',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_ai.update_traces(textposition='outside')
            st.plotly_chart(fig_ai, use_container_width=True)

        # 일자별 요청 추이
        st.subheader("📈 일자별 요청 추이")
        date_counts = filtered_df.groupby('request_date').size().reset_index(name='count')
        fig_date = px.line(
            date_counts, 
            x='request_date', 
            y='count', 
            markers=True,
            labels={'request_date': '요청 일자', 'count': '건수'}
        )
        st.plotly_chart(fig_date, use_container_width=True)

        # ------------------------------------
        # 6. 원본 데이터 및 상세 내역 보기
        # ------------------------------------
        st.divider()
        st.subheader("📋 상세 요청 목록")
        st.dataframe(filtered_df, use_container_width=True)

    except Exception as e:
        st.error(f"파일을 읽는 중 오류가 발생했습니다: {e}")

else:
    st.info("👆 상단에서 CSV 파일을 업로드해 주세요.")
