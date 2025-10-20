# Red Hat OpenShift Nginx Sample

Nginx 기반의 정적 웹사이트를 Red Hat OpenShift에 배포하는 샘플 프로젝트입니다.

## 프로젝트 구조

```
.
├── index.html          # 메인 페이지
├── about.html          # About 페이지
├── style.css           # CSS 스타일시트
├── nginx.conf          # Nginx 설정 파일
├── Dockerfile          # 컨테이너 이미지 빌드 파일
├── .dockerignore       # Docker 빌드 제외 파일
└── README.md           # 이 문서
```

## 로컬 테스트 방법

### Docker로 로컬 실행

```bash
# 이미지 빌드
docker build -t nginx-sample .

# 컨테이너 실행
docker run -d -p 8080:8080 --name nginx-sample nginx-sample

# 브라우저에서 접속
# http://localhost:8080
```

### 컨테이너 중지 및 삭제

```bash
docker stop nginx-sample
docker rm nginx-sample
```

## Red Hat OpenShift 배포 방법

### 방법 1: oc CLI - Docker 빌드 전략 (권장)

이 방법은 Dockerfile을 사용하여 이미지를 빌드하고 배포합니다.

#### 1. OpenShift 클러스터 로그인

```bash
oc login <your-openshift-cluster-url>
# 또는 토큰 사용
oc login --token=<your-token> --server=<server-url>
```

#### 2. 프로젝트 선택 (또는 생성)

```bash
# 기존 프로젝트 확인
oc projects

# 기존 프로젝트 사용
oc project <your-project-name>

# 새 프로젝트 생성 (권한이 있는 경우)
oc new-project nginx-sample
```

#### 3. Git 저장소에서 애플리케이션 생성

먼저 이 코드를 Git 저장소(GitHub, GitLab 등)에 푸시하세요.

```bash
# Dockerfile을 사용한 빌드
oc new-app <your-git-repo-url> --name=nginx-app --strategy=docker

# 예시:
# oc new-app https://github.com/username/nginx-sample.git --name=nginx-app --strategy=docker
```

#### 4. 빌드 진행 상황 확인

```bash
# 빌드 로그 실시간 확인
oc logs -f bc/nginx-app

# 빌드 상태 확인
oc get builds
```

#### 5. 배포 상태 확인

```bash
# 파드 상태 확인
oc get pods

# 파드 로그 확인
oc logs -f deployment/nginx-app
```

#### 6. 라우트 생성 (외부 접근 허용)

```bash
# HTTPS 라우트 생성
oc create route edge --service=nginx-app

# 또는 HTTP 라우트
oc expose svc/nginx-app
```

#### 7. 애플리케이션 URL 확인 및 접속

```bash
# 라우트 URL 확인
oc get route nginx-app

# 출력 예시:
# NAME        HOST/PORT                                   PATH   SERVICES    PORT       TERMINATION   WILDCARD
# nginx-app   nginx-app-myproject.apps.example.com              nginx-app   8080-tcp   edge          None
```

브라우저에서 표시된 URL로 접속합니다.

### 방법 2: oc CLI - 로컬 소스에서 바이너리 빌드

Git 저장소 없이 로컬 소스에서 직접 빌드합니다.

```bash
# 바이너리 빌드 생성
oc new-build --name=nginx-app --binary --strategy=docker

# 로컬 소스로 빌드 시작
oc start-build nginx-app --from-dir=. --follow

# 애플리케이션 배포
oc new-app nginx-app

# 라우트 생성
oc expose svc/nginx-app

# URL 확인
oc get route nginx-app
```

### 방법 3: OpenShift Web Console 사용

#### Git 저장소에서 배포

1. **OpenShift Web Console** 로그인
2. **Developer** 관점으로 전환
3. **+Add** 클릭
4. **Import from Git** 선택
5. **Git Repo URL** 입력: `https://github.com/username/nginx-sample.git`
6. **Builder Image** 자동 감지 확인 (Dockerfile 인식)
7. **Application Name**: `nginx-sample`
8. **Name**: `nginx-app`
9. **Resources**: Deployment 선택
10. **Create a route to the application** 체크
11. **Create** 버튼 클릭

#### 배포 후 확인

- **Topology** 뷰에서 애플리케이션 상태 확인
- 노드를 클릭하여 **Routes** 섹션에서 URL 확인
- URL 클릭하여 애플리케이션 접속

### 방법 4: YAML 매니페스트 사용

완전한 제어를 위해 YAML 파일을 사용할 수 있습니다.

```bash
# deployment.yaml 파일 생성 후
oc apply -f deployment.yaml
```

