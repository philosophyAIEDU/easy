# 🚀 Shakespeare Easy - Streamlit Cloud 배포 가이드

## 📋 배포에 필요한 파일들

Streamlit Cloud에 배포하려면 **전체 프로젝트 구조**를 GitHub에 업로드해야 합니다.

### 필수 파일 및 폴더:

```
shakespeare-easy/
├── app.py                    # ✅ 메인 앱 파일 (필수)
├── requirements.txt          # ✅ 의존성 패키지 목록 (필수)
├── pages/                    # ✅ 멀티페이지 구조 (필수)
│   ├── 1_📚_Upload.py
│   ├── 2_✏️_Study.py
│   └── 3_🎯_Quiz.py
├── utils/                    # ✅ 유틸리티 모듈 (필수)
│   ├── gemini_helper.py
│   ├── file_manager.py
│   └── text_processor.py
├── .streamlit/               # ⚙️ 설정 파일 (선택사항)
│   └── config.toml
├── data/                     # 📁 데이터 폴더 (선택사항)
│   └── user_sessions/        # 세션 저장용
├── README.md                 # 📖 프로젝트 설명 (권장)
└── .gitignore               # 🚫 Git 제외 파일 (권장)
```

### ⚠️ 주의사항:
- **app.py와 requirements.txt만 올리면 안 됩니다!**
- `pages/`, `utils/` 폴더가 없으면 import 오류가 발생합니다
- `__pycache__/` 폴더는 제외해야 합니다

---

## 🔧 1단계: GitHub 준비

### .gitignore 파일 생성

프로젝트 루트에 `.gitignore` 파일을 생성하여 불필요한 파일을 제외합니다:

```gitignore
# Python 캐시
__pycache__/
*.py[cod]
*$py.class
*.so

# 가상환경
venv/
env/
ENV/

# IDE 설정
.vscode/
.idea/

# 사용자 데이터 (민감 정보)
data/user_sessions/*.json
*.env

# OS 파일
.DS_Store
Thumbs.db

# Streamlit 캐시
.streamlit/secrets.toml
```

### GitHub 저장소 생성

