"""Gemini API 호출 로직을 담당하는 모듈"""

import streamlit as st
from google import genai
from google.genai import types


@st.cache_data
def simplify_text(original_text: str, level: str, api_key: str, model: str = 'gemini-2.0-flash-exp') -> str:
    """
    원문을 쉬운 영어로 변환하는 함수
    
    Args:
        original_text (str): 원본 텍스트
        level (str): 난이도 ('초급', '중급', '고급')
        api_key (str): Gemini API 키
        model (str): 사용할 Gemini 모델
        
    Returns:
        str: 변환된 텍스트
    """
    try:
        # Gemini 클라이언트 초기화
        client = genai.Client(api_key=api_key)
        
        # 난이도별 프롬프트 설정
        level_prompts = {
            '초급': "Please rewrite this text in very simple English suitable for beginners. Use common words, short sentences, and basic grammar.",
            '중급': "Please rewrite this text in moderately simple English suitable for intermediate learners. Use clear vocabulary and sentence structures.",
            '고급': "Please rewrite this text in modern English while maintaining literary quality. Make it accessible but preserve the depth of meaning."
        }
        
        prompt = f"""{level_prompts[level]}

Original text:
{original_text}

Simplified text:"""
        
        # Gemini API 호출
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,  # 일관성 있는 출력
                max_output_tokens=2048
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        st.error(f"텍스트 변환 중 오류가 발생했습니다: {str(e)}")
        return ""


@st.cache_data
def extract_vocabulary(original_text: str, api_key: str, count: int = 10, model: str = 'gemini-2.0-flash-exp') -> list:
    """
    원문에서 핵심 어휘를 추출하는 함수
    
    Args:
        original_text (str): 원본 텍스트
        api_key (str): Gemini API 키
        count (int): 추출할 단어 개수
        model (str): 사용할 Gemini 모델
        
    Returns:
        list: 어휘 카드 리스트 (단어, 정의, 예문, 품사)
    """
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""Extract {count} difficult or important vocabulary words from this text. For each word, provide:
1. The word
2. Pronunciation in IPA (International Phonetic Alphabet)
3. Simple definition
4. Example sentence using the word
5. Part of speech

Format as JSON array like this:
[
  {{
    "word": "example",
    "pronunciation": "/ɪɡˈzæmpəl/",
    "definition": "a thing characteristic of its kind or illustrating a general rule",
    "example": "This is a good example of classical literature.",
    "pos": "noun"
  }}
]

Text to analyze:
{original_text}"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=1500
            )
        )
        
        # JSON 파싱 시도
        import json
        vocab_text = response.text.strip()
        
        # 코드 블록 제거 (```json ... ``` 형식)
        if vocab_text.startswith('```'):
            vocab_text = vocab_text.split('\n', 1)[1]
        if vocab_text.endswith('```'):
            vocab_text = vocab_text.rsplit('\n', 1)[0]
        
        vocab_data = json.loads(vocab_text)
        return vocab_data
        
    except Exception as e:
        st.error(f"어휘 추출 중 오류가 발생했습니다: {str(e)}")
        # 기본 어휘 카드 반환
        return [
            {
                "word": "vocabulary",
                "pronunciation": "/vəˈkæbjəˌleri/",
                "definition": "the body of words used in a particular language",
                "example": "Shakespeare used rich vocabulary in his works.",
                "pos": "noun"
            }
        ]


