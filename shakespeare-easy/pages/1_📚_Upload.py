import streamlit as st
import sys
import os

# utils 모듈 import를 위한 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from utils.gemini_helper import simplify_text, extract_vocabulary
from utils.text_processor import (
    clean_text, is_valid_url, extract_text_from_url, 
    get_text_stats, validate_text_input, extract_text_from_file,
    split_text_into_chunks
)
from utils.file_manager import create_session_id, save_session_data

def main():
    st.set_page_config(page_title="원문 업로드", page_icon="📚")
    
    st.title("📚 원문 업로드 및 변환")
    
    # API 키 확인
    if not st.session_state.get('api_key'):
        st.error("❌ API 키가 설정되지 않았습니다.")
        st.info("홈페이지에서 먼저 Gemini API 키를 설정해주세요.")
        return
    
    # 입력 방식 선택
    st.subheader("📝 텍스트 입력 방식 선택")
    input_method = st.radio(
        "입력 방식을 선택하세요:",
        ["직접 입력", "파일 업로드", "URL에서 가져오기"],
        horizontal=True
    )
    
    text_input = ""
    
    if input_method == "직접 입력":
        st.markdown("### ✍️ 텍스트 직접 입력")
        st.info("💡 **팁**: 50,000자가 넘는 긴 텍스트는 자동으로 여러 부분으로 나뉘어 처리됩니다!")
        text_input = st.text_area(
            "셰익스피어 등의 고전 텍스트를 붙여넣으세요:",
            height=300,
            help="긴 텍스트도 입력 가능합니다. 자동으로 적절한 크기로 나뉩니다.",
            placeholder="To be, or not to be, that is the question..."
        )
    
    elif input_method == "파일 업로드":
        st.markdown("### 📁 파일 업로드")
        st.info("💡 **팁**: 50,000자가 넘는 긴 텍스트는 자동으로 여러 부분으로 나뉘어 처리됩니다!")
        uploaded_file = st.file_uploader(
            "텍스트 파일(.txt) 또는 PDF 파일(.pdf)을 업로드하세요:",
            type=['txt', 'pdf'],
            help="긴 파일도 업로드 가능합니다. 자동으로 적절한 크기로 나뉩니다."
        )
        
        if uploaded_file is not None:
            with st.spinner("파일에서 텍스트를 추출하는 중..."):
                text_input = extract_text_from_file(uploaded_file)
                
            if text_input:
                st.success(f"✅ 파일에서 텍스트를 성공적으로 추출했습니다! ({uploaded_file.name})")
                # 추출한 텍스트 미리보기
                with st.expander("📖 추출된 텍스트 미리보기", expanded=False):
                    st.text_area(
                        "처음 1000자:",
                        text_input[:1000] + ("..." if len(text_input) > 1000 else ""),
                        height=200,
                        disabled=True,
                        key="file_preview"
                    )
            else:
                st.error("파일에서 텍스트를 추출할 수 없습니다.")
        
    else:  # URL에서 가져오기
        st.markdown("### 🔗 URL에서 텍스트 가져오기")
        st.info("💡 **팁**: 50,000자가 넘는 긴 텍스트는 자동으로 여러 부분으로 나뉘어 처리됩니다!")
        url_input = st.text_input(
            "Project Gutenberg URL 또는 텍스트 URL을 입력하세요:",
            help="예: https://www.gutenberg.org/ebooks/1524 (셰익스피어 햄릿)",
            placeholder="https://www.gutenberg.org/ebooks/1524"
        )
        
        if url_input and st.button("URL에서 텍스트 가져오기"):
            if is_valid_url(url_input):
                with st.spinner("URL에서 텍스트를 가져오는 중..."):
                    text_input = extract_text_from_url(url_input)
                    
                if text_input:
                    st.success("✅ 텍스트를 성공적으로 가져왔습니다!")
                    # 가져온 텍스트 미리보기
                    st.text_area(
                        "가져온 텍스트 미리보기:",
                        text_input[:1000] + ("..." if len(text_input) > 1000 else ""),
                        height=200,
                        disabled=True
                    )
                else:
                    st.error("텍스트를 가져올 수 없습니다.")
                    text_input = ""
            else:
                st.error("유효하지 않은 URL입니다.")
    
    # 텍스트 유효성 검사 및 통계
    if text_input:
        # 기본 유효성 검사 (최소 길이)
        if not text_input.strip():
            st.error("❌ 텍스트를 입력해주세요.")
            return
        
        if len(text_input.strip()) < 50:
            st.error("❌ 최소 50자 이상의 텍스트를 입력해주세요.")
            return
        
        # 텍스트 통계 표시
        stats = get_text_stats(text_input)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("문자 수", f"{stats['char_count']:,}")
        with col2:
            st.metric("단어 수", f"{stats['word_count']:,}")
        with col3:
            st.metric("문장 수", f"{stats['sentence_count']:,}")
        with col4:
            st.metric("문단 수", f"{stats['paragraph_count']:,}")
        
        # 긴 텍스트 처리
        text_chunks = []
        selected_text = text_input
        
        if len(text_input) > 50000:
            st.warning(f"⚠️ 텍스트가 50,000자를 초과합니다 ({len(text_input):,}자). 텍스트를 나누어 처리합니다.")
            
            # 텍스트를 청크로 나누기
            text_chunks = split_text_into_chunks(text_input, max_chars=45000)
            
            st.info(f"📚 텍스트가 {len(text_chunks)}개의 부분으로 나뉘었습니다.")
            
            # 청크 선택 옵션
            chunk_option = st.radio(
                "처리 방식을 선택하세요:",
                ["특정 부분만 선택", "처음부터 순차적으로 처리"],
                horizontal=True,
                help="특정 부분만 선택하면 원하는 부분만 변환하고, 순차 처리를 선택하면 처음 부분부터 처리합니다."
            )
            
            if chunk_option == "특정 부분만 선택":
                # 청크 선택
                chunk_index = st.selectbox(
                    "처리할 부분을 선택하세요:",
                    range(len(text_chunks)),
                    format_func=lambda x: f"부분 {x+1} / {len(text_chunks)} ({len(text_chunks[x]):,}자)"
                )
                
                selected_text = text_chunks[chunk_index]
                
                # 선택한 청크 미리보기
                with st.expander(f"📖 선택한 부분 미리보기 (부분 {chunk_index+1})", expanded=False):
                    st.text_area(
                        "처음 500자:",
                        selected_text[:500] + ("..." if len(selected_text) > 500 else ""),
                        height=150,
                        disabled=True,
                        key=f"chunk_preview_{chunk_index}"
                    )
            else:
                # 첫 번째 청크 사용
                selected_text = text_chunks[0]
                st.info(f"📝 첫 번째 부분 (1/{len(text_chunks)})을 처리합니다. ({len(selected_text):,}자)")
                
                with st.expander("📖 처리할 텍스트 미리보기", expanded=False):
                    st.text_area(
                        "처음 500자:",
                        selected_text[:500] + ("..." if len(selected_text) > 500 else ""),
                        height=150,
                        disabled=True,
                        key="first_chunk_preview"
                    )
        
        # 최종 선택된 텍스트로 업데이트
        text_input = selected_text
        
        # 난이도 선택 및 변환
        st.markdown("### ⚙️ 변환 설정")
        
        col1, col2 = st.columns(2)
        with col1:
            difficulty_level = st.selectbox(
                "변환 난이도를 선택하세요:",
                ["초급", "중급", "고급"],
                index=1,
                help="초급: 매우 간단한 영어 / 중급: 적당한 수준 / 고급: 현대적이지만 격조있는 영어"
            )
        
        with col2:
            vocab_count = st.slider(
                "추출할 어휘 개수:",
                min_value=5,
                max_value=20,
                value=10,
                help="핵심 어휘로 학습할 단어의 개수를 선택하세요."
            )
        
        # 변환 실행
        if st.button("🚀 텍스트 변환 시작", type="primary"):
            # 진행상황 표시
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # 1단계: 텍스트 정리
                status_text.text("1/3 텍스트 정리 중...")
                progress_bar.progress(10)
                cleaned_text = clean_text(text_input)
                
                # 2단계: 쉬운 영어 변환
                status_text.text("2/3 쉬운 영어로 변환 중...")
                progress_bar.progress(40)
                simplified_text = simplify_text(
                    cleaned_text, 
                    difficulty_level, 
                    st.session_state.api_key,
                    st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                )
                
                if not simplified_text:
                    st.error("텍스트 변환에 실패했습니다.")
                    return
                
                # 3단계: 어휘 추출
                status_text.text("3/3 핵심 어휘 추출 중...")
                progress_bar.progress(70)
                vocab_cards = extract_vocabulary(
                    cleaned_text, 
                    st.session_state.api_key, 
                    vocab_count,
                    st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                )
                
                progress_bar.progress(100)
                status_text.text("✅ 변환 완료!")
                
                # 세션 상태에 저장
                st.session_state.current_text = cleaned_text
                st.session_state.simplified_text = simplified_text
                st.session_state.vocab_cards = vocab_cards
                st.session_state.difficulty_level = difficulty_level
                
                # 파일로도 저장
                session_id = create_session_id()
                session_data = {
                    "original_text": cleaned_text,
                    "simplified_text": simplified_text,
                    "vocab_cards": vocab_cards,
                    "difficulty_level": difficulty_level,
                    "vocab_count": vocab_count
                }
                
                if save_session_data(session_id, session_data):
                    st.session_state.current_session_id = session_id
                
                # 성공 메시지
                st.success("🎉 변환이 완료되었습니다!")
                st.info("✏️ Study 페이지로 이동하여 결과를 확인하세요.")
                
                # 결과 미리보기
                st.markdown("### 📖 변환 결과 미리보기")
                
                with st.expander("원문 (처음 500자)", expanded=False):
                    st.text(cleaned_text[:500] + ("..." if len(cleaned_text) > 500 else ""))
                
                with st.expander("변환문 (처음 500자)", expanded=False):
                    st.text(simplified_text[:500] + ("..." if len(simplified_text) > 500 else ""))
                
                with st.expander(f"추출된 어휘 ({len(vocab_cards)}개)", expanded=False):
                    for i, card in enumerate(vocab_cards[:3]):  # 처음 3개만 미리보기
                        st.markdown(f"**{i+1}. {card['word']}** ({card['pos']})")
                        st.markdown(f"- {card['definition']}")
                    if len(vocab_cards) > 3:
                        st.markdown("...")
                
            except Exception as e:
                st.error(f"변환 중 오류가 발생했습니다: {str(e)}")
                progress_bar.empty()
                status_text.empty()

if __name__ == "__main__":
    main()