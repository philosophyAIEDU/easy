import streamlit as st
import sys
import os

# utils 모듈 import를 위한 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from utils.file_manager import get_session_list, load_session_data, export_session_json
from utils.text_processor import get_text_stats
from utils.gemini_helper import (
    ask_question_about_text, summarize_text, analyze_characters,
    analyze_literary_devices, get_historical_context
)

def main():
    st.set_page_config(page_title="학습하기", page_icon="✏️")
    
    st.title("✏️ 쉬운 영어 & 어휘 학습")
    
    # API 키 확인
    if not st.session_state.get('api_key'):
        st.error("❌ API 키가 설정되지 않았습니다.")
        st.info("홈페이지에서 먼저 Gemini API 키를 설정해주세요.")
        return
    
    # 학습할 데이터 확인
    current_text = st.session_state.get('current_text', "")
    simplified_text = st.session_state.get('simplified_text', "")
    vocab_cards = st.session_state.get('vocab_cards', [])
    
    # 데이터가 없는 경우 세션 로드 옵션 제공
    if not current_text or not simplified_text:
        st.warning("📚 학습할 텍스트가 없습니다.")
        
        # 세션 로드 옵션
        st.markdown("### 📁 저장된 세션 불러오기")
        
        sessions = get_session_list()
        if sessions:
            session_options = {}
            for session in sessions[:10]:  # 최근 10개만 표시
                session_id = session['session_id']
                # 세션 데이터 로드하여 미리보기 정보 생성
                session_data = load_session_data(session_id)
                if session_data:
                    original_preview = session_data.get('original_text', '')[:50] + "..."
                    timestamp = session_data.get('timestamp', 'Unknown')
                    level = session_data.get('difficulty_level', 'Unknown')
                    session_options[f"{session_id} - {level} ({timestamp[:10]}) - {original_preview}"] = session_id
            
            if session_options:
                selected_session_key = st.selectbox(
                    "불러올 세션을 선택하세요:",
                    list(session_options.keys())
                )
                
                if st.button("세션 불러오기"):
                    session_id = session_options[selected_session_key]
                    session_data = load_session_data(session_id)
                    
                    if session_data:
                        st.session_state.current_text = session_data.get('original_text', '')
                        st.session_state.simplified_text = session_data.get('simplified_text', '')
                        st.session_state.vocab_cards = session_data.get('vocab_cards', [])
                        st.session_state.difficulty_level = session_data.get('difficulty_level', '중급')
                        st.session_state.current_session_id = session_id
                        
                        st.success("✅ 세션을 성공적으로 불러왔습니다!")
                        st.rerun()
                    else:
                        st.error("세션을 불러올 수 없습니다.")
        else:
            st.info("저장된 세션이 없습니다.")
        
        st.info("📚 Upload 페이지에서 새로운 텍스트를 업로드하세요.")
        return
    
    # 학습 데이터가 있는 경우 학습 화면 표시
    st.success(f"✅ {st.session_state.get('difficulty_level', '중급')} 수준으로 변환된 텍스트를 학습하세요!")
    
    # 탭으로 구분된 학습 화면
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📖 대조 읽기", 
        "📇 어휘 카드", 
        "💬 영문학 Q&A", 
        "🎓 심화 분석",
        "📊 학습 통계"
    ])
    
    with tab1:
        st.markdown("### 📖 원문과 쉬운 영어 대조")
        
        # 표시 방식 선택
        display_mode = st.radio(
            "표시 방식:",
            ["좌우 대조", "상하 대조"],
            horizontal=True
        )
        
        if display_mode == "좌우 대조":
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 📜 원문")
                st.text_area(
                    "원문",
                    current_text,
                    height=500,
                    label_visibility="collapsed"
                )
            
            with col2:
                st.markdown("#### ✨ 쉬운 영어")
                st.text_area(
                    "변환문",
                    simplified_text,
                    height=500,
                    label_visibility="collapsed"
                )
        
        else:  # 상하 대조
            st.markdown("#### 📜 원문")
            st.text_area(
                "원문",
                current_text,
                height=300,
                label_visibility="collapsed"
            )
            
            st.markdown("#### ✨ 쉬운 영어")
            st.text_area(
                "변환문",
                simplified_text,
                height=300,
                label_visibility="collapsed"
            )
        
        # 다운로드 버튼
        col1, col2 = st.columns(2)
        with col1:
            if st.download_button(
                "📜 원문 다운로드",
                current_text,
                file_name="original_text.txt",
                mime="text/plain"
            ):
                st.success("원문이 다운로드되었습니다!")
        
        with col2:
            if st.download_button(
                "✨ 변환문 다운로드",
                simplified_text,
                file_name="simplified_text.txt",
                mime="text/plain"
            ):
                st.success("변환문이 다운로드되었습니다!")
    
    with tab2:
        st.markdown("### 📇 핵심 어휘 카드")
        
        if not vocab_cards:
            st.warning("추출된 어휘가 없습니다.")
            return
        
        # 어휘 카드 표시 옵션
        col1, col2 = st.columns(2)
        with col1:
            card_style = st.selectbox(
                "카드 스타일:",
                ["간단한 목록", "카드 형식", "플래시카드"],
                index=1
            )
        
        with col2:
            show_count = st.slider(
                "표시할 어휘 개수:",
                1, len(vocab_cards),
                len(vocab_cards)
            )
        
        # 어휘 검색 기능
        search_term = st.text_input("🔍 어휘 검색:", placeholder="찾고 싶은 단어를 입력하세요...")
        
        # 검색 필터링
        filtered_cards = vocab_cards[:show_count]
        if search_term:
            filtered_cards = [
                card for card in filtered_cards 
                if search_term.lower() in card['word'].lower() or 
                   search_term.lower() in card['definition'].lower()
            ]
        
        if not filtered_cards:
            st.info("검색 조건에 맞는 어휘가 없습니다.")
            return
        
        # 어휘 카드 표시
        if card_style == "간단한 목록":
            for i, card in enumerate(filtered_cards):
                pronunciation = card.get('pronunciation', '')
                st.markdown(f"""
                **{i+1}. {card['word']}** {pronunciation} *({card['pos']})*
                - **정의:** {card['definition']}
                - **예문:** {card['example']}
                """)
                st.divider()
        
        elif card_style == "카드 형식":
            # 2열로 배치
            cols = st.columns(2)
            for i, card in enumerate(filtered_cards):
                pronunciation = card.get('pronunciation', '')
                with cols[i % 2]:
                    with st.container():
                        st.markdown(f"""
                        <div style="
                            border: 1px solid #ddd; 
                            border-radius: 10px; 
                            padding: 20px; 
                            margin: 10px 0; 
                            background-color: #f9f9f9;
                        ">
                            <h4 style="margin-top: 0; color: #2c3e50;">{card['word']}</h4>
                            <p style="color: #3498db; font-size: 16px; margin: 5px 0;">{pronunciation}</p>
                            <p style="color: #7f8c8d; font-style: italic;">{card['pos']}</p>
                            <p><strong>정의:</strong> {card['definition']}</p>
                            <p><strong>예문:</strong> {card['example']}</p>
                        </div>
                        """, unsafe_allow_html=True)
        
        else:  # 플래시카드
            if 'current_card_index' not in st.session_state:
                st.session_state.current_card_index = 0
            if 'show_answer' not in st.session_state:
                st.session_state.show_answer = False
            
            current_card = filtered_cards[st.session_state.current_card_index]
            pronunciation = current_card.get('pronunciation', '')
            
            st.markdown(f"**카드 {st.session_state.current_card_index + 1} / {len(filtered_cards)}**")
            
            # 플래시카드 내용
            with st.container():
                st.markdown(f"""
                <div style="
                    border: 2px solid #3498db; 
                    border-radius: 15px; 
                    padding: 40px; 
                    margin: 20px 0; 
                    background-color: white;
                    text-align: center;
                    min-height: 200px;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                ">
                    <h2 style="color: #2c3e50; margin-bottom: 10px;">{current_card['word']}</h2>
                    <p style="color: #3498db; font-size: 20px; margin-bottom: 15px;">{pronunciation}</p>
                    <p style="color: #7f8c8d; font-style: italic; font-size: 18px;">({current_card['pos']})</p>
                </div>
                """, unsafe_allow_html=True)
            
            # 답 보기/숨기기
            col1, col2, col3 = st.columns([1,2,1])
            with col2:
                if st.button("💡 답 보기" if not st.session_state.show_answer else "🙈 답 숨기기", use_container_width=True):
                    st.session_state.show_answer = not st.session_state.show_answer
            
            if st.session_state.show_answer:
                with st.container():
                    st.markdown(f"""
                    <div style="
                        border: 2px solid #27ae60; 
                        border-radius: 15px; 
                        padding: 30px; 
                        margin: 20px 0; 
                        background-color: #f8f9fa;
                    ">
                        <p><strong>정의:</strong> {current_card['definition']}</p>
                        <p><strong>예문:</strong> <em>{current_card['example']}</em></p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # 네비게이션 버튼
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("⬅️ 이전", disabled=st.session_state.current_card_index == 0):
                    st.session_state.current_card_index -= 1
                    st.session_state.show_answer = False
                    st.rerun()
            
            with col2:
                if st.button("🔄 섞기"):
                    import random
                    random.shuffle(filtered_cards)
                    st.session_state.current_card_index = 0
                    st.session_state.show_answer = False
                    st.rerun()
            
            with col3:
                if st.button("➡️ 다음", disabled=st.session_state.current_card_index == len(filtered_cards) - 1):
                    st.session_state.current_card_index += 1
                    st.session_state.show_answer = False
                    st.rerun()
        
        # 어휘 데이터 다운로드
        st.markdown("---")
        vocab_json = export_session_json({
            "vocab_cards": filtered_cards,
            "search_term": search_term,
            "total_cards": len(vocab_cards)
        })
        
        if st.download_button(
            "📇 어휘 데이터 다운로드 (JSON)",
            vocab_json,
            file_name="vocabulary_cards.json",
            mime="application/json"
        ):
            st.success("어휘 데이터가 다운로드되었습니다!")
    
    with tab3:
        st.markdown("### 💬 영문학 교수님과 Q&A")
        st.info("💡 **텍스트에 대해 궁금한 점을 AI 교수님께 물어보세요!** 내용 이해, 어휘 설명, 문맥 해석 등 무엇이든 질문할 수 있습니다.")
        
        # 질문 입력
        user_question = st.text_input(
            "질문을 입력하세요:",
            placeholder="예: What is the significance of this soliloquy? / Can you explain the word 'wherefore' in context?",
            help="영어 또는 한국어로 질문하실 수 있습니다."
        )
        
        # 질문 예시 제공
        st.markdown("#### 💡 질문 예시:")
        col1, col2, col3 = st.columns(3)
        
        example_questions = [
            "What is the main theme of this text?",
            "Can you explain this metaphor?",
            "What does this word mean in context?"
        ]
        
        for idx, (col, question) in enumerate(zip([col1, col2, col3], example_questions)):
            with col:
                if st.button(question, key=f"example_q_{idx}", use_container_width=True):
                    user_question = question
                    st.rerun()
        
        # 질문 처리
        if user_question:
            if st.button("🎓 교수님께 질문하기", type="primary", use_container_width=True):
                with st.spinner("교수님이 답변을 작성하고 있습니다..."):
                    answer = ask_question_about_text(
                        user_question,
                        current_text,
                        simplified_text,
                        st.session_state.api_key,
                        st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                    )
                
                # 답변 표시
                st.markdown("---")
                st.markdown("### 👨‍🏫 교수님의 답변")
                st.markdown(f"""
                <div style="
                    border: 2px solid #27ae60; 
                    border-radius: 10px; 
                    padding: 25px; 
                    margin: 20px 0; 
                    background-color: #f0f9f4;
                ">
                    <p style="color: #2c3e50; font-size: 16px; line-height: 1.8;">{answer}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # 추가 질문 유도
                st.info("💡 더 궁금한 점이 있으시면 계속 질문해주세요!")
        
        # 대화 히스토리 (선택적)
        st.markdown("---")
        st.markdown("### 📝 Q&A 팁")
        st.markdown("""
        **효과적인 질문 방법:**
        - 🎯 **구체적으로 질문하기**: "이 문장의 의미는?" 보다는 "wherefore의 의미와 why와의 차이는?"
        - 📚 **텍스트 인용하기**: 특정 부분에 대해 질문할 때는 해당 부분을 언급
        - 💡 **깊이 있게 탐구하기**: 표면적 의미뿐만 아니라 은유, 상징, 역사적 맥락도 물어보세요
        - 🔄 **후속 질문하기**: 답변에서 더 알고 싶은 부분이 있으면 계속 질문하세요
        """)
    
    with tab4:
        st.markdown("### 🎓 심화 분석")
        st.info("💡 **AI를 활용한 텍스트 심층 분석** - 작품을 다양한 관점에서 깊이 있게 이해해보세요!")
        
        # 분석 유형 선택
        analysis_type = st.radio(
            "분석 유형을 선택하세요:",
            ["📝 텍스트 요약", "👥 등장인물 분석", "🎨 문학적 기법", "🏛️ 역사적 맥락", "🔊 텍스트 읽어주기"],
            horizontal=False
        )
        
        if analysis_type == "📝 텍스트 요약":
            st.markdown("#### 📝 텍스트 요약")
            st.write("주요 줄거리, 테마, 핵심 요소를 간결하게 요약합니다.")
            
            if st.button("요약 생성하기", type="primary"):
                with st.spinner("텍스트를 분석하고 요약하는 중..."):
                    summary = summarize_text(
                        current_text,
                        st.session_state.api_key,
                        st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                    )
                
                st.markdown("---")
                st.markdown("### 📄 요약 결과")
                st.markdown(f"""
                <div style="
                    border: 2px solid #3498db; 
                    border-radius: 10px; 
                    padding: 25px; 
                    margin: 20px 0; 
                    background-color: #f8f9fa;
                ">
                    <p style="color: #2c3e50; font-size: 16px; line-height: 1.8;">{summary}</p>
                </div>
                """, unsafe_allow_html=True)
        
        elif analysis_type == "👥 등장인물 분석":
            st.markdown("#### 👥 등장인물 분석")
            st.write("주요 등장인물의 역할, 특징, 중요한 행동을 분석합니다.")
            
            if st.button("등장인물 분석하기", type="primary"):
                with st.spinner("등장인물을 분석하는 중..."):
                    character_analysis = analyze_characters(
                        current_text,
                        st.session_state.api_key,
                        st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                    )
                
                st.markdown("---")
                st.markdown("### 👥 등장인물 분석 결과")
                st.markdown(f"""
                <div style="
                    border: 2px solid #9b59b6; 
                    border-radius: 10px; 
                    padding: 25px; 
                    margin: 20px 0; 
                    background-color: #f8f9fa;
                ">
                    <p style="color: #2c3e50; font-size: 16px; line-height: 1.8;">{character_analysis}</p>
                </div>
                """, unsafe_allow_html=True)
        
        elif analysis_type == "🎨 문학적 기법":
            st.markdown("#### 🎨 문학적 기법 분석")
            st.write("은유, 상징, 이미지 등 작품에 사용된 문학적 기법을 설명합니다.")
            
            if st.button("문학적 기법 분석하기", type="primary"):
                with st.spinner("문학적 기법을 분석하는 중..."):
                    literary_analysis = analyze_literary_devices(
                        current_text,
                        st.session_state.api_key,
                        st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                    )
                
                st.markdown("---")
                st.markdown("### 🎨 문학적 기법 분석 결과")
                st.markdown(f"""
                <div style="
                    border: 2px solid #e74c3c; 
                    border-radius: 10px; 
                    padding: 25px; 
                    margin: 20px 0; 
                    background-color: #f8f9fa;
                ">
                    <p style="color: #2c3e50; font-size: 16px; line-height: 1.8;">{literary_analysis}</p>
                </div>
                """, unsafe_allow_html=True)
        
        elif analysis_type == "🏛️ 역사적 맥락":
            st.markdown("#### 🏛️ 역사적/문화적 맥락")
            st.write("작품의 시대적 배경과 당시의 사회문화적 맥락을 설명합니다.")
            
            if st.button("역사적 맥락 분석하기", type="primary"):
                with st.spinner("역사적 맥락을 분석하는 중..."):
                    historical_context = get_historical_context(
                        current_text,
                        st.session_state.api_key,
                        st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                    )
                
                st.markdown("---")
                st.markdown("### 🏛️ 역사적 맥락 분석 결과")
                st.markdown(f"""
                <div style="
                    border: 2px solid #f39c12; 
                    border-radius: 10px; 
                    padding: 25px; 
                    margin: 20px 0; 
                    background-color: #f8f9fa;
                ">
                    <p style="color: #2c3e50; font-size: 16px; line-height: 1.8;">{historical_context}</p>
                </div>
                """, unsafe_allow_html=True)
        
        elif analysis_type == "🔊 텍스트 읽어주기":
            st.markdown("#### 🔊 텍스트 읽어주기 (TTS)")
            st.write("브라우저의 음성 합성 기능을 사용하여 텍스트를 읽어줍니다.")
            
            # 읽을 텍스트 선택
            text_to_read = st.radio(
                "읽을 텍스트를 선택하세요:",
                ["원문", "쉬운 영어 변환문"],
                horizontal=True
            )
            
            selected_text_for_tts = current_text if text_to_read == "원문" else simplified_text
            
            # 음성 속도 조절
            speech_rate = st.slider("읽기 속도:", 0.5, 2.0, 1.0, 0.1)
            
            # 미리보기 (처음 500자)
            st.text_area(
                "읽을 텍스트 미리보기:",
                selected_text_for_tts[:500] + ("..." if len(selected_text_for_tts) > 500 else ""),
                height=200,
                disabled=True
            )
            
            # TTS 버튼 및 JavaScript 코드
            st.markdown("""
            <script>
            function speakText(text, rate) {
                // 기존 음성 중지
                window.speechSynthesis.cancel();
                
                // 새 음성 생성
                const utterance = new SpeechSynthesisUtterance(text);
                utterance.rate = rate;
                utterance.lang = 'en-US';
                
                window.speechSynthesis.speak(utterance);
            }
            
            function stopSpeaking() {
                window.speechSynthesis.cancel();
            }
            </script>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("▶️ 읽기 시작", type="primary", use_container_width=True):
                    # JavaScript로 텍스트 전달
                    st.markdown(f"""
                    <script>
                    speakText(`{selected_text_for_tts.replace('`', '').replace('\\', '\\\\').replace('\n', ' ')}`, {speech_rate});
                    </script>
                    """, unsafe_allow_html=True)
                    st.success("🔊 텍스트를 읽기 시작합니다!")
                    st.info("💡 **팁**: 브라우저가 텍스트를 읽어줍니다. 소리가 나지 않으면 브라우저 설정을 확인하세요.")
            
            with col2:
                if st.button("⏹️ 중지", use_container_width=True):
                    st.markdown("""
                    <script>
                    stopSpeaking();
                    </script>
                    """, unsafe_allow_html=True)
                    st.info("음성 읽기가 중지되었습니다.")
            
            st.markdown("---")
            st.markdown("### 💡 TTS 사용 팁")
            st.markdown("""
            - 🎧 **헤드폰 사용**: 주변 환경이 시끄러울 때 헤드폰을 사용하세요
            - 📖 **따라 읽기**: 텍스트를 보면서 함께 읽으면 발음 연습에 도움이 됩니다
            - 🔄 **반복 학습**: 어려운 부분은 여러 번 들어보세요
            - 🐌 **속도 조절**: 처음에는 느리게, 익숙해지면 빠르게 읽어보세요
            """)
    
    with tab5:
        st.markdown("### 📊 학습 통계")
        
        # 텍스트 통계
        original_stats = get_text_stats(current_text)
        simplified_stats = get_text_stats(simplified_text)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📜 원문 통계")
            st.metric("문자 수", f"{original_stats['char_count']:,}")
            st.metric("단어 수", f"{original_stats['word_count']:,}")
            st.metric("문장 수", f"{original_stats['sentence_count']:,}")
            st.metric("문단 수", f"{original_stats['paragraph_count']:,}")
        
        with col2:
            st.markdown("#### ✨ 변환문 통계")
            st.metric(
                "문자 수", 
                f"{simplified_stats['char_count']:,}",
                delta=simplified_stats['char_count'] - original_stats['char_count']
            )
            st.metric(
                "단어 수", 
                f"{simplified_stats['word_count']:,}",
                delta=simplified_stats['word_count'] - original_stats['word_count']
            )
            st.metric(
                "문장 수", 
                f"{simplified_stats['sentence_count']:,}",
                delta=simplified_stats['sentence_count'] - original_stats['sentence_count']
            )
            st.metric(
                "문단 수", 
                f"{simplified_stats['paragraph_count']:,}",
                delta=simplified_stats['paragraph_count'] - original_stats['paragraph_count']
            )
        
        # 어휘 통계
        st.markdown("#### 📇 어휘 학습 통계")
        
        vocab_stats_col1, vocab_stats_col2, vocab_stats_col3 = st.columns(3)
        
        with vocab_stats_col1:
            st.metric("총 어휘 개수", len(vocab_cards))
        
        with vocab_stats_col2:
            pos_counts = {}
            for card in vocab_cards:
                pos = card.get('pos', 'unknown')
                pos_counts[pos] = pos_counts.get(pos, 0) + 1
            most_common_pos = max(pos_counts.items(), key=lambda x: x[1]) if pos_counts else ("없음", 0)
            st.metric("가장 많은 품사", f"{most_common_pos[0]} ({most_common_pos[1]}개)")
        
        with vocab_stats_col3:
            avg_word_length = sum(len(card['word']) for card in vocab_cards) / len(vocab_cards) if vocab_cards else 0
            st.metric("평균 단어 길이", f"{avg_word_length:.1f}자")
        
        # 품사별 분포 차트
        if pos_counts:
            st.markdown("#### 📈 품사별 분포")
            import pandas as pd
            
            pos_df = pd.DataFrame(list(pos_counts.items()), columns=['품사', '개수'])
            st.bar_chart(pos_df.set_index('품사'))

if __name__ == "__main__":
    main()