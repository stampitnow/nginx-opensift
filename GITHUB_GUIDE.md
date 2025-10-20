# GitHub 배포 가이드

이 가이드는 Nginx Sample 프로젝트를 GitHub에 업로드하는 방법을 단계별로 설명합니다.

## 목차

1. [사전 준비](#사전-준비)
2. [Git 저장소 초기화](#git-저장소-초기화)
3. [GitHub 저장소 생성](#github-저장소-생성)
4. [코드 푸시하기](#코드-푸시하기)
5. [.gitignore 설정](#gitignore-설정)
6. [문제 해결](#문제-해결)

---

## 사전 준비

### 1. Git 설치 확인

```bash
git --version
```

Git이 설치되어 있지 않다면:
- **Windows**: https://git-scm.com/download/win
- **macOS**: `brew install git`
- **Linux**: `sudo apt-get install git` 또는 `sudo yum install git`

### 2. Git 사용자 정보 설정

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

설정 확인:
```bash
git config --list
```

### 3. GitHub 계정 준비

- GitHub 계정이 없다면 https://github.com 에서 가입
- SSH 키 설정 (권장) 또는 Personal Access Token 준비

---

## Git 저장소 초기화

### 1. 프로젝트 디렉토리로 이동

```bash
cd C:\Project\test\nginx-sample
```

### 2. Git 저장소 초기화

```bash
git init
```

### 3. 현재 상태 확인

```bash
git status
```

---

## .gitignore 설정

프로젝트에 불필요한 파일이 포함되지 않도록 `.gitignore` 파일을 생성합니다.

### .gitignore 파일 생성

프로젝트 루트에 `.gitignore` 파일을 생성하고 다음 내용을 추가:

```gitignore
# OS 생성 파일
.DS_Store
Thumbs.db
desktop.ini

# IDE/Editor
.vscode/
.idea/
*.swp
*.swo
*~

# 로그 파일
*.log
logs/

# 임시 파일
*.tmp
*.temp

# Docker
.dockerignore

# 환경 변수 (민감 정보 포함 가능)
.env
.env.local
.env.*.local

# Node modules (필요시)
node_modules/

# Build artifacts
dist/
build/
```

---

## GitHub 저장소 생성

### 1. GitHub 웹사이트에서 저장소 생성

1. https://github.com 로그인
2. 우측 상단의 `+` 클릭 → **New repository** 선택
3. 저장소 정보 입력:
   - **Repository name**: `nginx-sample` (원하는 이름)
   - **Description**: `Nginx-based static website for OpenShift deployment`
   - **Public** 또는 **Private** 선택
   - **중요**: "Initialize this repository with" 옵션은 **체크하지 않음**
4. **Create repository** 클릭

### 2. 저장소 URL 복사

생성 후 표시되는 저장소 URL을 복사합니다:
- **HTTPS**: `https://github.com/username/nginx-sample.git`
- **SSH**: `git@github.com:username/nginx-sample.git`

---

## 코드 푸시하기

### 1. 모든 파일 스테이징

```bash
# 모든 변경사항 추가
git add .

# 스테이징된 파일 확인
git status
```

### 2. 첫 번째 커밋 생성

```bash
git commit -m "Initial commit: Nginx sample app for OpenShift"
```

### 3. 기본 브랜치 이름 설정 (필요시)

```bash
# main 브랜치로 이름 변경 (GitHub 기본값)
git branch -M main
```

### 4. 원격 저장소 추가

**HTTPS 방식** (추천 - 간단):
```bash
git remote add origin https://github.com/username/nginx-sample.git
```

**SSH 방식** (SSH 키 설정 필요):
```bash
git remote add origin git@github.com:username/nginx-sample.git
```

원격 저장소 확인:
```bash
git remote -v
```

### 5. 코드 푸시

```bash
git push -u origin main
```

**인증 방법**:
- **HTTPS**: GitHub username과 Personal Access Token 입력
- **SSH**: SSH 키 사용 (비밀번호 불필요)

---

## Personal Access Token 생성 (HTTPS 사용 시)

GitHub는 2021년부터 비밀번호 인증을 지원하지 않습니다. Personal Access Token을 사용해야 합니다.

### Token 생성 방법

1. GitHub 로그인 → 우측 상단 프로필 클릭
2. **Settings** 선택
3. 좌측 메뉴에서 **Developer settings** 클릭
4. **Personal access tokens** → **Tokens (classic)** 클릭
5. **Generate new token** → **Generate new token (classic)** 선택
6. Token 설정:
   - **Note**: `nginx-sample-deployment`
   - **Expiration**: 원하는 만료 기간 선택
   - **Select scopes**: `repo` 전체 체크
7. **Generate token** 클릭
8. **생성된 토큰 복사** (다시 볼 수 없으니 안전한 곳에 저장!)

### Token 사용

```bash
git push -u origin main

# Username: your-github-username
# Password: ghp_xxxxxxxxxxxxxxxxxxxx (생성한 토큰)
```

---

## SSH 키 설정 (선택사항)

SSH를 사용하면 매번 인증할 필요가 없어 편리합니다.

### 1. SSH 키 생성

```bash
ssh-keygen -t ed25519 -C "your.email@example.com"
```

Enter 키를 눌러 기본 위치에 저장하고, 비밀번호 설정 (선택).

### 2. SSH 키 복사

**Windows (Git Bash)**:
```bash
cat ~/.ssh/id_ed25519.pub
```

**macOS/Linux**:
```bash
cat ~/.ssh/id_ed25519.pub
```

출력된 내용을 복사합니다 (`ssh-ed25519 ...`로 시작).

### 3. GitHub에 SSH 키 등록

1. GitHub 로그인 → **Settings**
2. 좌측 메뉴에서 **SSH and GPG keys** 클릭
3. **New SSH key** 클릭
4. 정보 입력:
   - **Title**: `My Laptop` (식별 가능한 이름)
   - **Key**: 복사한 공개 키 붙여넣기
5. **Add SSH key** 클릭

### 4. SSH 연결 테스트

```bash
ssh -T git@github.com
```

성공 메시지: `Hi username! You've successfully authenticated...`

---

## 추가 파일 업데이트 및 푸시

### 파일 수정 후 푸시

```bash
# 변경사항 확인
git status

# 변경된 파일 추가
git add .

# 커밋
git commit -m "Update nginx configuration"

# 푸시
git push
```

### 특정 파일만 추가

```bash
git add index.html nginx.conf
git commit -m "Update index and nginx config"
git push
```

---

## 브랜치 작업 (선택사항)

### 새 기능 개발용 브랜치 생성

```bash
# 새 브랜치 생성 및 이동
git checkout -b feature/new-page

# 작업 후 커밋
git add .
git commit -m "Add new page"

# 브랜치 푸시
git push -u origin feature/new-page
```

### Pull Request 생성

1. GitHub 저장소 페이지 방문
2. **Pull requests** 탭 클릭
3. **New pull request** 클릭
4. 브랜치 선택 및 설명 작성
5. **Create pull request** 클릭

---

## 문제 해결

### 1. 인증 실패 (HTTPS)

**증상**: `Authentication failed` 또는 `remote: Support for password authentication was removed`

**해결**:
- Personal Access Token을 사용하고 있는지 확인
- Token 권한(scope)이 `repo`를 포함하는지 확인

### 2. 원격 저장소가 이미 존재

**증상**: `remote origin already exists`

**해결**:
```bash
# 기존 원격 저장소 제거
git remote remove origin

# 새로 추가
git remote add origin https://github.com/username/nginx-sample.git
```

### 3. 푸시 거부됨

**증상**: `Updates were rejected because the remote contains work that you do not have locally`

**해결**:
```bash
# 원격 변경사항 가져오기
git pull origin main --rebase

# 다시 푸시
git push origin main
```

### 4. 파일 크기 제한

**증상**: `remote: error: File ... is ... MB; this exceeds GitHub's file size limit`

**해결**:
- 100MB 이상 파일은 Git LFS 사용
- 또는 `.gitignore`에 추가하여 제외

```bash
# 커밋에서 파일 제거
git rm --cached large-file.zip
git commit --amend -m "Remove large file"
git push origin main --force
```

### 5. .gitignore가 작동하지 않음

**증상**: 이미 추적 중인 파일이 .gitignore에 추가해도 계속 표시됨

**해결**:
```bash
# 캐시에서 제거
git rm -r --cached .

# 다시 추가
git add .

# 커밋
git commit -m "Fix .gitignore"
git push
```

---

## 유용한 Git 명령어

### 상태 확인
```bash
git status                    # 변경사항 확인
git log --oneline -10        # 최근 10개 커밋 확인
git diff                     # 변경사항 상세 보기
```

### 변경 취소
```bash
git checkout -- file.txt     # 파일 변경사항 취소
git reset HEAD file.txt      # 스테이징 취소
git reset --hard HEAD        # 모든 변경사항 취소 (주의!)
```

### 원격 저장소 관리
```bash
git remote -v                # 원격 저장소 확인
git fetch origin             # 원격 변경사항 가져오기
git pull origin main         # 원격 변경사항 병합
```

---

## 다음 단계

GitHub에 코드를 성공적으로 푸시했다면:

1. **OpenShift 배포**: `OPENSHIFT_GITHUB_GUIDE.md` 참조
2. **oc 명령어 사용**: `OPENSHIFT_OC_GUIDE.md` 참조
3. **웹 테스트**: `TESTING_GUIDE.md` 참조

---

## 추가 리소스

- [Git 공식 문서](https://git-scm.com/doc)
- [GitHub 가이드](https://docs.github.com/en)
- [Git 치트시트](https://education.github.com/git-cheat-sheet-education.pdf)
- [Pro Git Book (무료)](https://git-scm.com/book/ko/v2)
