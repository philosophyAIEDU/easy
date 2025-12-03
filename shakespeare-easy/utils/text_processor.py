"""텍스트 전처리 및 분석을 담당하는 모듈"""

import re
import streamlit as st
from urllib.parse import urlparse
import requests
import PyPDF2
import io


def clean_text(text: str) -> str:
    """
    텍스트 정리 함수
    
    Args:
        text (str): 원본 텍스트
        
    Returns:
        str: 정리된 텍스트
    """
    if not text:
        return ""
    
    # 여러 공백을 하나로 통일
    text = re.sub(r'\s+', ' ', text)
    
    # 앞뒤 공백 제거
    text = text.strip()
    
    return text


def is_valid_url(url: str) -> bool:
    """
    유효한 URL인지 확인
    
    Args:
        url (str): 확인할 URL
        
    Returns:
        bool: 유효성 여부
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def extract_text_from_url(url: str) -> str:
    """
    URL에서 텍스트 추출 (Project Gutenberg 등)
    
    Args:
        url (str): 텍스트를 추출할 URL
        
    Returns:
        str: 추출된 텍스트 (실패시 빈 문자열)
    """
    try:
        # Project Gutenberg URL 처리
        if "gutenberg.org" in url:
            # HTML 페이지 URL을 텍스트 URL로 변환
            if "/ebooks/" in url:
                ebook_id = re.search(r'/ebooks/(\d+)', url)
                if ebook_id:
                    text_url = f"https://www.gutenberg.org/files/{ebook_id.group(1)}/{ebook_id.group(1)}-0.txt"
                    url = text_url
        
        # HTTP 요청으로 텍스트 가져오기
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # 텍스트 인코딩 처리
        response.encoding = response.apparent_encoding
        text = response.text
        
        # Project Gutenberg 특수 처리
        if "gutenberg.org" in url:
            text = clean_gutenberg_text(text)
        
        return clean_text(text)
        
    except Exception as e:
        st.error(f"URL에서 텍스트를 가져오는 중 오류가 발생했습니다: {str(e)}")
        return ""


def clean_gutenberg_text(text: str) -> str:
    """
    Project Gutenberg 텍스트 정리
    
    Args:
        text (str): 원본 텍스트
        
    Returns:
        str: 정리된 텍스트
    """
    # Project Gutenberg 시작 마커 찾기
    start_markers = [
        "*** START OF THE PROJECT GUTENBERG EBOOK",
        "*** START OF THIS PROJECT GUTENBERG EBOOK",
        "*END*THE SMALL PRINT!"
    ]
    
    start_pos = 0
    for marker in start_markers:
        pos = text.find(marker)
        if pos != -1:
            # 마커 다음 줄부터 시작
            start_pos = text.find('\n', pos) + 1
            break
    
    # 종료 마커 찾기
    end_markers = [
        "*** END OF THE PROJECT GUTENBERG EBOOK",
        "*** END OF THIS PROJECT GUTENBERG EBOOK",
        "End of the Project Gutenberg EBook"
    ]
    
    end_pos = len(text)
    for marker in end_markers:
        pos = text.find(marker)
        if pos != -1:
            end_pos = pos
            break
    
    # 본문 추출
    if start_pos < end_pos:
        text = text[start_pos:end_pos]
    
    return text.strip()


def get_text_stats(text: str) -> dict:
    """
    텍스트 통계 정보 반환
    
    Args:
        text (str): 분석할 텍스트
        
    Returns:
        dict: 통계 정보
    """
    if not text:
        return {
            'char_count': 0,
            'word_count': 0,
            'sentence_count': 0,
            'paragraph_count': 0
        }
    
    # 문자 수 (공백 포함)
    char_count = len(text)
    
    # 단어 수
    words = text.split()
    word_count = len(words)
    
    # 문장 수 (간단한 추정)
    sentences = re.split(r'[.!?]+', text)
    sentence_count = len([s for s in sentences if s.strip()])
    
    # 문단 수
    paragraphs = text.split('\n\n')
    paragraph_count = len([p for p in paragraphs if p.strip()])
    
    return {
        'char_count': char_count,
        'word_count': word_count,
        'sentence_count': sentence_count,
        'paragraph_count': paragraph_count
    }


def split_text_into_chunks(text: str, max_chars: int = 2000) -> list:
    """
    긴 텍스트를 청크로 분할
    
    Args:
        text (str): 분할할 텍스트
        max_chars (int): 청크당 최대 문자 수
        
    Returns:
        list: 텍스트 청크 리스트
    """
    if len(text) <= max_chars:
        return [text]
    
    chunks = []
    current_chunk = ""
    
    # 문단별로 분할
    paragraphs = text.split('\n\n')
    
    for paragraph in paragraphs:
        # 현재 청크에 추가해도 제한을 넘지 않는 경우
        if len(current_chunk) + len(paragraph) <= max_chars:
            if current_chunk:
                current_chunk += '\n\n' + paragraph
            else:
                current_chunk = paragraph
        else:
            # 현재 청크가 비어있지 않으면 저장
            if current_chunk:
                chunks.append(current_chunk)
            
            # 문단 자체가 너무 긴 경우 문장별로 분할
            if len(paragraph) > max_chars:
                sentences = re.split(r'(?<=[.!?])\s+', paragraph)
                current_chunk = ""
                
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) <= max_chars:
                        if current_chunk:
                            current_chunk += ' ' + sentence
                        else:
                            current_chunk = sentence
                    else:
                        if current_chunk:
                            chunks.append(current_chunk)
                        current_chunk = sentence
            else:
                current_chunk = paragraph
    
    # 마지막 청크 추가
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks


def validate_text_input(text: str) -> tuple:
    """
    텍스트 입력 유효성 검사
    
    Args:
        text (str): 검사할 텍스트
        
    Returns:
        tuple: (유효성, 오류 메시지)
    """
    if not text or not text.strip():
        return False, "텍스트를 입력해주세요."
    
    # 최소 길이 검사
    if len(text.strip()) < 50:
        return False, "최소 50자 이상의 텍스트를 입력해주세요."
    
    # 최대 길이 검사 (Gemini API 제한 고려)
    if len(text) > 50000:
        return False, "텍스트가 너무 깁니다. 50,000자 이하로 입력해주세요."
    
    return True, ""


def extract_text_from_txt(uploaded_file) -> str:
    """
    텍스트 파일에서 텍스트 추출
    
    Args:
        uploaded_file: Streamlit UploadedFile 객체
        
    Returns:
        str: 추출된 텍스트
    """
    try:
        # 바이트 데이터를 문자열로 디코딩
        text = uploaded_file.read().decode('utf-8')
        return clean_text(text)
    except UnicodeDecodeError:
        # UTF-8 실패시 다른 인코딩 시도
        try:
            uploaded_file.seek(0)
            text = uploaded_file.read().decode('latin-1')
            return clean_text(text)
        except Exception as e:
            st.error(f"파일 읽기 오류: {str(e)}")
            return ""
    except Exception as e:
        st.error(f"파일 읽기 오류: {str(e)}")
        return ""


def extract_text_from_pdf(uploaded_file) -> str:
    """
    PDF 파일에서 텍스트 추출
    
    Args:
        uploaded_file: Streamlit UploadedFile 객체
        
    Returns:
        str: 추출된 텍스트
    """
    try:
        # 바이트 데이터를 BytesIO 객체로 변환
        pdf_file = io.BytesIO(uploaded_file.read())
        
        # PDF 리더 생성
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        # 모든 페이지에서 텍스트 추출
        text = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text() + "\n\n"
        
        if not text.strip():
            st.error("PDF에서 텍스트를 추출할 수 없습니다. 이미지 기반 PDF는 지원되지 않습니다.")
            return ""
        
        return clean_text(text)
        
    except Exception as e:
        st.error(f"PDF 읽기 오류: {str(e)}")
        return ""


def extract_text_from_file(uploaded_file) -> str:
    """
    업로드된 파일에서 텍스트 추출 (통합 함수)
    
    Args:
        uploaded_file: Streamlit UploadedFile 객체
        
    Returns:
        str: 추출된 텍스트
    """
    if uploaded_file is None:
        return ""
    
    file_type = uploaded_file.type
    file_name = uploaded_file.name.lower()
    
    # 파일 타입에 따라 적절한 함수 호출
    if file_type == "text/plain" or file_name.endswith('.txt'):
        return extract_text_from_txt(uploaded_file)
    elif file_type == "application/pdf" or file_name.endswith('.pdf'):
        return extract_text_from_pdf(uploaded_file)
    else:
        st.error(f"지원되지 않는 파일 형식입니다: {file_type}")
        return ""