# OpenShift oc 명령어 완벽 가이드

이 가이드는 OpenShift CLI(`oc`)를 사용하여 Nginx Sample 애플리케이션을 관리하는 모든 명령어를 상세히 설명합니다.

## 목차

1. [기본 설정](#기본-설정)
2. [프로젝트 관리](#프로젝트-관리)
3. [애플리케이션 배포](#애플리케이션-배포)
4. [빌드 관리](#빌드-관리)
5. [Pod 관리](#pod-관리)
6. [Service와 Route 관리](#service와-route-관리)
7. [모니터링과 로깅](#모니터링과-로깅)
8. [스케일링과 업데이트](#스케일링과-업데이트)
9. [디버깅과 문제 해결](#디버깅과-문제-해결)
10. [고급 명령어](#고급-명령어)

---

## 기본 설정

### oc CLI 설치 확인

```bash
# 버전 확인
oc version

# 클라이언트와 서버 정보
oc version --short
```

### 클러스터 로그인

#### 토큰 기반 로그인 (권장)

```bash
# Web Console에서 토큰 복사 후
oc login --token=sha256~xxxxxxxxxxxxxxxx --server=https://api.cluster.example.com:6443
```

#### 사용자명/비밀번호 로그인

```bash
oc login https://api.cluster.example.com:6443
# Username: admin
# Password: ********
```

#### 현재 사용자 확인

```bash
# 로그인된 사용자 확인
oc whoami

# 사용자의 토큰 확인
oc whoami -t

# 현재 컨텍스트 확인
oc whoami --show-context

# 서버 URL 확인
oc whoami --show-server
```

### 클러스터 정보

```bash
# 클러스터 정보
oc cluster-info

# API 서버 상태
oc status

# 클러스터 버전
oc get clusterversion
```

### 로그아웃

```bash
oc logout
```

---

## 프로젝트 관리

### 프로젝트 목록 및 선택

```bash
# 사용 가능한 프로젝트 목록
oc projects

# 현재 프로젝트 확인
oc project

# 프로젝트 전환
oc project nginx-sample-dev
```

### 프로젝트 생성

```bash
# 기본 생성
oc new-project nginx-sample-dev

# 상세 정보와 함께 생성
oc new-project nginx-sample-dev \
  --display-name="Nginx Sample Development" \
  --description="Development environment for Nginx sample app"
```

### 프로젝트 정보 확인

```bash
# 프로젝트 상세 정보
oc describe project nginx-sample-dev

# 프로젝트의 리소스 쿼터
oc get resourcequota -n nginx-sample-dev

# 프로젝트의 제한 범위
oc get limitrange -n nginx-sample-dev
```

### 프로젝트 삭제

```bash
# 프로젝트 삭제 (주의!)
oc delete project nginx-sample-dev
```

---

## 애플리케이션 배포

### GitHub에서 새 애플리케이션 생성

#### 기본 배포

```bash
# Dockerfile 전략 사용 (권장)
oc new-app https://github.com/username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker

# 특정 브랜치 사용
oc new-app https://github.com/username/nginx-sample.git#develop \
  --name=nginx-sample \
  --strategy=docker

# 레이블 추가
oc new-app https://github.com/username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker \
  --labels=app=nginx-sample,env=dev,version=v1.0
```

#### 환경 변수와 함께 배포

```bash
oc new-app https://github.com/username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker \
  --env=ENVIRONMENT=production \
  --env=LOG_LEVEL=info
```

#### Private 저장소 사용

```bash
# SSH 키 Secret 생성
oc create secret generic github-ssh-secret \
  --from-file=ssh-privatekey=$HOME/.ssh/id_rsa \
  --type=kubernetes.io/ssh-auth

# 애플리케이션 생성
oc new-app git@github.com:username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker \
  --source-secret=github-ssh-secret

# 또는 HTTPS Token 사용
oc create secret generic github-token-secret \
  --from-literal=username=your-username \
  --from-literal=password=ghp_your_token \
  --type=kubernetes.io/basic-auth

oc new-app https://github.com/username/nginx-sample.git \
  --name=nginx-sample \
  --strategy=docker \
  --source-secret=github-token-secret
```

### 로컬 소스에서 배포

```bash
# 바이너리 빌드 생성
oc new-build --name=nginx-sample --binary --strategy=docker

# 로컬 디렉토리에서 빌드
cd /path/to/nginx-sample
oc start-build nginx-sample --from-dir=. --follow

# 애플리케이션 생성
oc new-app nginx-sample

# Service 노출
oc expose svc/nginx-sample
```

### YAML 파일에서 배포

```bash
# 단일 YAML 파일 적용
oc apply -f openshift.yaml

# 디렉토리의 모든 YAML 적용
oc apply -f ./k8s/

# 특정 리소스만 생성
oc create -f deployment.yaml

# Dry-run (실제로 생성하지 않고 확인)
oc apply -f openshift.yaml --dry-run=client

# 서버 측 검증
oc apply -f openshift.yaml --dry-run=server
```

---

## 빌드 관리

### 빌드 조회

```bash
# 빌드 목록
oc get builds

# BuildConfig 목록
oc get bc

# ImageStream 목록
oc get is

# 특정 빌드 상세 정보
oc describe build nginx-sample-1

# BuildConfig 상세 정보
oc describe bc nginx-sample
```

### 빌드 시작

```bash
# 최신 빌드 시작
oc start-build nginx-sample

# 빌드 시작하고 로그 따라가기
oc start-build nginx-sample --follow

# 빌드 시작하고 완료 대기
oc start-build nginx-sample --wait

# 로컬 소스로 빌드
oc start-build nginx-sample --from-dir=. --follow

# Git commit SHA 지정
oc start-build nginx-sample --commit=abc123
```

### 빌드 로그

```bash
# 최신 빌드 로그
oc logs -f bc/nginx-sample

# 특정 빌드 로그
oc logs build/nginx-sample-1

# 실시간 로그
oc logs -f build/nginx-sample-1

# 최근 N줄
oc logs build/nginx-sample-1 --tail=50
```

### 빌드 취소 및 삭제

```bash
# 실행 중인 빌드 취소
oc cancel-build nginx-sample-1

# 빌드 삭제
oc delete build nginx-sample-1

# 실패한 모든 빌드 삭제
oc delete builds --field-selector status=Failed

# 완료된 빌드 유지 개수 설정
oc patch bc nginx-sample -p '{"spec":{"successfulBuildsHistoryLimit":3}}'
oc patch bc nginx-sample -p '{"spec":{"failedBuildsHistoryLimit":2}}'
```

### BuildConfig 수정

```bash
# 환경 변수 추가
oc set env bc/nginx-sample BUILD_ENV=production

# Webhook 재생성
oc set triggers bc/nginx-sample --remove-all
oc set triggers bc/nginx-sample --from-github
oc set triggers bc/nginx-sample --from-webhook

# Webhook URL 확인
oc describe bc nginx-sample | grep -A 1 "Webhook"

# 빌드 전략 변경
oc patch bc nginx-sample -p '{"spec":{"strategy":{"dockerStrategy":{"dockerfilePath":"Dockerfile.prod"}}}}'
```

---

## Pod 관리

### Pod 조회

```bash
# 모든 Pod 목록
oc get pods

# 상세 정보와 함께
oc get pods -o wide

# 특정 레이블의 Pod
oc get pods -l app=nginx-sample

# 특정 Pod 상세 정보
oc describe pod nginx-sample-xxxxx-xxxxx

# Pod의 YAML 확인
oc get pod nginx-sample-xxxxx-xxxxx -o yaml

# Pod의 JSON 확인
oc get pod nginx-sample-xxxxx-xxxxx -o json
```

### Pod 로그

```bash
# Pod 로그 확인
oc logs nginx-sample-xxxxx-xxxxx

# 실시간 로그
oc logs -f nginx-sample-xxxxx-xxxxx

# 이전 Pod 로그 (재시작된 경우)
oc logs nginx-sample-xxxxx-xxxxx --previous

# 최근 N줄
oc logs nginx-sample-xxxxx-xxxxx --tail=100

# 특정 시간 이후 로그
oc logs nginx-sample-xxxxx-xxxxx --since=1h

# 컨테이너가 여러 개인 경우
oc logs nginx-sample-xxxxx-xxxxx -c nginx

# Deployment의 모든 Pod 로그
oc logs deployment/nginx-sample --all-containers=true
```

### Pod 명령 실행

```bash
# Pod 내부 접속 (interactive shell)
oc rsh nginx-sample-xxxxx-xxxxx

# 특정 명령 실행
oc exec nginx-sample-xxxxx-xxxxx -- ls -la /usr/share/nginx/html

# 여러 명령 실행
oc exec nginx-sample-xxxxx-xxxxx -- sh -c "whoami && pwd && ls -la"

# 파일 복사 (로컬 → Pod)
oc cp /local/path/file.txt nginx-sample-xxxxx-xxxxx:/tmp/file.txt

# 파일 복사 (Pod → 로컬)
oc cp nginx-sample-xxxxx-xxxxx:/var/log/nginx/access.log ./access.log
```

### Pod 디버깅

```bash
# Pod 이벤트 확인
oc get events --field-selector involvedObject.name=nginx-sample-xxxxx-xxxxx

# Pod의 리소스 사용량
oc adm top pod nginx-sample-xxxxx-xxxxx

# 디버그 Pod 생성 (문제 있는 Pod 복제)
oc debug pod/nginx-sample-xxxxx-xxxxx

# 디버그 Deployment
oc debug deployment/nginx-sample
```

### Pod 삭제

```bash
# 특정 Pod 삭제
oc delete pod nginx-sample-xxxxx-xxxxx

# 강제 삭제
oc delete pod nginx-sample-xxxxx-xxxxx --force --grace-period=0

# 특정 레이블의 모든 Pod 삭제
oc delete pods -l app=nginx-sample
```

---

## Service와 Route 관리

### Service 조회

```bash
# Service 목록
oc get svc

# Service 상세 정보
oc describe svc nginx-sample

# Service의 엔드포인트 확인
oc get endpoints nginx-sample
```

### Service 생성

```bash
# Deployment를 Service로 노출
oc expose deployment nginx-sample --port=8080

# 특정 포트로 Service 생성
oc expose deployment nginx-sample --port=80 --target-port=8080

# 레이블 선택자로 Service 생성
oc create service clusterip nginx-sample --tcp=8080:8080
```

### Service 수정

```bash
# Service 포트 변경
oc patch svc nginx-sample -p '{"spec":{"ports":[{"port":80,"targetPort":8080}]}}'

# Service 타입 변경
oc patch svc nginx-sample -p '{"spec":{"type":"NodePort"}}'
```

### Route 조회

```bash
# Route 목록
oc get route

# Route 상세 정보
oc describe route nginx-sample

# Route URL만 출력
oc get route nginx-sample -o jsonpath='{.spec.host}'

# 전체 URL 출력
echo "https://$(oc get route nginx-sample -o jsonpath='{.spec.host}')"
```

### Route 생성

```bash
# Service를 외부에 노출 (HTTP)
oc expose service nginx-sample

# HTTPS Route 생성 (권장)
oc create route edge nginx-sample --service=nginx-sample

# 커스텀 호스트명으로 Route 생성
oc create route edge nginx-sample \
  --service=nginx-sample \
  --hostname=nginx-sample.apps.example.com

# Path 기반 라우팅
oc create route edge nginx-sample \
  --service=nginx-sample \
  --path=/app

# TLS 인증서 사용
oc create route edge nginx-sample \
  --service=nginx-sample \
  --cert=tls.crt \
  --key=tls.key \
  --ca-cert=ca.crt
```

### Route 수정

```bash
# Route 호스트명 변경
oc patch route nginx-sample -p '{"spec":{"host":"new-hostname.apps.example.com"}}'

# TLS 설정 변경
oc patch route nginx-sample -p '{"spec":{"tls":{"termination":"reencrypt"}}}'

# Insecure 트래픽 정책 변경
oc patch route nginx-sample -p '{"spec":{"tls":{"insecureEdgeTerminationPolicy":"Redirect"}}}'
```

### Route 삭제

```bash
oc delete route nginx-sample
```

---

## 모니터링과 로깅

### 리소스 사용량

```bash
# Pod 리소스 사용량
oc adm top pods

# 특정 네임스페이스
oc adm top pods -n nginx-sample-dev

# Node 리소스 사용량
oc adm top nodes

# 정렬
oc adm top pods --sort-by=memory
oc adm top pods --sort-by=cpu
```

### 이벤트 모니터링

```bash
# 모든 이벤트
oc get events

# 시간순 정렬
oc get events --sort-by='.lastTimestamp'

# 특정 리소스 타입
oc get events --field-selector involvedObject.kind=Pod

# 특정 네임스페이스
oc get events -n nginx-sample-dev

# 실시간 이벤트 감시
oc get events -w
```

### 애플리케이션 상태

```bash
# 전체 상태 확인
oc status

# 상세 상태
oc status -v

# 특정 앱의 상태
oc status -l app=nginx-sample
```

### 리소스 전체 조회

```bash
# 모든 리소스
oc get all

# 특정 앱의 모든 리소스
oc get all -l app=nginx-sample

# 특정 타입의 모든 리소스
oc get deployments,services,routes

# 모든 네임스페이스
oc get pods --all-namespaces
```

---

## 스케일링과 업데이트

### 수동 스케일링

```bash
# Replica 수 변경
oc scale deployment/nginx-sample --replicas=3

# ReplicaSet 스케일
oc scale rs/nginx-sample-xxxxx --replicas=5

# 현재 Replica 수 확인
oc get deployment nginx-sample
```

### 자동 스케일링 (HPA)

```bash
# HorizontalPodAutoscaler 생성
oc autoscale deployment/nginx-sample \
  --min=2 \
  --max=10 \
  --cpu-percent=80

# HPA 상태 확인
oc get hpa

# HPA 상세 정보
oc describe hpa nginx-sample

# HPA 수정
oc patch hpa nginx-sample -p '{"spec":{"maxReplicas":15}}'

# HPA 삭제
oc delete hpa nginx-sample
```

### 이미지 업데이트

```bash
# 새 빌드 시작
oc start-build nginx-sample --follow

# 이미지 직접 변경
oc set image deployment/nginx-sample \
  nginx=image-registry.openshift-image-registry.svc:5000/nginx-sample-dev/nginx-sample:v2

# 이미지 태그 확인
oc get is nginx-sample
```

### 롤링 업데이트

```bash
# 롤아웃 상태 확인
oc rollout status deployment/nginx-sample

# 롤아웃 히스토리
oc rollout history deployment/nginx-sample

# 특정 리비전 상세 정보
oc rollout history deployment/nginx-sample --revision=2

# 롤아웃 일시 중지
oc rollout pause deployment/nginx-sample

# 롤아웃 재개
oc rollout resume deployment/nginx-sample

# 롤아웃 재시작 (재배포)
oc rollout restart deployment/nginx-sample
```

### 롤백

```bash
# 이전 버전으로 롤백
oc rollout undo deployment/nginx-sample

# 특정 리비전으로 롤백
oc rollout undo deployment/nginx-sample --to-revision=3

# 롤백 확인
oc rollout status deployment/nginx-sample
```

### 리소스 제한 설정

```bash
# CPU/메모리 리소스 설정
oc set resources deployment/nginx-sample \
  --requests=cpu=100m,memory=128Mi \
  --limits=cpu=500m,memory=512Mi

# 특정 컨테이너의 리소스 설정
oc set resources deployment/nginx-sample \
  -c nginx \
  --requests=cpu=100m,memory=64Mi \
  --limits=cpu=200m,memory=128Mi

# 리소스 제한 확인
oc describe deployment nginx-sample | grep -A 5 "Limits"
```

### 환경 변수 관리

```bash
# 환경 변수 추가
oc set env deployment/nginx-sample ENVIRONMENT=production

# 여러 환경 변수 추가
oc set env deployment/nginx-sample \
  ENVIRONMENT=production \
  LOG_LEVEL=info \
  DEBUG=false

# 환경 변수 확인
oc set env deployment/nginx-sample --list

# 환경 변수 제거
oc set env deployment/nginx-sample ENVIRONMENT-

# ConfigMap에서 환경 변수 가져오기
oc set env deployment/nginx-sample --from=configmap/nginx-config

# Secret에서 환경 변수 가져오기
oc set env deployment/nginx-sample --from=secret/nginx-secret
```

---

## 디버깅과 문제 해결

### Health Check (Probe) 설정

```bash
# Liveness Probe 설정
oc set probe deployment/nginx-sample \
  --liveness \
  --get-url=http://:8080/health \
  --initial-delay-seconds=10 \
  --period-seconds=30 \
  --timeout-seconds=3 \
  --failure-threshold=3

# Readiness Probe 설정
oc set probe deployment/nginx-sample \
  --readiness \
  --get-url=http://:8080/health \
  --initial-delay-seconds=5 \
  --period-seconds=10 \
  --timeout-seconds=3 \
  --failure-threshold=3

# Probe 제거
oc set probe deployment/nginx-sample --liveness --remove
oc set probe deployment/nginx-sample --readiness --remove
```

### 로그 수집

```bash
# 여러 Pod의 로그 수집
oc logs -l app=nginx-sample --tail=100

# 타임스탬프 포함
oc logs nginx-sample-xxxxx-xxxxx --timestamps

# 로그를 파일로 저장
oc logs nginx-sample-xxxxx-xxxxx > nginx-logs.txt

# 모든 컨테이너 로그
oc logs nginx-sample-xxxxx-xxxxx --all-containers=true
```

### Port Forward

```bash
# 로컬에서 Pod 포트에 접속
oc port-forward pod/nginx-sample-xxxxx-xxxxx 8080:8080

# Service에 Port Forward
oc port-forward service/nginx-sample 8080:8080

# 백그라운드 실행
oc port-forward pod/nginx-sample-xxxxx-xxxxx 8080:8080 &

# 브라우저에서 테스트
# http://localhost:8080
```

### 리소스 검증

```bash
# Deployment 검증
oc get deployment nginx-sample -o yaml | oc apply --dry-run=client -f -

# 리소스 정합성 확인
oc describe deployment nginx-sample
oc describe pod nginx-sample-xxxxx-xxxxx
oc get events --sort-by='.lastTimestamp' | grep nginx-sample
```

### 네트워크 디버깅

```bash
# Pod 내부에서 네트워크 테스트
oc exec nginx-sample-xxxxx-xxxxx -- curl -I http://localhost:8080/health

# Service 접속 테스트
oc exec nginx-sample-xxxxx-xxxxx -- curl http://nginx-sample:8080

# DNS 확인
oc exec nginx-sample-xxxxx-xxxxx -- nslookup nginx-sample

# 디버그 Pod로 네트워크 테스트
oc run debug-pod --image=nicolaka/netshoot -it --rm -- /bin/bash
# Pod 내부에서: curl http://nginx-sample:8080
```

---

## 고급 명령어

### ConfigMap 관리

```bash
# ConfigMap 생성 (파일에서)
oc create configmap nginx-config --from-file=nginx.conf

# ConfigMap 생성 (literal 값)
oc create configmap app-config \
  --from-literal=environment=production \
  --from-literal=log_level=info

# ConfigMap 확인
oc get configmap nginx-config -o yaml

# ConfigMap을 볼륨으로 마운트
oc set volume deployment/nginx-sample \
  --add \
  --name=config-volume \
  --mount-path=/etc/nginx \
  --configmap-name=nginx-config

# ConfigMap 수정
oc edit configmap nginx-config

# ConfigMap 삭제
oc delete configmap nginx-config
```

### Secret 관리

```bash
# Secret 생성 (generic)
oc create secret generic db-secret \
  --from-literal=username=admin \
  --from-literal=password=secretpassword

# Secret 생성 (TLS)
oc create secret tls tls-secret \
  --cert=tls.crt \
  --key=tls.key

# Secret 확인
oc get secret db-secret -o yaml

# Secret을 환경 변수로 사용
oc set env deployment/nginx-sample --from=secret/db-secret

# Secret을 볼륨으로 마운트
oc set volume deployment/nginx-sample \
  --add \
  --name=secret-volume \
  --mount-path=/etc/secrets \
  --secret-name=db-secret

# Secret 삭제
oc delete secret db-secret
```

### 레이블과 어노테이션

```bash
# 레이블 추가
oc label deployment nginx-sample environment=production

# 레이블 수정
oc label deployment nginx-sample environment=staging --overwrite

# 레이블 제거
oc label deployment nginx-sample environment-

# 레이블로 리소스 조회
oc get all -l environment=production

# 어노테이션 추가
oc annotate deployment nginx-sample description="Nginx web server"

# 어노테이션 제거
oc annotate deployment nginx-sample description-
```

### 리소스 Export/Import

```bash
# 리소스를 YAML로 Export
oc get deployment nginx-sample -o yaml > deployment.yaml

# 민감 정보 제거하고 Export
oc get deployment nginx-sample -o yaml --export > deployment-clean.yaml

# 모든 리소스 Export
oc get all -l app=nginx-sample -o yaml > all-resources.yaml

# Import
oc apply -f deployment.yaml
```

### 권한 관리

```bash
# 현재 사용자 권한 확인
oc auth can-i create pods

# 특정 사용자 권한 확인
oc auth can-i create pods --as=user@example.com

# Service Account 생성
oc create serviceaccount nginx-sa

# Role 부여
oc adm policy add-role-to-user view nginx-sa

# 사용자에게 프로젝트 액세스 권한 부여
oc adm policy add-role-to-user edit user@example.com
```

### 쿼터와 제한

```bash
# ResourceQuota 확인
oc get resourcequota

# LimitRange 확인
oc get limitrange

# ResourceQuota 생성
oc create quota dev-quota \
  --hard=pods=10,services=5,replicationcontrollers=5

# LimitRange 생성 (YAML 파일 사용)
oc apply -f limitrange.yaml
```

---

## 일괄 작업 명령어

### 리소스 정리

```bash
# 특정 앱의 모든 리소스 삭제
oc delete all -l app=nginx-sample

# BuildConfig와 ImageStream 포함 삭제
oc delete all,bc,is -l app=nginx-sample

# 완료된 Pod 삭제
oc delete pods --field-selector=status.phase==Succeeded

# 실패한 빌드 삭제
oc delete builds --field-selector status=Failed
```

### 배치 작업

```bash
# 여러 리소스 동시 생성
oc apply -f deployment.yaml,service.yaml,route.yaml

# 디렉토리의 모든 YAML 적용
oc apply -f ./manifests/

# 재귀적으로 적용
oc apply -R -f ./k8s/
```

---

## 유용한 팁과 단축키

### 출력 포맷

```bash
# Wide 출력 (추가 정보)
oc get pods -o wide

# YAML 출력
oc get deployment nginx-sample -o yaml

# JSON 출력
oc get deployment nginx-sample -o json

# JSONPath 사용
oc get pods -o jsonpath='{.items[*].metadata.name}'

# Custom Columns
oc get pods -o custom-columns=NAME:.metadata.name,STATUS:.status.phase

# 레이블 표시
oc get pods --show-labels
```

### Watch 모드

```bash
# 변경 사항 실시간 감시
oc get pods -w

# 빌드 진행 상황 감시
oc get builds -w

# 이벤트 감시
oc get events -w
```

### 별칭 설정

Bash/Zsh 설정 파일(`~/.bashrc` 또는 `~/.zshrc`)에 추가:

```bash
# 기본 별칭
alias ocg='oc get'
alias ocd='oc describe'
alias ocl='oc logs'
alias oce='oc exec'
alias ocp='oc project'

# 자주 사용하는 명령어
alias ocgp='oc get pods'
alias ocgs='oc get svc'
alias ocgr='oc get route'
alias ocgd='oc get deployment'
alias ocgb='oc get builds'

# 로그 별칭
alias oclf='oc logs -f'
alias oclp='oc logs -f --previous'

# 실시간 감시
alias ocwp='oc get pods -w'
alias ocwb='oc get builds -w'
```

---

## 문제별 해결 명령어

### Pod가 Pending 상태

```bash
# Pod 이벤트 확인
oc describe pod nginx-sample-xxxxx-xxxxx

# 노드 리소스 확인
oc adm top nodes

# ResourceQuota 확인
oc get resourcequota
```

### Pod가 CrashLoopBackOff

```bash
# Pod 로그 확인
oc logs nginx-sample-xxxxx-xxxxx
oc logs nginx-sample-xxxxx-xxxxx --previous

# Pod 이벤트 확인
oc describe pod nginx-sample-xxxxx-xxxxx

# 디버그 Pod 실행
oc debug pod/nginx-sample-xxxxx-xxxxx
```

### 빌드 실패

```bash
# 빌드 로그 확인
oc logs build/nginx-sample-1

# BuildConfig 확인
oc describe bc nginx-sample

# 빌드 재시작
oc start-build nginx-sample --follow
```

### Route 접속 불가

```bash
# Route 확인
oc get route nginx-sample

# Service 확인
oc get svc nginx-sample

# Endpoints 확인
oc get endpoints nginx-sample

# Pod 상태 확인
oc get pods -l app=nginx-sample
```

---

## 다음 단계

- **웹 테스트 가이드**: `TESTING_GUIDE.md` 참조
- **프로젝트 README**: `README.md` 참조

---

## 추가 리소스

- [oc CLI Reference](https://docs.openshift.com/container-platform/latest/cli_reference/openshift_cli/getting-started-cli.html)
- [oc Command Cheat Sheet](https://access.redhat.com/articles/2399521)
- [OpenShift Documentation](https://docs.openshift.com/)
- [Kubernetes Command Reference](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)
