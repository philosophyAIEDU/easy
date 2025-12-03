"""파일 저장 및 로드를 담당하는 모듈"""

import json
import os
from datetime import datetime
import streamlit as st


def create_session_id() -> str:
    """세션 ID 생성"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def ensure_data_directory():
    """데이터 디렉토리 확인 및 생성"""
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "user_sessions")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


def save_session_data(session_id: str, data: dict) -> bool:
    """
    세션 데이터를 JSON 파일로 저장
    
    Args:
        session_id (str): 세션 ID
        data (dict): 저장할 데이터
        
    Returns:
        bool: 저장 성공 여부
    """
    try:
        data_dir = ensure_data_directory()
        file_path = os.path.join(data_dir, f"{session_id}.json")
        
        # 메타데이터 추가
        save_data = {
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            **data
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        
        return True
        
    except Exception as e:
        st.error(f"데이터 저장 중 오류가 발생했습니다: {str(e)}")
        return False


def load_session_data(session_id: str) -> dict:
    """
    세션 데이터를 JSON 파일에서 로드
    
    Args:
        session_id (str): 세션 ID
        
    Returns:
        dict: 로드된 데이터 (실패시 빈 딕셔너리)
    """
    try:
        data_dir = ensure_data_directory()
        file_path = os.path.join(data_dir, f"{session_id}.json")
        
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return {}
        
    except Exception as e:
        st.error(f"데이터 로드 중 오류가 발생했습니다: {str(e)}")
        return {}


def get_session_list() -> list:
    """
    저장된 세션 목록 반환
    
    Returns:
        list: 세션 파일 목록 (최신순)
    """
    try:
        data_dir = ensure_data_directory()
        session_files = []
        
        for filename in os.listdir(data_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(data_dir, filename)
                session_files.append({
                    'session_id': filename.replace('.json', ''),
                    'modified_time': os.path.getmtime(file_path),
                    'file_path': file_path
                })
        
        # 수정시간 기준 내림차순 정렬
        session_files.sort(key=lambda x: x['modified_time'], reverse=True)
        return session_files
        
    except Exception as e:
        st.error(f"세션 목록 조회 중 오류가 발생했습니다: {str(e)}")
        return []


def export_session_json(data: dict) -> str:
    """
    세션 데이터를 JSON 문자열로 변환 (다운로드용)
    
    Args:
        data (dict): 내보낼 데이터
        
    Returns:
        str: JSON 문자열
    """
    try:
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "app_version": "1.0.0",
            **data
        }
        
        return json.dumps(export_data, ensure_ascii=False, indent=2)
        
    except Exception as e:
        st.error(f"데이터 내보내기 중 오류가 발생했습니다: {str(e)}")
        return "{}"


def import_session_json(json_string: str) -> dict:
    """
    JSON 문자열에서 세션 데이터 가져오기
    
    Args:
        json_string (str): JSON 문자열
        
    Returns:
        dict: 가져온 데이터 (실패시 빈 딕셔너리)
    """
    try:
        return json.loads(json_string)
        
    except Exception as e:
        st.error(f"데이터 가져오기 중 오류가 발생했습니다: {str(e)}")
        return {}


def delete_session(session_id: str) -> bool:
    """
    세션 파일 삭제
    
    Args:
        session_id (str): 삭제할 세션 ID
        
    Returns:
        bool: 삭제 성공 여부
    """
    try:
        data_dir = ensure_data_directory()
        file_path = os.path.join(data_dir, f"{session_id}.json")
        
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        
        return False
        
    except Exception as e:
        st.error(f"세션 삭제 중 오류가 발생했습니다: {str(e)}")
        return False