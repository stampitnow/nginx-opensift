# OpenShift GitHub 통합 가이드

이 가이드는 GitHub에 업로드된 Nginx Sample 프로젝트를 OpenShift에 배포하는 방법을 설명합니다.

## 목차

1. [사전 준비](#사전-준비)
2. [방법 1: Web Console 사용](#방법-1-web-console-사용)
3. [방법 2: oc CLI 사용](#방법-2-oc-cli-사용)
4. [방법 3: YAML 파일 사용](#방법-3-yaml-파일-사용)
5. [빌드 및 배포 확인](#빌드-및-배포-확인)
6. [자동 배포 설정](#자동-배포-설정)
7. [문제 해결](#문제-해결)

---

## 사전 준비

### 1. GitHub 저장소 준비

- 프로젝트가 GitHub에 푸시되어 있어야 함
- 저장소 URL 예시: `https://github.com/username/nginx-sample.git`
- **Public** 저장소 권장 (Private은 추가 설정 필요)

### 2. OpenShift 클러스터 액세스

다음 중 하나:
- Red Hat OpenShift 클러스터 (회사/조직)
- OpenShift Developer Sandbox (무료) - https://developers.redhat.com/developer-sandbox
- OpenShift Local (로컬 개발) - https://developers.redhat.com/products/openshift-local/overview

### 3. 필요한 권한

- 프로젝트 생성 권한 또는 기존 프로젝트 접근 권한
- BuildConfig, Deployment, Service, Route 생성 권한

---

## 방법 1: Web Console 사용

가장 직관적이고 초보자에게 추천하는 방법입니다.

### 1단계: OpenShift Web Console 로그인

1. OpenShift 클러스터 URL로 접속
2. 인증 방법 선택 (OAuth, LDAP, htpasswd 등)
3. 로그인 완료

### 2단계: Developer 관점으로 전환

1. 좌측 상단의 **Administrator** 드롭다운 클릭
2. **Developer** 선택

### 3단계: 프로젝트 선택 또는 생성

**기존 프로젝트 사용**:
1. 상단의 **Project** 드롭다운에서 프로젝트 선택

**새 프로젝트 생성**:
1. **Project** 드롭다운 클릭 → **Create Project**
2. 프로젝트 정보 입력:
   - **Name**: `nginx-sample-dev` (소문자, 하이픈만 허용)
   - **Display Name**: `Nginx Sample Development`
   - **Description**: `Nginx sample application from GitHub`
3. **Create** 클릭

### 4단계: Import from Git

1. 좌측 메뉴에서 **+Add** 클릭
2. **Import from Git** 타일 선택

### 5단계: Git Repository 설정

**Git Repo URL** 입력:
```
https://github.com/username/nginx-sample.git
```

**주요 설정**:
- **Git Reference**: `main` (또는 사용하는 브랜치 이름)
- **Context dir**: 비워둠 (프로젝트 루트 사용)

### 6단계: Builder 이미지 확인

OpenShift가 Dockerfile을 자동 감지:
- **Import Strategy**: **Dockerfile** 자동 선택
- **Dockerfile path**: `Dockerfile` (자동 감지)

**수동 선택 필요시**:
1. **Edit Import Strategy** 클릭
2. **Builder Image strategy** → **Dockerfile** 선택

### 7단계: 애플리케이션 설정

**General** 섹션:
- **Application**: `nginx-sample-app` (새로 생성 또는 기존 선택)
- **Name**: `nginx-sample`
- **Resources**: **Deployment** 선택
- **Create a route to the application**: **체크**

**Advanced Options** (필요시):
- **Target port**: `8080` (자동 감지)
- **Labels**: 자동 생성됨

### 8단계: 배포 생성

1. **Create** 버튼 클릭
2. Topology 뷰로 자동 이동

### 9단계: 빌드 및 배포 모니터링

**Topology 뷰에서**:
1. 생성된 애플리케이션 노드 확인
2. 노드 클릭하여 상세 정보 확인

**빌드 진행 상황**:
- 노드 내부의 빌드 링 (파란색 → 초록색)
- 하단 패널의 **Resources** 탭에서 **Builds** 확인

**빌드 로그 확인**:
1. **Builds** 섹션에서 빌드 이름 클릭
2. **Logs** 탭에서 실시간 로그 확인

---

## 방법 2: oc CLI 사용

터미널을 선호하거나 자동화가 필요한 경우 추천합니다.

### 1단계: oc CLI 설치

**Windows**:
```powershell
# Chocolatey 사용
choco install openshift-cli

# 또는 수동 다운로드
# https://mirror.openshift.com/pub/openshift-v4/clients/ocp/latest/
```

**macOS**:
```bash
brew install openshift-cli
```

**Linux**:
```bash
# 다운로드 및 설치
wget https://mirror.openshift.com/pub/openshift-v4/clients/ocp/latest/openshift-client-linux.tar.gz
tar -xvf openshift-client-linux.tar.gz
sudo mv oc /usr/local/bin/
```

확인:
```bash
oc version
```

### 2단계: OpenShift 로그인

**방법 A: 웹 콘솔에서 토큰 복사**:
1. Web Console 우측 상단의 사용자명 클릭
2. **Copy login command** 클릭
3. 로그인 후 **Display Token** 클릭
4. `oc login` 명령어 복사 및 실행

```bash
oc login --token=sha256~xxxxxxxxxxxx --server=https://api.cluster.example.com:6443
```

**방법 B: 사용자명/비밀번호**:
```bash
oc login https://api.cluster.example.com:6443 -u username -p password
```

로그인 확인:
```bash
oc whoami
oc cluster-info
```

### 3단계: 프로젝트 생성 또는 선택

**새 프로젝트 생성**:
```bash
oc new-project nginx-sample-dev \
  --display-name="Nginx Sample Development" \
  --description="Nginx sample application from GitHub"
```

**기존 프로젝트 선택**:
```bash
oc projects                    # 사용 가능한 프로젝트 목록
oc project nginx-sample-dev    # 프로젝트 선택
```

### 4단계: GitHub에서 애플리케이션 생성

**기본 명령어**:
```bash
oc new-app https://github.com/username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker
```

**상세 옵션 사용**:
```bash
oc new-app https://github.com/username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker \
  --labels=app=nginx-sample,version=v1.0
```

**특정 브랜치 사용**:
```bash
oc new-app https://github.com/username/nginx-sample.git#develop \
  --name=nginx-sample \
  --strategy=docker
```

**Private 저장소 사용** (SSH 키 필요):
```bash
# Secret 생성
oc create secret generic github-secret \
  --from-file=ssh-privatekey=$HOME/.ssh/id_rsa \
  --type=kubernetes.io/ssh-auth

# Secret을 Builder에 연결
oc set build-secret --source bc/nginx-sample github-secret

# 애플리케이션 생성
oc new-app git@github.com:username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker \
  --source-secret=github-secret
```

### 5단계: 빌드 모니터링

```bash
# 빌드 목록 확인
oc get builds

# 빌드 로그 실시간 확인
oc logs -f bc/nginx-sample

# 빌드 상세 정보
oc describe build nginx-sample-1
```

### 6단계: 배포 확인

```bash
# Pod 상태 확인
oc get pods

# Pod 로그 확인
oc logs -f deployment/nginx-sample

# Deployment 상세 정보
oc describe deployment nginx-sample
```

### 7단계: Service 확인

```bash
# Service 목록
oc get svc

# Service 상세 정보
oc describe svc nginx-sample
```

### 8단계: Route 생성 (외부 접근)

**HTTPS Route 생성** (권장):
```bash
oc create route edge nginx-sample \
  --service=nginx-sample \
  --port=8080
```

**HTTP Route 생성**:
```bash
oc expose service nginx-sample
```

**커스텀 호스트명 사용**:
```bash
oc create route edge nginx-sample \
  --service=nginx-sample \
  --hostname=nginx-sample.apps.example.com
```

### 9단계: Route URL 확인

```bash
oc get route nginx-sample

# URL만 출력
oc get route nginx-sample -o jsonpath='{.spec.host}'
```

출력 예시:
```
nginx-sample-nginx-sample-dev.apps.cluster.example.com
```

### 10단계: 애플리케이션 접속

```bash
# 브라우저에서 URL 열기 (macOS/Linux)
open https://$(oc get route nginx-sample -o jsonpath='{.spec.host}')

# Windows PowerShell
start https://$(oc get route nginx-sample -o jsonpath='{.spec.host}')
```

---

## 방법 3: YAML 파일 사용

완전한 제어와 재사용성이 필요한 경우 추천합니다.

### 1단계: openshift.yaml 준비

프로젝트에 포함된 `openshift.yaml` 파일 사용:

```bash
cat openshift.yaml
```

### 2단계: 이미지 스트림 및 빌드 설정 추가

`openshift-complete.yaml` 파일을 새로 생성하여 전체 설정 포함:

```yaml
---
apiVersion: v1
kind: List
items:
  # BuildConfig - GitHub에서 소스 가져와서 빌드
  - apiVersion: build.openshift.io/v1
    kind: BuildConfig
    metadata:
      name: nginx-sample
      labels:
        app: nginx-sample
    spec:
      output:
        to:
          kind: ImageStreamTag
          name: nginx-sample:latest
      source:
        type: Git
        git:
          uri: https://github.com/username/nginx-sample.git
          ref: main
      strategy:
        type: Docker
        dockerStrategy:
          dockerfilePath: Dockerfile
      triggers:
        - type: ConfigChange
        - type: GitHub
          github:
            secret: github-webhook-secret

  # ImageStream
  - apiVersion: image.openshift.io/v1
    kind: ImageStream
    metadata:
      name: nginx-sample
      labels:
        app: nginx-sample

  # Deployment
  - apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: nginx-sample
      labels:
        app: nginx-sample
    spec:
      replicas: 2
      selector:
        matchLabels:
          app: nginx-sample
      template:
        metadata:
          labels:
            app: nginx-sample
        spec:
          containers:
            - name: nginx
              image: image-registry.openshift-image-registry.svc:5000/nginx-sample-dev/nginx-sample:latest
              ports:
                - containerPort: 8080
                  protocol: TCP
              resources:
                requests:
                  memory: "64Mi"
                  cpu: "100m"
                limits:
                  memory: "128Mi"
                  cpu: "200m"
              livenessProbe:
                httpGet:
                  path: /health
                  port: 8080
                initialDelaySeconds: 10
                periodSeconds: 30
              readinessProbe:
                httpGet:
                  path: /health
                  port: 8080
                initialDelaySeconds: 5
                periodSeconds: 10

  # Service
  - apiVersion: v1
    kind: Service
    metadata:
      name: nginx-sample
      labels:
        app: nginx-sample
    spec:
      selector:
        app: nginx-sample
      ports:
        - name: http
          port: 8080
          targetPort: 8080

  # Route
  - apiVersion: route.openshift.io/v1
    kind: Route
    metadata:
      name: nginx-sample
      labels:
        app: nginx-sample
    spec:
      to:
        kind: Service
        name: nginx-sample
      port:
        targetPort: http
      tls:
        termination: edge
        insecureEdgeTerminationPolicy: Redirect
```

### 3단계: 리소스 적용

```bash
# 프로젝트 선택
oc project nginx-sample-dev

# YAML 적용
oc apply -f openshift-complete.yaml

# 또는 기존 파일 사용
oc apply -f openshift.yaml
```

### 4단계: 빌드 시작

```bash
# 첫 빌드 시작
oc start-build nginx-sample --follow
```

---

## 빌드 및 배포 확인

### 전체 리소스 확인

```bash
# 모든 리소스 확인
oc get all

# 특정 앱의 리소스만 확인
oc get all -l app=nginx-sample
```

### 빌드 확인

```bash
# 빌드 목록
oc get builds

# 빌드 로그
oc logs -f build/nginx-sample-1

# 빌드 상태
oc describe build nginx-sample-1
```

### Pod 확인

```bash
# Pod 목록
oc get pods

# Pod 상세 정보
oc describe pod nginx-sample-xxxxx-xxxxx

# Pod 로그
oc logs -f nginx-sample-xxxxx-xxxxx

# Pod 내부 접속 (디버깅)
oc rsh nginx-sample-xxxxx-xxxxx
```

### 이벤트 확인

```bash
# 최근 이벤트 확인
oc get events --sort-by='.lastTimestamp'

# 특정 리소스의 이벤트
oc describe deployment nginx-sample
```

---

## 자동 배포 설정

### GitHub Webhook 설정

코드 푸시 시 자동으로 빌드 및 배포되도록 설정합니다.

#### 1단계: Webhook URL 가져오기

```bash
# Webhook URL 확인
oc describe bc/nginx-sample | grep -A 1 "Webhook GitHub"

# 또는 직접 추출
oc get bc nginx-sample -o jsonpath='{.spec.triggers[?(@.type=="GitHub")].github.secret}'
```

Webhook URL 형식:
```
https://api.cluster.example.com:6443/apis/build.openshift.io/v1/namespaces/nginx-sample-dev/buildconfigs/nginx-sample/webhooks/<secret>/github
```

#### 2단계: GitHub에 Webhook 추가

1. GitHub 저장소 페이지 → **Settings** 탭
2. 좌측 메뉴에서 **Webhooks** 클릭
3. **Add webhook** 버튼 클릭
4. Webhook 설정:
   - **Payload URL**: OpenShift Webhook URL 입력
   - **Content type**: `application/json` 선택
   - **Secret**: 비워둠 (OpenShift가 URL에 포함)
   - **Which events**: `Just the push event` 선택
   - **Active**: 체크
5. **Add webhook** 클릭

#### 3단계: Webhook 테스트

```bash
# GitHub에서 코드 수정 후 푸시
git add .
git commit -m "Test webhook"
git push

# OpenShift에서 자동 빌드 확인
oc get builds -w
```

### 이미지 변경 트리거 설정

새 이미지가 빌드되면 자동 배포:

```bash
oc set triggers deployment/nginx-sample --from-image=nginx-sample:latest -c nginx
```

---

## 문제 해결

### 1. 빌드 실패

**증상**: Build가 Failed 상태

**확인**:
```bash
oc logs build/nginx-sample-1
oc describe build nginx-sample-1
```

**일반적인 원인**:
- Dockerfile 오류
- GitHub 저장소 접근 불가 (Private 저장소)
- 네트워크 문제

**해결**:
```bash
# 빌드 재시작
oc start-build nginx-sample

# Private 저장소의 경우 인증 설정
oc create secret generic github-secret \
  --from-literal=username=your-username \
  --from-literal=password=your-token \
  --type=kubernetes.io/basic-auth

oc set build-secret --source bc/nginx-sample github-secret
```

### 2. Pod가 Running 상태가 되지 않음

**증상**: Pod가 Pending, CrashLoopBackOff, ImagePullBackOff 등

**확인**:
```bash
oc get pods
oc describe pod nginx-sample-xxxxx
oc logs nginx-sample-xxxxx
```

**원인별 해결**:

**Pending** (리소스 부족):
```bash
# 리소스 확인
oc describe node

# 리소스 제한 조정
oc set resources deployment/nginx-sample \
  --requests=cpu=50m,memory=32Mi \
  --limits=cpu=100m,memory=64Mi
```

**CrashLoopBackOff** (애플리케이션 오류):
```bash
# 로그 확인
oc logs nginx-sample-xxxxx

# 이전 Pod 로그 확인
oc logs nginx-sample-xxxxx --previous
```

**ImagePullBackOff** (이미지 문제):
```bash
# 이미지 확인
oc get is

# 빌드가 완료되었는지 확인
oc get builds
```

### 3. Route 접속 안됨

**증상**: URL에 접속되지 않음

**확인**:
```bash
oc get route nginx-sample
oc get svc nginx-sample
oc get endpoints nginx-sample
```

**해결**:
```bash
# Service가 Pod를 찾지 못하는 경우 - 레이블 확인
oc get pods --show-labels
oc describe svc nginx-sample

# Route 재생성
oc delete route nginx-sample
oc create route edge --service=nginx-sample
```

### 4. GitHub Webhook 작동 안 함

**증상**: 코드 푸시 후 자동 빌드가 시작되지 않음

**확인**:
- GitHub Settings → Webhooks에서 Recent Deliveries 확인
- 빨간 X 표시: 실패
- 초록 체크: 성공

**해결**:
```bash
# Webhook URL 재확인
oc describe bc nginx-sample

# 수동으로 빌드 시작해서 테스트
oc start-build nginx-sample
```

GitHub Webhook 재전송:
1. GitHub Webhooks 페이지에서 webhook 클릭
2. **Recent Deliveries** 탭
3. 실패한 delivery 클릭
4. **Redeliver** 버튼 클릭

---

## 업데이트 및 유지보수

### 코드 업데이트

```bash
# GitHub에 푸시 후 자동 빌드 (Webhook 설정 시)
git push

# 또는 수동 빌드 시작
oc start-build nginx-sample --follow
```

### 롤백

```bash
# 배포 히스토리 확인
oc rollout history deployment/nginx-sample

# 이전 버전으로 롤백
oc rollout undo deployment/nginx-sample

# 특정 리비전으로 롤백
oc rollout undo deployment/nginx-sample --to-revision=2
```

### 스케일링

```bash
# 수동 스케일링
oc scale deployment/nginx-sample --replicas=3

# 자동 스케일링 (HPA)
oc autoscale deployment/nginx-sample \
  --min=2 --max=5 --cpu-percent=80
```

---

## 다음 단계

- **oc 명령어 가이드**: `OPENSHIFT_OC_GUIDE.md` 참조
- **웹 테스트 가이드**: `TESTING_GUIDE.md` 참조

---

## 추가 리소스

- [OpenShift Documentation](https://docs.openshift.com/)
- [oc CLI Reference](https://docs.openshift.com/container-platform/latest/cli_reference/openshift_cli/getting-started-cli.html)
- [Source-to-Image (S2I)](https://docs.openshift.com/container-platform/latest/openshift_images/using_images/using-s21-images.html)
- [OpenShift Builds](https://docs.openshift.com/container-platform/latest/cicd/builds/understanding-builds.html)