<details>
<summary>deployment.yaml 예시 (클릭하여 확인)</summary>

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: nginx-app
  template:
    metadata:
      labels:
        app: nginx-app
    spec:
      containers:
      - name: nginx
        image: image-registry.openshift-image-registry.svc:5000/<project>/nginx-app:latest
        ports:
        - containerPort: 8080
          protocol: TCP
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: nginx-app
spec:
  selector:
    app: nginx-app
  ports:
  - port: 8080
    targetPort: 8080
---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: nginx-app
spec:
  to:
    kind: Service
    name: nginx-app
  port:
    targetPort: 8080
  tls:
    termination: edge
```
</details>

## 애플리케이션 관리

### 스케일링

```bash
# 파드 수 증가
oc scale deployment/nginx-app --replicas=5

# 파드 수 확인
oc get pods -l deployment=nginx-app
```

### 애플리케이션 업데이트

```bash
# Git 저장소 업데이트 후 새 빌드 시작
oc start-build nginx-app

# 로컬 소스로 업데이트 (바이너리 빌드)
oc start-build nginx-app --from-dir=. --follow
```

### Health Check 설정

```bash
# Liveness Probe 설정
oc set probe deployment/nginx-app --liveness \
  --get-url=http://:8080/health \
  --initial-delay-seconds=30 \
  --period-seconds=10

# Readiness Probe 설정
oc set probe deployment/nginx-app --readiness \
  --get-url=http://:8080/health \
  --initial-delay-seconds=5 \
  --period-seconds=5
```

### 리소스 제한 설정

```bash
# CPU/메모리 리소스 제한
oc set resources deployment/nginx-app \
  --requests=cpu=100m,memory=128Mi \
  --limits=cpu=200m,memory=256Mi
```

## 사용 가능한 엔드포인트

- `/` - 메인 홈페이지
- `/about.html` - About 페이지
- `/health` - 헬스 체크 엔드포인트 (OpenShift probe용)

## 문제 해결

### 빌드 실패

```bash
# 빌드 로그 확인
oc logs -f bc/nginx-app

# 빌드 상세 정보
oc describe build <build-name>

# 빌드 재시작
oc start-build nginx-app
```

### 파드가 시작되지 않음

```bash
# 파드 상태 확인
oc get pods
oc describe pod <pod-name>

# 파드 로그 확인
oc logs <pod-name>

# 이벤트 확인
oc get events --sort-by='.lastTimestamp'
```

### 라우트 접속 안됨

```bash
# 라우트 확인
oc get route nginx-app

# 서비스 확인
oc get svc nginx-app

# 서비스 엔드포인트 확인
oc get endpoints nginx-app
```

### 권한 문제

OpenShift는 보안을 위해 컨테이너를 임의의 UID로 실행합니다. 이 프로젝트의 Dockerfile은 이미 이를 고려하여 작성되었습니다.

```dockerfile
# Dockerfile에서 권한 설정 확인
RUN chmod -R g+rwX /var/cache/nginx /var/run /var/log/nginx
USER nginx
```

## 애플리케이션 삭제

```bash
# 특정 애플리케이션만 삭제
oc delete all -l app=nginx-app

# 빌드 설정도 함께 삭제
oc delete bc,is,dc,svc,route -l app=nginx-app

# 전체 프로젝트 삭제 (주의!)
oc delete project <project-name>
```

## 모니터링

### 리소스 사용량 확인

```bash
# 파드별 리소스 사용량
oc adm top pods

# 노드별 리소스 사용량
oc adm top nodes
```

### 로그 확인

```bash
# 실시간 로그
oc logs -f deployment/nginx-app

# 최근 로그 100줄
oc logs --tail=100 deployment/nginx-app

# 특정 시간 이후 로그
oc logs --since=1h deployment/nginx-app
```

## 보안 고려사항

1. **Non-root 사용자**: 컨테이너는 nginx 사용자로 실행됩니다
2. **포트 8080**: 권한 없는 포트 사용 (1024 이상)
3. **보안 헤더**: nginx.conf에 보안 헤더 설정 포함
4. **TLS/HTTPS**: OpenShift Route에서 edge termination 사용 권장

## 성능 최적화

### Gzip 압축

nginx.conf에 이미 설정되어 있습니다:

```nginx
gzip on;
gzip_comp_level 6;
gzip_types text/plain text/css text/javascript ...;
```

### 정적 파일 캐싱

```nginx
location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

## 추가 리소스

- [Red Hat OpenShift Documentation](https://docs.openshift.com/)
- [OpenShift CLI (oc) Reference](https://docs.openshift.com/container-platform/latest/cli_reference/openshift_cli/getting-started-cli.html)
- [Nginx Official Documentation](https://nginx.org/en/docs/)
- [Container Security Best Practices](https://docs.openshift.com/container-platform/latest/security/container_security/security-understanding.html)
- [OpenShift Developer Guide](https://docs.openshift.com/container-platform/latest/applications/index.html)

## 라이선스

MIT License