1. [GitHub](https://github.com) 접속 후 로그인
2. 오른쪽 상단 `+` 버튼 → `New repository` 클릭
3. Repository 정보 입력:
   - **Repository name**: `shakespeare-easy`
   - **Description**: AI 기반 영문 고전 학습 도구
   - **Public** 선택 (Streamlit Cloud는 Public 저장소 필요)
4. `Create repository` 클릭

### 코드 업로드

#### 방법 1: GitHub Desktop 사용 (초보자 추천)

1. [GitHub Desktop](https://desktop.github.com/) 다운로드 및 설치
2. GitHub Desktop 실행
3. `File` → `Add Local Repository` → 프로젝트 폴더 선택
4. 변경사항 확인 후 `Commit to main`
5. `Push origin` 클릭

#### 방법 2: Git 명령어 사용

```bash
# Git 초기화
cd shakespeare-easy
git init

# .gitignore 추가
git add .gitignore

# 모든 파일 추가
git add .

# 커밋
git commit -m "Initial commit: Shakespeare Easy app"

# GitHub 원격 저장소 연결
git remote add origin https://github.com/YOUR_USERNAME/shakespeare-easy.git

# 업로드
git branch -M main
git push -u origin main
```

---

## ☁️ 2단계: Streamlit Cloud 배포

### 1. Streamlit Cloud 접속

1. [Streamlit Cloud](https://share.streamlit.io/) 접속
2. GitHub 계정으로 로그인

### 2. 새 앱 배포

1. 우측 상단 `New app` 클릭
2. 배포 설정:
   - **Repository**: `YOUR_USERNAME/shakespeare-easy`
   - **Branch**: `main`
   - **Main file path**: `app.py`
3. **Advanced settings** 클릭 (중요!)

### 3. API 키 설정 (Secrets)

Streamlit Cloud에서는 API 키를 안전하게 저장해야 합니다.

**Secrets** 섹션에 다음 내용 입력:

```toml
# 이 내용은 예시입니다. 실제로는 앱 실행 시 사용자가 직접 입력하므로 
# API 키를 여기에 저장할 필요는 없습니다.
# 하지만 기본 설정이 필요하다면 아래처럼 추가할 수 있습니다.

# [api]
# gemini_api_key = "your-api-key-here"
```

> **참고**: 현재 앱은 사용자가 직접 API 키를 입력하도록 설계되어 있으므로, Secrets 설정은 선택사항입니다.

### 4. 배포 시작

1. `Deploy!` 버튼 클릭
2. 빌드 과정 확인 (1-3분 소요)
3. 배포 완료 후 앱 URL 확인 (`https://YOUR-APP-NAME.streamlit.app`)

---

## 🔍 3단계: 배포 확인 및 테스트

### 배포 후 확인사항:

✅ **앱 로딩 확인**
- 메인 페이지가 정상적으로 표시되는지 확인
- 사이드바의 페이지 메뉴가 보이는지 확인

✅ **페이지 동작 확인**
- 📚 Upload 페이지
- ✏️ Study 페이지  
- 🎯 Quiz 페이지

✅ **기능 테스트**
- API 키 입력 및 저장
- AI 모델 선택
- 텍스트 업로드 및 변환
- 어휘 카드 표시
- Q&A 기능

---

## 🐛 문제 해결

### 1. Import 오류 발생

```
ModuleNotFoundError: No module named 'utils'
```

**해결방법**: `utils/` 폴더가 GitHub에 제대로 업로드되었는지 확인

### 2. 페이지가 표시되지 않음

```
pages/ 폴더가 비어있거나 파일이 없음
```

**해결방법**: `pages/` 폴더의 모든 `.py` 파일이 업로드되었는지 확인

### 3. 패키지 설치 오류

```
ERROR: Could not find a version that satisfies the requirement
```

**해결방법**: `requirements.txt`의 패키지 버전 확인 및 수정

```txt
streamlit
google-genai
pandas
python-dotenv
requests
PyPDF2
```

### 4. 앱이 계속 리로딩됨

**원인**: 코드 오류나 무한 루프

**해결방법**: 
- Streamlit Cloud 대시보드에서 로그 확인
- `st.rerun()` 사용 부분 검토

### 5. 파일 업로드 용량 제한

**해결방법**: `.streamlit/config.toml`에서 설정 확인

```toml
[server]
maxUploadSize = 200  # MB 단위
```

---

## ⚙️ 4단계: 앱 관리

### Streamlit Cloud 대시보드

1. [Streamlit Cloud 대시보드](https://share.streamlit.io/) 접속
2. 배포된 앱 목록에서 `shakespeare-easy` 선택

### 앱 업데이트

코드를 수정한 후:

```bash
git add .
git commit -m "Update: 새로운 기능 추가"
git push
```

→ Streamlit Cloud가 자동으로 앱을 재배포합니다!

### 앱 재시작

대시보드에서 `⋮` 메뉴 → `Reboot app` 클릭

### 로그 확인

대시보드에서 `Manage app` → `Logs` 탭에서 실시간 로그 확인

### 앱 삭제

대시보드에서 `⋮` 메뉴 → `Delete app` 클릭

---

## 📊 성능 최적화

### 1. 캐싱 활용

이미 구현되어 있습니다:

```python
@st.cache_data
def simplify_text(...):
    # AI 호출 결과 캐싱
```

### 2. 리소스 사용량 모니터링

- Streamlit Cloud 무료 플랜: 1GB RAM, 공유 CPU
- 앱이 느려지면 유료 플랜 고려

### 3. 텍스트 크기 제한

현재 50,000자로 제한되어 있어 적절합니다.

---

## 🔐 보안 고려사항

### ✅ 현재 구현된 보안:

1. **API 키 보안**
   - 사용자가 직접 입력 (`st.text_input(..., type="password")`)
   - 세션 상태에만 저장 (서버에 저장 안 됨)
   - 코드에 하드코딩 없음

2. **파일 업로드 검증**
   - 허용된 파일 타입만 업로드 가능 (`.txt`, `.pdf`)
   - 파일 크기 제한

3. **사용자 데이터**
   - 로컬 세션에만 저장
   - 개인정보 수집 없음

### ⚠️ 추가 권장사항:

1. **API 키 사용량 모니터링**
   - Google AI Studio에서 사용량 확인
   - 무료 티어 한도 주의

2. **악의적 입력 방지**
   - 입력 길이 제한 (이미 구현됨)
   - 특수 문자 검증 추가 고려

---

## 📱 앱 공유

배포 완료 후 URL을 공유하세요:

```
https://shakespeare-easy.streamlit.app
```

### 공유 방법:

1. **직접 링크 공유**: URL 복사하여 전달
2. **QR 코드 생성**: URL을 QR 코드로 변환
3. **소셜 미디어**: Twitter, LinkedIn 등에 공유
4. **README 업데이트**: GitHub README에 배포 링크 추가

---

## 🎓 추가 리소스

- [Streamlit 공식 문서](https://docs.streamlit.io/)
- [Streamlit Cloud 가이드](https://docs.streamlit.io/streamlit-community-cloud)
- [GitHub 가이드](https://guides.github.com/)
- [Git 튜토리얼](https://git-scm.com/docs/gittutorial)

---

## ✅ 배포 체크리스트

배포 전 확인:

- [ ] 모든 파일이 GitHub에 업로드됨
- [ ] `.gitignore`로 불필요한 파일 제외
- [ ] `requirements.txt` 패키지 버전 확인
- [ ] 로컬에서 정상 동작 확인
- [ ] GitHub 저장소가 Public으로 설정됨
- [ ] Streamlit Cloud 계정 생성
- [ ] 배포 설정 완료
- [ ] 배포 후 기능 테스트 완료

---

## 🎉 완료!

이제 전 세계 어디서나 Shakespeare Easy를 사용할 수 있습니다! 🌍📚

**앱 URL 공유를 잊지 마세요!** 🚀

