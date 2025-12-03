# ✅ Shakespeare Easy - 배포 체크리스트

## 📦 배포 전 확인사항

### 1. 파일 구조 확인

```bash
shakespeare-easy/
├── ✅ app.py
├── ✅ requirements.txt
├── ✅ README.md
├── ✅ DEPLOYMENT.md
├── ✅ .gitignore
├── ✅ pages/
│   ├── ✅ 1_📚_Upload.py
│   ├── ✅ 2_✏️_Study.py
│   └── ✅ 3_🎯_Quiz.py
├── ✅ utils/
│   ├── ✅ gemini_helper.py
│   ├── ✅ file_manager.py
│   └── ✅ text_processor.py
├── ✅ .streamlit/
│   └── ✅ config.toml
└── ✅ data/
    └── ✅ user_sessions/
        └── ✅ .gitkeep
```

### 2. 로컬 테스트

- [ ] 로컬에서 앱 실행 (`streamlit run app.py`)
- [ ] 모든 페이지 로딩 확인
- [ ] API 키 입력 및 저장 테스트
- [ ] AI 모델 선택 기능 테스트
- [ ] 텍스트 업로드 테스트 (직접 입력, 파일, URL)
- [ ] 텍스트 변환 기능 테스트
- [ ] 어휘 카드 표시 확인
- [ ] Q&A 기능 테스트
- [ ] 심화 분석 기능 테스트
- [ ] 퀴즈 생성 및 풀이 테스트

### 3. GitHub 업로드

- [ ] GitHub 계정 생성 또는 로그인
- [ ] 새 저장소 생성 (`shakespeare-easy`)
- [ ] 저장소를 **Public**으로 설정
- [ ] `.gitignore` 파일 확인
- [ ] 모든 파일 커밋 및 푸시
- [ ] GitHub 웹사이트에서 파일 확인

### 4. requirements.txt 확인

현재 패키지 목록:

```txt
streamlit
google-genai
pandas
python-dotenv
requests
PyPDF2
```

- [ ] 모든 패키지가 나열되어 있음
- [ ] 특정 버전 지정이 필요한 경우 업데이트

### 5. Streamlit Cloud 설정

- [ ] [Streamlit Cloud](https://share.streamlit.io/) 접속
- [ ] GitHub 계정으로 로그인
- [ ] Streamlit Cloud에 GitHub 저장소 접근 권한 부여
- [ ] "New app" 클릭

### 6. 배포 설정

- [ ] Repository: `YOUR_USERNAME/shakespeare-easy`
- [ ] Branch: `main`
- [ ] Main file path: `app.py`
- [ ] (선택) Advanced settings 확인

### 7. 배포 실행

- [ ] "Deploy!" 버튼 클릭
- [ ] 빌드 로그 확인 (에러 없는지)
- [ ] 배포 완료 대기 (1-3분)
- [ ] 배포된 앱 URL 복사

### 8. 배포 후 테스트

- [ ] 배포된 URL 접속
- [ ] 모든 페이지 로딩 확인
- [ ] API 키 입력 기능 확인
- [ ] 파일 업로드 테스트
- [ ] 텍스트 변환 테스트
- [ ] 각 기능 동작 확인
- [ ] 모바일 브라우저에서 테스트

### 9. 최종 정리

- [ ] README.md에 배포 URL 추가
- [ ] 앱 URL을 필요한 곳에 공유
- [ ] 사용자 피드백 수집 계획
- [ ] 버그 리포트 채널 설정

## 🐛 문제 발생 시

### Import 오류

```
ModuleNotFoundError: No module named 'XXX'
```

**해결**: 
1. `requirements.txt`에 패키지 추가
2. GitHub에 푸시
3. Streamlit Cloud에서 자동 재배포 대기

### 페이지 표시 안 됨

**해결**:
1. `pages/` 폴더가 GitHub에 있는지 확인
2. 파일명이 `1_📚_Upload.py` 형식인지 확인
3. 파일 인코딩이 UTF-8인지 확인

### 빌드 실패

**해결**:
1. Streamlit Cloud 로그 확인
2. 로컬에서 정상 작동하는지 재확인
3. Python 버전 호환성 확인 (Streamlit은 3.8+ 지원)

## 📱 공유하기

배포 완료 후:

1. **URL 복사**: `https://your-app-name.streamlit.app`
2. **README 업데이트**: GitHub README에 링크 추가
3. **소셜 미디어 공유**: Twitter, LinkedIn 등
4. **교육 커뮤니티 공유**: 관련 포럼, 그룹에 소개

## 🔄 업데이트 방법

코드 수정 후:

```bash
git add .
git commit -m "Update: 설명"
git push
```

→ Streamlit Cloud가 자동으로 재배포합니다!

## 📊 모니터링

### Streamlit Cloud 대시보드에서:

- ⚡ **App status**: 앱 상태 확인
- 📈 **Analytics**: 사용자 수, 사용 패턴
- 📋 **Logs**: 실시간 로그 및 에러
- ⚙️ **Settings**: 설정 변경

---

**모든 항목을 확인했다면 배포 준비 완료입니다!** 🚀

