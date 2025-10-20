# OpenShift CLI (oc) 사용 가이드

## 목차

1. [개요](#개요)
2. [설치](#설치)
3. [기본 사용법](#기본-사용법)
4. [프로젝트 관리](#프로젝트-관리)
5. [애플리케이션 배포](#애플리케이션-배포)
6. [리소스 관리](#리소스-관리)
7. [로그 및 디버깅](#로그-및-디버깅)
8. [네트워킹](#네트워킹)
9. [스토리지](#스토리지)
10. [권한 관리](#권한-관리)
11. [고급 기능](#고급-기능)
12. [유용한 팁](#유용한-팁)

---

## 개요

OpenShift CLI (`oc`)는 OpenShift 클러스터를 명령줄에서 관리하기 위한 도구입니다.

### 주요 특징

- Kubernetes `kubectl`의 모든 기능 포함
- OpenShift 고유 기능 추가 (프로젝트, 빌드, 배포 등)
- 로컬 개발 및 CI/CD 파이프라인에서 사용 가능

---

## 설치

### Windows

```powershell
# 1. OpenShift 웹사이트에서 다운로드
# https://mirror.openshift.com/pub/openshift-v4/clients/ocp/latest/

# 2. ZIP 압축 해제

# 3. PATH에 추가
$env:PATH += ";C:\path\to\oc"

# 4. 설치 확인
oc version
```

### Linux

```bash
# 1. 다운로드
wget https://mirror.openshift.com/pub/openshift-v4/clients/ocp/latest/openshift-client-linux.tar.gz

# 2. 압축 해제
tar -xvf openshift-client-linux.tar.gz

# 3. PATH로 이동
sudo mv oc kubectl /usr/local/bin/

# 4. 실행 권한 부여
sudo chmod +x /usr/local/bin/oc

# 5. 설치 확인
oc version
```

### macOS

```bash
# Homebrew 사용
brew install openshift-cli

# 또는 수동 설치
curl -O https://mirror.openshift.com/pub/openshift-v4/clients/ocp/latest/openshift-client-mac.tar.gz
tar -xvf openshift-client-mac.tar.gz
sudo mv oc kubectl /usr/local/bin/
```

---

## 기본 사용법

### 로그인 및 인증

```bash
# 1. 토큰으로 로그인
oc login https://api.cluster-url.com:6443 --token=<your-token>

# 2. 사용자명/비밀번호로 로그인
oc login https://api.cluster-url.com:6443 -u <username> -p <password>

# 3. 현재 사용자 확인
oc whoami

# 4. 현재 서버 확인
oc whoami --show-server

# 5. 토큰 확인
oc whoami --show-token

# 6. 로그아웃
oc logout
```

### 컨텍스트 관리

```bash
# 현재 컨텍스트 확인
oc config current-context

# 모든 컨텍스트 목록
oc config get-contexts

# 컨텍스트 전환
oc config use-context <context-name>

# 컨텍스트 삭제
oc config delete-context <context-name>
```

---

## 프로젝트 관리

### 프로젝트 생성 및 관리

```bash
# 프로젝트 생성
oc new-project my-project

# 상세 정보와 함께 생성
oc new-project my-project \
  --display-name="My Application" \
  --description="프로젝트 설명"

# 프로젝트 목록 조회
oc get projects

# 프로젝트 상세 정보
oc describe project my-project

# 프로젝트 전환
oc project my-project

# 현재 프로젝트 확인
oc project

# 프로젝트 삭제
oc delete project my-project
```

### 프로젝트 상태 확인

```bash
# 프로젝트의 모든 리소스 확인
oc get all

# 특정 타입의 리소스만 확인
oc get pods
oc get services
oc get deployments
oc get routes

# 상세 정보
oc get all -o wide
```

---

## 애플리케이션 배포

### 방법 1: Git 저장소에서 배포

```bash
# 기본 배포
oc new-app https://github.com/user/repo.git

# 특정 브랜치 지정
oc new-app https://github.com/user/repo.git#develop

# 특정 언어/빌더 이미지 지정
oc new-app python~https://github.com/user/python-app.git

# 이름 지정
oc new-app https://github.com/user/repo.git --name=my-app

# 환경 변수와 함께
oc new-app https://github.com/user/repo.git \
  --name=my-app \
  -e DATABASE_URL=postgresql://...
```

### 방법 2: Docker 이미지에서 배포

```bash
# 공개 이미지 배포
oc new-app nginx:latest

# Docker Hub 이미지
oc new-app docker.io/library/redis:alpine

# 프라이빗 레지스트리 이미지
oc new-app myregistry.com/myorg/myapp:v1.0

# 포트 지정
oc new-app nginx:latest --name=web-server -l app=web
```

### 방법 3: 템플릿 사용

```bash
# 사용 가능한 템플릿 목록
oc get templates -n openshift

# 템플릿으로 배포
oc new-app --template=nodejs-mongodb-example

# 파라미터와 함께
oc new-app --template=mysql-persistent \
  -p MYSQL_USER=admin \
  -p MYSQL_PASSWORD=secret \
  -p MYSQL_DATABASE=mydb
```

### 방법 4: YAML/JSON 파일 사용

```bash
# YAML 파일로 배포
oc apply -f deployment.yaml

# 여러 파일 한번에
oc apply -f ./manifests/

# URL에서 직접 적용
oc apply -f https://raw.githubusercontent.com/user/repo/main/deploy.yaml
```

---

## 리소스 관리

### Pod 관리

```bash
# Pod 목록
oc get pods

# 상세 정보
oc describe pod <pod-name>

# Pod 로그 확인
oc logs <pod-name>

# 실시간 로그
oc logs -f <pod-name>

# 특정 컨테이너 로그
oc logs <pod-name> -c <container-name>

# Pod에 접속
oc exec -it <pod-name> -- /bin/bash

# Pod 삭제
oc delete pod <pod-name>

# 강제 삭제
oc delete pod <pod-name> --force --grace-period=0
```

### Deployment 관리

```bash
# Deployment 목록
oc get deployments

# Deployment 생성
oc create deployment my-app --image=nginx:latest

# 스케일 조정
oc scale deployment my-app --replicas=3

# 이미지 업데이트
oc set image deployment/my-app my-app=nginx:1.21

# 롤아웃 상태 확인
oc rollout status deployment/my-app

# 롤아웃 히스토리
oc rollout history deployment/my-app

# 이전 버전으로 롤백
oc rollout undo deployment/my-app

# 특정 리비전으로 롤백
oc rollout undo deployment/my-app --to-revision=2

# 일시정지/재개
oc rollout pause deployment/my-app
oc rollout resume deployment/my-app
```

### Service 관리

```bash
# Service 목록
oc get services
oc get svc

# Service 생성
oc expose deployment my-app --port=8080

# Service 상세 정보
oc describe service my-app

# Service 삭제
oc delete service my-app
```

### ConfigMap 관리

```bash
# ConfigMap 생성 (리터럴 값)
oc create configmap app-config \
  --from-literal=LOG_LEVEL=debug \
  --from-literal=APP_ENV=production

# 파일에서 생성
oc create configmap app-config --from-file=config.properties

# 디렉토리에서 생성
oc create configmap app-config --from-file=./config/

# ConfigMap 목록
oc get configmaps

# ConfigMap 내용 확인
oc describe configmap app-config

# ConfigMap 편집
oc edit configmap app-config

# ConfigMap 삭제
oc delete configmap app-config
```

### Secret 관리

```bash
# Generic Secret 생성
oc create secret generic db-credentials \
  --from-literal=username=admin \
  --from-literal=password=secret123

# 파일에서 Secret 생성
oc create secret generic ssh-key --from-file=id_rsa=~/.ssh/id_rsa

# Docker 레지스트리 Secret
oc create secret docker-registry my-registry \
  --docker-server=myregistry.com \
  --docker-username=user \
  --docker-password=password \
  --docker-email=user@example.com

# TLS Secret
oc create secret tls my-tls-secret \
  --cert=path/to/cert.crt \
  --key=path/to/cert.key

# Secret 목록
oc get secrets

# Secret 내용 확인 (base64 디코딩)
oc get secret db-credentials -o jsonpath='{.data.password}' | base64 -d

# Secret 삭제
oc delete secret db-credentials
```

---

## 로그 및 디버깅

### 로그 확인

```bash
# 기본 로그
oc logs <pod-name>

# 실시간 로그 (tail -f)
oc logs -f <pod-name>

# 이전 Pod 로그 (crashed pod)
oc logs <pod-name> --previous

# 마지막 N줄만
oc logs <pod-name> --tail=50

# 타임스탬프 포함
oc logs <pod-name> --timestamps

# 특정 컨테이너 로그
oc logs <pod-name> -c <container-name>

# 모든 Pod 로그
oc logs -l app=my-app

# 특정 시간 이후 로그
oc logs <pod-name> --since=1h
oc logs <pod-name> --since=2024-01-01T10:00:00Z
```

### 디버깅

```bash
# Pod 상세 정보
oc describe pod <pod-name>

# 이벤트 확인
oc get events --sort-by='.lastTimestamp'

# 리소스 사용량 확인
oc adm top pods
oc adm top nodes

# Pod 내부 접속
oc exec -it <pod-name> -- /bin/bash

# 특정 명령 실행
oc exec <pod-name> -- ls -la /app

# 디버그 Pod 실행
oc debug pod/<pod-name>

# 노드 디버깅
oc debug node/<node-name>

# Port forwarding
oc port-forward <pod-name> 8080:8080

# 파일 복사 (로컬 -> Pod)
oc cp /local/file.txt <pod-name>:/remote/path/

# 파일 복사 (Pod -> 로컬)
oc cp <pod-name>:/remote/file.txt /local/path/
```

---

## 네트워킹

### Route 관리

```bash
# Service를 외부에 노출 (Route 생성)
oc expose service my-app

# 호스트명 지정
oc expose service my-app --hostname=myapp.example.com

# TLS 적용
oc create route edge my-app-tls \
  --service=my-app \
  --hostname=myapp.example.com \
  --cert=cert.crt \
  --key=cert.key

# Passthrough TLS
oc create route passthrough my-app-passthrough \
  --service=my-app \
  --hostname=secure.example.com

# Route 목록
oc get routes

# Route URL 확인
oc get route my-app -o jsonpath='{.spec.host}'

# Route 삭제
oc delete route my-app
```

### Ingress 관리

```bash
# Ingress 생성 (YAML)
cat <<EOF | oc apply -f -
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: my-ingress
spec:
  rules:
  - host: myapp.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: my-app
            port:
              number: 8080
EOF

# Ingress 목록
oc get ingress

# Ingress 상세 정보
oc describe ingress my-ingress
```

### NetworkPolicy

```bash
# NetworkPolicy 생성
cat <<EOF | oc apply -f -
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend
spec:
  podSelector:
    matchLabels:
      app: backend
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: frontend
    ports:
    - protocol: TCP
      port: 8080
EOF

# NetworkPolicy 목록
oc get networkpolicies
```

---

## 스토리지

### PersistentVolumeClaim (PVC)

```bash
# PVC 생성
cat <<EOF | oc apply -f -
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: my-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
  storageClassName: standard
EOF

# PVC 목록
oc get pvc

# PVC 상세 정보
oc describe pvc my-pvc

# PVC 삭제
oc delete pvc my-pvc
```

### Volume 마운트

```bash
# Deployment에 Volume 추가
oc set volume deployment/my-app \
  --add \
  --name=data-volume \
  --type=persistentVolumeClaim \
  --claim-name=my-pvc \
  --mount-path=/data

# ConfigMap을 Volume으로 마운트
oc set volume deployment/my-app \
  --add \
  --name=config \
  --type=configmap \
  --configmap-name=app-config \
  --mount-path=/etc/config

# Secret을 Volume으로 마운트
oc set volume deployment/my-app \
  --add \
  --name=secret \
  --type=secret \
  --secret-name=db-credentials \
  --mount-path=/etc/secrets
```

---

## 권한 관리

### RBAC (Role-Based Access Control)

```bash
# 사용자에게 프로젝트 권한 부여
oc adm policy add-role-to-user admin user@example.com

# 일반 사용자 권한
oc adm policy add-role-to-user edit user@example.com
oc adm policy add-role-to-user view user@example.com

# 그룹에 권한 부여
oc adm policy add-role-to-group edit developers

# ServiceAccount에 권한 부여
oc adm policy add-role-to-user admin -z my-service-account

# 권한 제거
oc adm policy remove-role-from-user admin user@example.com

# 현재 사용자 권한 확인
oc auth can-i create pods
oc auth can-i delete deployments

# 다른 사용자 권한 확인
oc auth can-i get pods --as=user@example.com
```

### ServiceAccount

```bash
# ServiceAccount 생성
oc create serviceaccount my-sa

# ServiceAccount 목록
oc get serviceaccounts

# Deployment에 ServiceAccount 할당
oc set serviceaccount deployment/my-app my-sa

# ServiceAccount 토큰 확인
oc serviceaccounts get-token my-sa
```

---

## 고급 기능

### 빌드 및 ImageStream

```bash
# BuildConfig 생성
oc new-build https://github.com/user/repo.git \
  --name=my-build \
  --strategy=docker

# 빌드 시작
oc start-build my-build

# Git 소스로 빌드
oc start-build my-build --from-dir=.

# 빌드 로그 확인
oc logs -f bc/my-build

# 빌드 상태 확인
oc get builds

# ImageStream 목록
oc get imagestreams

# ImageStream 태그 확인
oc get imagestreamtag
```

### 템플릿

```bash
# 템플릿 생성
oc create -f template.yaml

# 템플릿 목록
oc get templates

# 템플릿으로 리소스 생성
oc process -f template.yaml | oc apply -f -

# 파라미터 지정
oc process -f template.yaml \
  -p PARAM1=value1 \
  -p PARAM2=value2 | oc apply -f -

# 템플릿 파라미터 확인
oc process --parameters -f template.yaml
```

### CronJob

```bash
# CronJob 생성
oc create cronjob my-job \
  --image=busybox \
  --schedule="*/5 * * * *" \
  -- /bin/sh -c "date; echo Hello"

# CronJob 목록
oc get cronjobs

# 수동으로 Job 실행
oc create job my-job-manual --from=cronjob/my-job

# Job 목록
oc get jobs

# Job 로그
oc logs job/my-job-manual
```

### Autoscaling

```bash
# HorizontalPodAutoscaler 생성
oc autoscale deployment my-app \
  --min=2 \
  --max=10 \
  --cpu-percent=80

# HPA 목록
oc get hpa

# HPA 상세 정보
oc describe hpa my-app

# HPA 삭제
oc delete hpa my-app
```

---

## 유용한 팁

### 자주 사용하는 명령어 조합

```bash
# 모든 리소스 한눈에 보기
oc get all -o wide

# JSON 형식으로 출력
oc get pod my-pod -o json

# YAML 형식으로 출력
oc get deployment my-app -o yaml

# 특정 필드만 추출
oc get pods -o jsonpath='{.items[*].metadata.name}'

# 라벨로 필터링
oc get pods -l app=my-app

# 여러 리소스 한번에
oc get pods,services,deployments

# Watch 모드 (실시간 업데이트)
oc get pods -w

# 모든 네임스페이스
oc get pods --all-namespaces
```

### Alias 설정

```bash
# ~/.bashrc 또는 ~/.zshrc에 추가
alias k='oc'
alias kgp='oc get pods'
alias kgs='oc get services'
alias kgd='oc get deployments'
alias kga='oc get all'
alias kdp='oc describe pod'
alias kl='oc logs'
alias kx='oc exec -it'
```

### 리소스 내보내기

```bash
# YAML로 내보내기 (metadata 정리)
oc get deployment my-app -o yaml --export > deployment.yaml

# 여러 리소스 내보내기
oc get all -o yaml > all-resources.yaml

# 특정 타입만
oc get configmaps,secrets -o yaml > configs.yaml
```

### 리소스 편집

```bash
# 에디터로 편집
oc edit deployment my-app

# PATCH로 수정
oc patch deployment my-app \
  -p '{"spec":{"replicas":5}}'

# JSON Patch
oc patch deployment my-app \
  --type=json \
  -p '[{"op":"replace","path":"/spec/replicas","value":5}]'
```

### 컨텍스트 전환 단축키

```bash
# 빠른 프로젝트 전환
oc project dev
oc project prod

# 컨텍스트 별칭 설정
oc config set-context dev --cluster=cluster1 --namespace=dev-ns
oc config use-context dev
```

---

## 문제 해결

### 일반적인 문제

**1. Pod가 시작하지 않음**
```bash
# Pod 상태 확인
oc describe pod <pod-name>

# 이벤트 확인
oc get events --sort-by='.lastTimestamp'

# 이미지 Pull 문제
oc describe pod <pod-name> | grep -i "image"
```

**2. 서비스 연결 안 됨**
```bash
# Service 엔드포인트 확인
oc get endpoints

# Service와 Pod 라벨 매칭 확인
oc get pods --show-labels
oc get service <service-name> -o yaml | grep selector
```

**3. Route 접근 안 됨**
```bash
# Route 상태 확인
oc get route <route-name> -o yaml

# Ingress Controller 확인
oc get pods -n openshift-ingress
```

**4. 권한 문제**
```bash
# 현재 권한 확인
oc auth can-i <verb> <resource>

# 예: oc auth can-i create pods
```

---

## 참고 자료

- [OpenShift 공식 문서](https://docs.openshift.com/)
- [oc CLI 레퍼런스](https://docs.openshift.com/container-platform/latest/cli_reference/openshift_cli/developer-cli-commands.html)
- [Kubernetes 문서](https://kubernetes.io/docs/)

---

**문서 버전**: 1.0
**최종 수정일**: 2025-10-17
**작성자**: Claude Code Assistant
