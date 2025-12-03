# 📚 Shakespeare Easy

AI 기반 영문 고전 학습 도구로, 사용자가 셰익스피어 등의 고전 원문을 업로드하면 쉬운 영어 재작성, 핵심 어휘 카드, 자동 퀴즈를 제공하여 단계적 학습을 지원하는 Streamlit 웹 앱입니다.

## 🌐 데모

> **배포된 앱**: [Shakespeare Easy 사용하기](https://your-app-url.streamlit.app)
>
> *배포 후 위 링크를 실제 URL로 업데이트하세요*

## 🎯 주요 기능

### 1. 📚 원문 업로드 및 쉬운 영어 변환
- **입력 방식**: 텍스트 직접 입력 또는 Project Gutenberg URL 붙여넣기
- **AI 변환**: Gemini API로 원문을 학습자 수준별(초급/중급/고급) 쉬운 영어로 재작성
- **결과 비교**: 원문과 변환문을 좌우 또는 상하 대조 형식으로 표시

### 2. 📇 핵심 어휘 카드
- **자동 추출**: 원문에서 어려운 어휘 5-20개 자동 선정
- **학습 지원**: 단어, 정의, 예문, 품사 정보 제공
- **다양한 형식**: 목록형, 카드형, 플래시카드형 학습 지원

### 3. 🎯 자동 퀴즈
- **AI 생성**: 텍스트 이해도와 어휘 지식을 테스트하는 객관식 문제 자동 생성
- **즉시 채점**: 실시간 정답 확인 및 해설 제공
- **학습 추적**: 점수 및 오답 분석으로 학습 진도 파악

## 🚀 시작하기

### 1. 환경 설정

```bash
# 1. 프로젝트 폴더로 이동
cd shakespeare-easy

# 2. 필요한 라이브러리 설치
pip install -r requirements.txt

# 3. Streamlit 앱 실행
streamlit run app.py
```

### 2. API 키 설정

1. [Google AI Studio](https://aistudio.google.com/) 접속
2. 'Get API key' 클릭
3. 새 프로젝트 생성 또는 기존 프로젝트 선택
4. API 키 생성 및 복사
5. 앱 실행 후 홈페이지에서 API 키 입력

### 3. 사용 방법

1. **📚 Upload**: 원문 텍스트 입력 후 난이도 선택하여 변환
2. **✏️ Study**: 원문/변환문 비교 학습 및 어휘 카드 학습
3. **🎯 Quiz**: 이해도 확인을 위한 자동 생성 퀴즈 풀이

## 📁 프로젝트 구조

```
shakespeare-easy/
├── app.py                 # 메인 앱 진입점
├── pages/                 # 멀티페이지 구조
│   ├── 1_📚_Upload.py      # 원문 업로드
│   ├── 2_✏️_Study.py       # 쉬운 영어 + 어휘 카드
│   └── 3_🎯_Quiz.py        # 퀴즈
├── utils/
│   ├── gemini_helper.py   # Gemini API 호출 로직
│   ├── file_manager.py    # JSON 저장/로드
│   └── text_processor.py  # 텍스트 전처리
├── data/                  # 사용자 학습 데이터
│   └── user_sessions/
├── .streamlit/
│   └── config.toml        # Streamlit 테마 설정
├── requirements.txt
└── README.md
```

## 🛠 기술 스택

- **Frontend**: Streamlit 1.51.0
- **AI API**: Google Gemini 2.0 Flash (google-genai 1.0.0)
- **데이터 처리**: pandas 2.1.0
- **환경 관리**: python-dotenv 1.0.0
- **데이터 저장**: JSON 파일 기반 (로컬 파일 시스템)

## 🎯 핵심 타겟

- **중·고등학생, 대학생**: 영문 고전 독해 능력 향상 희망자
- **영어/문학 교사**: 수업 자료 제작 시간 단축 필요자
- **자기주도 학습자**: 원서 읽기에 관심 있으나 고전 영어의 난이도에 막힌 사람

## 📋 사용 예시

### Project Gutenberg URL 예시
- 햄릿: `https://www.gutenberg.org/ebooks/1524`
- 로미오와 줄리엣: `https://www.gutenberg.org/ebooks/1513`
- 맥베스: `https://www.gutenberg.org/ebooks/1533`

### 지원 텍스트 형식
- 셰익스피어 작품
- 기타 고전 영문학
- 최소 50자 이상, 최대 50,000자 이하

## 🔧 주요 특징

### 보안 및 개인정보
- API 키는 세션에만 저장 (코드에 하드코딩 금지)
- 사용자 데이터는 로컬에만 저장
- 학습 세션은 JSON 파일로 백업 가능

### 사용자 친화적 인터페이스
- 직관적인 아이콘과 색상 사용
- 진행상황 실시간 표시
- 한국어 인터페이스 및 도움말

### 확장 가능한 설계
- 모듈화된 코드 구조
- 캐싱을 통한 성능 최적화
- 에러 처리 및 사용자 피드백

## 🚨 주의사항

1. **API 제한**: Gemini API의 무료 티어 한도에 유의
2. **텍스트 길이**: 너무 긴 텍스트는 여러 번에 나누어 처리
3. **인터넷 연결**: API 호출을 위해 안정적인 인터넷 연결 필요

## 🆘 문제 해결

### 일반적인 오류
- **API 키 오류**: Google AI Studio에서 키 재발급
- **텍스트 변환 실패**: 원문 길이 확인 및 재시도
- **퀴즈 생성 실패**: 어휘 카드가 충분한지 확인

### 성능 최적화
- 브라우저 캐시 정리 후 새로고침
- 텍스트 길이를 2000자 이하로 제한

## 🚀 Streamlit Cloud 배포

이 앱을 Streamlit Cloud에 배포하는 방법은 [DEPLOYMENT.md](DEPLOYMENT.md) 문서를 참고하세요.

### 간단 배포 가이드:

1. GitHub에 전체 프로젝트 업로드
2. [Streamlit Cloud](https://share.streamlit.io/) 접속
3. New app 클릭
4. 저장소 및 `app.py` 선택
5. Deploy 클릭

**필수 파일**: `app.py`, `requirements.txt`, `pages/`, `utils/` 폴더

상세한 배포 가이드는 [DEPLOYMENT.md](DEPLOYMENT.md)를 확인하세요.

## 📄 라이선스

이 프로젝트는 교육용 목적으로 제작되었습니다.

---

**🤖 AI 기반 영어 고전 학습의 새로운 경험을 시작해보세요!**