@st.cache_data
def generate_quiz(original_text: str, simplified_text: str, vocab_cards: list, api_key: str, count: int = 5, model: str = 'gemini-2.0-flash-exp') -> list:
    """
    텍스트와 어휘를 바탕으로 퀴즈를 생성하는 함수
    
    Args:
        original_text (str): 원본 텍스트
        simplified_text (str): 변환된 텍스트
        vocab_cards (list): 어휘 카드 리스트
        api_key (str): Gemini API 키
        count (int): 문제 개수
        model (str): 사용할 Gemini 모델
        
    Returns:
        list: 퀴즈 문제 리스트
    """
    try:
        client = genai.Client(api_key=api_key)
        
        # 어휘 정보를 문자열로 변환
        vocab_info = "\n".join([f"- {card['word']}: {card['definition']}" for card in vocab_cards])
        
        prompt = f"""Create {count} multiple choice quiz questions based on this text and vocabulary.
Each question should test comprehension or vocabulary knowledge.

Format as JSON array:
[
  {{
    "question": "What is the main theme of this passage?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": 0,
    "explanation": "Brief explanation of why this is correct"
  }}
]

Original text:
{original_text}

Simplified text:
{simplified_text}

Key vocabulary:
{vocab_info}"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=2000
            )
        )
        
        # JSON 파싱
        import json
        quiz_text = response.text.strip()
        
        # 코드 블록 제거
        if quiz_text.startswith('```'):
            quiz_text = quiz_text.split('\n', 1)[1]
        if quiz_text.endswith('```'):
            quiz_text = quiz_text.rsplit('\n', 1)[0]
        
        quiz_data = json.loads(quiz_text)
        return quiz_data
        
    except Exception as e:
        st.error(f"퀴즈 생성 중 오류가 발생했습니다: {str(e)}")
        # 기본 퀴즈 반환
        return [
            {
                "question": "What is the purpose of studying classical literature?",
                "options": ["Entertainment only", "Historical understanding", "Language learning", "All of the above"],
                "correct_answer": 3,
                "explanation": "Classical literature serves multiple purposes including entertainment, historical understanding, and language learning."
            }
        ]


def ask_question_about_text(question: str, original_text: str, simplified_text: str, api_key: str, model: str = 'gemini-2.0-flash-exp') -> str:
    """
    텍스트에 대한 질문에 답변하는 함수
    
    Args:
        question (str): 사용자의 질문
        original_text (str): 원본 텍스트
        simplified_text (str): 변환된 텍스트
        api_key (str): Gemini API 키
        model (str): 사용할 Gemini 모델
        
    Returns:
        str: AI 교수의 답변
    """
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""You are a friendly and knowledgeable English literature professor. 
A student is reading a classical text and has a question about it.

Please answer the student's question based on the provided text. Your answer should:
- Be clear and educational
- Reference specific parts of the text when relevant
- Help the student understand both the content and language
- Be encouraging and supportive

Original text:
{original_text}

Simplified version:
{simplified_text}

Student's question: {question}

Professor's answer:"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,  # 자연스러운 대화를 위해 높은 온도
                max_output_tokens=1000
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        return f"죄송합니다. 답변을 생성하는 중 오류가 발생했습니다: {str(e)}"


def summarize_text(original_text: str, api_key: str, model: str = 'gemini-2.0-flash-exp') -> str:
    """
    텍스트 요약 함수
    
    Args:
        original_text (str): 원본 텍스트
        api_key (str): Gemini API 키
        model (str): 사용할 Gemini 모델
        
    Returns:
        str: 요약된 텍스트
    """
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""Please provide a concise summary of this text, including:
1. Main plot/events (3-4 sentences)
2. Key themes
3. Important characters or elements mentioned

Text:
{original_text}

Summary:"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.5,
                max_output_tokens=800
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        return f"요약 생성 중 오류가 발생했습니다: {str(e)}"


def analyze_characters(original_text: str, api_key: str, model: str = 'gemini-2.0-flash-exp') -> str:
    """
    등장인물 분석 함수
    
    Args:
        original_text (str): 원본 텍스트
        api_key (str): Gemini API 키
        model (str): 사용할 Gemini 모델
        
    Returns:
        str: 등장인물 분석
    """
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""Analyze the main characters in this text. For each character, provide:
1. Name
2. Role in the story
3. Key characteristics or traits
4. Significant actions or quotes

Format the response clearly with bullet points or sections for each character.

Text:
{original_text}

Character Analysis:"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.5,
                max_output_tokens=1000
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        return f"등장인물 분석 중 오류가 발생했습니다: {str(e)}"


def analyze_literary_devices(original_text: str, api_key: str, model: str = 'gemini-2.0-flash-exp') -> str:
    """
    문학적 기법 분석 함수
    
    Args:
        original_text (str): 원본 텍스트
        api_key (str): Gemini API 키
        model (str): 사용할 Gemini 모델
        
    Returns:
        str: 문학적 기법 분석
    """
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""Identify and explain the literary devices used in this text, such as:
- Metaphors and similes
- Imagery
- Symbolism
- Alliteration or other sound devices
- Irony
- Foreshadowing
- Any other notable techniques

For each device, provide examples from the text and explain their effect.

Text:
{original_text}

Literary Devices Analysis:"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.6,
                max_output_tokens=1200
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        return f"문학적 기법 분석 중 오류가 발생했습니다: {str(e)}"


def get_historical_context(original_text: str, api_key: str, model: str = 'gemini-2.0-flash-exp') -> str:
    """
    역사적/문화적 맥락 설명 함수
    
    Args:
        original_text (str): 원본 텍스트
        api_key (str): Gemini API 키
        model (str): 사용할 Gemini 모델
        
    Returns:
        str: 역사적 맥락 설명
    """
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""Provide historical and cultural context for this text, including:
1. The time period and setting
2. Social and cultural norms of that era
3. Historical events or context relevant to understanding the text
4. How contemporary readers might have understood it differently than modern readers

Text:
{original_text}

Historical and Cultural Context:"""
        
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.5,
                max_output_tokens=1000
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        return f"역사적 맥락 분석 중 오류가 발생했습니다: {str(e)}"