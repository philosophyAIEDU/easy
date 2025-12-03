import streamlit as st
import sys
import os
from datetime import datetime

# utils 모듈 import를 위한 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from utils.gemini_helper import generate_quiz
from utils.file_manager import get_session_list, load_session_data, save_session_data

def main():
    st.set_page_config(page_title="퀴즈", page_icon="🎯")
    
    st.title("🎯 이해도 확인 퀴즈")
    
    # API 키 확인
    if not st.session_state.get('api_key'):
        st.error("❌ API 키가 설정되지 않았습니다.")
        st.info("홈페이지에서 먼저 Gemini API 키를 설정해주세요.")
        return
    
    # 학습할 데이터 확인
    current_text = st.session_state.get('current_text', "")
    simplified_text = st.session_state.get('simplified_text', "")
    vocab_cards = st.session_state.get('vocab_cards', [])
    
    # 데이터가 없는 경우
    if not current_text or not simplified_text:
        st.warning("📚 퀴즈를 생성할 텍스트가 없습니다.")
        st.info("📚 Upload 페이지에서 텍스트를 업로드하거나 ✏️ Study 페이지에서 세션을 불러오세요.")
        return
    
    # 퀴즈 생성 설정
    if 'quiz_data' not in st.session_state or not st.session_state.quiz_data:
        st.markdown("### ⚙️ 퀴즈 설정")
        
        col1, col2 = st.columns(2)
        
        with col1:
            quiz_count = st.slider(
                "퀴즈 문제 수:",
                min_value=3,
                max_value=15,
                value=5,
                help="생성할 퀴즈 문제의 개수를 선택하세요."
            )
        
        with col2:
            quiz_type = st.selectbox(
                "퀴즈 유형:",
                ["종합 (독해 + 어휘)", "독해 중심", "어휘 중심"],
                help="퀴즈의 주요 초점을 선택하세요."
            )
        
        # 퀴즈 생성 버튼
        if st.button("🎯 퀴즈 생성하기", type="primary"):
            with st.spinner("AI가 퀴즈를 생성하고 있습니다..."):
                quiz_data = generate_quiz(
                    current_text,
                    simplified_text,
                    vocab_cards,
                    st.session_state.api_key,
                    quiz_count,
                    st.session_state.get('selected_model', 'gemini-2.0-flash-exp')
                )
                
                if quiz_data:
                    st.session_state.quiz_data = quiz_data
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_score = 0
                    
                    st.success(f"✅ {len(quiz_data)}개의 퀴즈가 생성되었습니다!")
                    st.rerun()
                else:
                    st.error("퀴즈 생성에 실패했습니다.")
        
        return
    
    # 퀴즈 실행
    quiz_data = st.session_state.quiz_data
    
    # 초기화
    if 'quiz_answers' not in st.session_state:
        st.session_state.quiz_answers = {}
    if 'quiz_submitted' not in st.session_state:
        st.session_state.quiz_submitted = False
    
    st.success(f"📝 총 {len(quiz_data)}문제가 준비되었습니다!")
    
    # 퀴즈 제출 전/후에 따른 화면 분리
    if not st.session_state.quiz_submitted:
        # 퀴즈 풀기 화면
        st.markdown("### 📝 문제를 풀어보세요")
        
        with st.form("quiz_form"):
            for i, question in enumerate(quiz_data):
                st.markdown(f"#### 문제 {i+1}")
                st.write(question['question'])
                
                # 객관식 선택지
                answer_key = f"question_{i}"
                selected_option = st.radio(
                    "답을 선택하세요:",
                    options=range(len(question['options'])),
                    format_func=lambda x: f"{chr(65+x)}. {question['options'][x]}",
                    key=answer_key,
                    index=None
                )
                
                st.session_state.quiz_answers[i] = selected_option
                st.markdown("---")
            
            # 제출 버튼
            submitted = st.form_submit_button("📊 답안 제출", type="primary")
            
            if submitted:
                # 모든 문제에 답했는지 확인
                unanswered = []
                for i in range(len(quiz_data)):
                    if st.session_state.quiz_answers.get(i) is None:
                        unanswered.append(i+1)
                
                if unanswered:
                    st.error(f"❌ 다음 문제에 답하지 않았습니다: {', '.join(map(str, unanswered))}")
                else:
                    # 채점
                    correct_count = 0
                    for i, question in enumerate(quiz_data):
                        user_answer = st.session_state.quiz_answers.get(i)
                        if user_answer == question['correct_answer']:
                            correct_count += 1
                    
                    st.session_state.quiz_score = correct_count
                    st.session_state.quiz_submitted = True
                    
                    # 세션에 퀴즈 결과 저장
                    if 'current_session_id' in st.session_state:
                        session_data = load_session_data(st.session_state.current_session_id)
                        session_data['quiz_results'] = {
                            'score': correct_count,
                            'total': len(quiz_data),
                            'answers': st.session_state.quiz_answers,
                            'quiz_data': quiz_data
                        }
                        save_session_data(st.session_state.current_session_id, session_data)
                    
                    st.success("✅ 답안이 제출되었습니다!")
                    st.rerun()
    
    else:
        # 결과 화면
        total_questions = len(quiz_data)
        correct_count = st.session_state.quiz_score
        score_percentage = (correct_count / total_questions) * 100
        
        # 점수 표시
        st.markdown("### 📊 퀴즈 결과")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("맞힌 문제", f"{correct_count} / {total_questions}")
        
        with col2:
            st.metric("정답률", f"{score_percentage:.1f}%")
        
        with col3:
            if score_percentage >= 80:
                grade = "🏆 우수"
                grade_color = "success"
            elif score_percentage >= 60:
                grade = "👍 양호"
                grade_color = "info"
            else:
                grade = "📚 더 공부 필요"
                grade_color = "warning"
            
            st.metric("평가", grade)
        
        # 성과 메시지
        if score_percentage >= 80:
            st.balloons()
            st.success("🎉 훌륭한 성과입니다! 텍스트를 잘 이해하셨네요.")
        elif score_percentage >= 60:
            st.info("👍 좋은 성과입니다! 조금 더 학습하면 더 좋을 것 같아요.")
        else:
            st.warning("📚 더 많은 학습이 필요합니다. ✏️ Study 페이지에서 다시 공부해보세요.")
        
        # 상세 결과
        st.markdown("### 📝 상세 결과")
        
        for i, question in enumerate(quiz_data):
            user_answer = st.session_state.quiz_answers.get(i)
            correct_answer = question['correct_answer']
            is_correct = user_answer == correct_answer
            
            # 문제별 결과 표시
            with st.expander(
                f"문제 {i+1} {'✅' if is_correct else '❌'} - {question['question'][:50]}...", 
                expanded=not is_correct
            ):
                st.write(f"**문제:** {question['question']}")
                
                st.write("**선택지:**")
                for j, option in enumerate(question['options']):
                    if j == correct_answer:
                        st.write(f"✅ {chr(65+j)}. {option} (정답)")
                    elif j == user_answer:
                        st.write(f"❌ {chr(65+j)}. {option} (당신의 답)")
                    else:
                        st.write(f"　 {chr(65+j)}. {option}")
                
                if 'explanation' in question:
                    st.write(f"**해설:** {question['explanation']}")
        
        # 다시 풀기 버튼
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 다시 풀기"):
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_score = 0
                st.rerun()
        
        with col2:
            if st.button("🆕 새 퀴즈 생성"):
                st.session_state.quiz_data = []
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_score = 0
                st.rerun()
        
        # 결과 다운로드
        st.markdown("---")
        
        # 결과 데이터 준비
        result_data = {
            "quiz_score": correct_count,
            "total_questions": total_questions,
            "score_percentage": score_percentage,
            "grade": grade,
            "quiz_data": quiz_data,
            "user_answers": st.session_state.quiz_answers,
            "timestamp": datetime.now().isoformat()
        }
        
        import json
        result_json = json.dumps(result_data, ensure_ascii=False, indent=2)
        
        if st.download_button(
            "📊 퀴즈 결과 다운로드 (JSON)",
            result_json,
            file_name=f"quiz_result_{correct_count}_{total_questions}.json",
            mime="application/json"
        ):
            st.success("퀴즈 결과가 다운로드되었습니다!")

if __name__ == "__main__":
    main()