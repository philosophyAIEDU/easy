import streamlit as st

# Session State 초기화 (앱 시작시 한 번만)
if 'api_key' not in st.session_state:
    st.session_state.api_key = None
if 'selected_model' not in st.session_state:
    st.session_state.selected_model = 'gemini-2.0-flash-exp'
if 'current_text' not in st.session_state:
    st.session_state.current_text = ""
if 'simplified_text' not in st.session_state:
    st.session_state.simplified_text = ""
if 'vocab_cards' not in st.session_state:
    st.session_state.vocab_cards = []
if 'quiz_data' not in st.session_state:
    st.session_state.quiz_data = []

def main():
    """메인 앱 진입점 - API 키 입력 화면"""
    st.set_page_config(
        page_title="Shakespeare Easy",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("📚 Shakespeare Easy")
    st.subheader("AI 기반 영문 고전 학습 도우미")
    
    # 사이드바에 앱 정보
    with st.sidebar:
        st.markdown("### 📖 앱 소개")
        st.info("""
        **Shakespeare Easy**는 셰익스피어 등의 고전 원문을
        쉬운 영어로 변환하고, 핵심 어휘 카드와 자동 퀴즈를
        제공하는 AI 학습 도구입니다.
        """)
        
        st.markdown("### 🎯 주요 기능")
        st.markdown("""
        - 📚 **원문 업로드**: 텍스트 직접 입력 또는 URL 붙여넣기
        - ✏️ **쉬운 영어 변환**: Gemini AI로 학습자 수준별 재작성
        - 🎯 **어휘 카드**: 핵심 어휘 자동 추출 및 학습
        - 🧩 **자동 퀴즈**: 이해도 확인을 위한 맞춤 문제
        """)
    
    # API 키 입력 섹션
    st.markdown("### 🔑 Gemini API 키 설정")
    
    if not st.session_state.api_key:
        st.warning("시작하기 전에 Google Gemini API 키를 입력해주세요.")
        
        api_key = st.text_input(
            "Gemini API Key", 
            type="password", 
            help="Google AI Studio에서 발급받은 API 키를 입력하세요."
        )
        
        if st.button("API 키 저장"):
            if api_key:
                st.session_state.api_key = api_key
                st.success("✅ API 키가 저장되었습니다!")
                st.rerun()
            else:
                st.error("❌ API 키를 입력해주세요.")
        
        # API 키 발급 안내
        st.markdown("#### 📋 API 키 발급 방법")
        st.markdown("""
        1. [Google AI Studio](https://aistudio.google.com/) 접속
        2. 'Get API key' 클릭
        3. 새 프로젝트 생성 또는 기존 프로젝트 선택
        4. API 키 생성 및 복사
        5. 위 입력란에 붙여넣기
        """)
    
    else:
        st.success("✅ API 키가 설정되었습니다!")
        
        # AI 모델 선택
        st.markdown("### 🤖 AI 모델 설정")
        
        model_options = {
            "Gemini 2.0 Flash (빠르고 효율적) ⚡": "gemini-2.0-flash-exp",
            "Gemini 1.5 Pro (최고 품질) 🎯": "gemini-1.5-pro"
        }
        
        current_model_display = next(
            (k for k, v in model_options.items() if v == st.session_state.selected_model),
            list(model_options.keys())[0]
        )
        
        selected_model_display = st.selectbox(
            "사용할 AI 모델을 선택하세요:",
            list(model_options.keys()),
            index=list(model_options.keys()).index(current_model_display),
            help="모델에 따라 처리 속도와 품질이 다릅니다."
        )
        
        st.session_state.selected_model = model_options[selected_model_display]
        
        # 현재 모델 정보 표시
        model_info = {
            "gemini-2.0-flash-exp": "⚡ **최신 고속 모델** - 빠른 응답, 효율적인 토큰 사용, 뛰어난 성능",
            "gemini-1.5-pro": "🎯 **프리미엄 모델** - 최고 품질의 분석과 설명, 복잡한 추론"
        }
        
        st.info(f"**현재 사용 중:** {model_info.get(st.session_state.selected_model, '알 수 없는 모델')}")
        
        # API 키 재설정 버튼
        if st.button("API 키 재설정"):
            st.session_state.api_key = None
            st.rerun()
        
        # 빠른 시작 가이드
        st.markdown("### 🚀 빠른 시작")
        st.markdown("""
        1. **📚 Upload** 페이지에서 원문 텍스트를 입력하세요
        2. **✏️ Study** 페이지에서 다양한 학습 기능을 활용하세요
        3. **🎯 Quiz** 페이지에서 이해도를 테스트하세요
        """)

if __name__ == "__main__":
    main()