# 웹 실행 테스트 가이드

이 가이드는 Nginx Sample 애플리케이션을 다양한 환경에서 테스트하는 방법을 설명합니다.

## 목차

1. [로컬 테스트 (Docker)](#로컬-테스트-docker)
2. [OpenShift 테스트](#openshift-테스트)
3. [기능 테스트](#기능-테스트)
4. [성능 테스트](#성능-테스트)
5. [보안 테스트](#보안-테스트)
6. [자동화 테스트](#자동화-테스트)
7. [모니터링 및 검증](#모니터링-및-검증)
8. [문제 해결](#문제-해결)

---

## 로컬 테스트 (Docker)

로컬 환경에서 Docker를 사용하여 애플리케이션을 테스트합니다.

### 1. Docker 빌드 및 실행

```bash
# 프로젝트 디렉토리로 이동
cd C:\Project\test\nginx-sample

# Docker 이미지 빌드
docker build -t nginx-sample:latest .

# 컨테이너 실행
docker run -d -p 8080:8080 --name nginx-sample nginx-sample:latest

# 컨테이너 로그 확인
docker logs -f nginx-sample
```

### 2. 로컬 브라우저 테스트

브라우저에서 다음 URL로 접속:

```
http://localhost:8080
```

**확인 사항**:
- 메인 페이지가 정상적으로 표시되는가?
- 스타일이 제대로 적용되었는가?
- 내비게이션 링크가 작동하는가?

### 3. 엔드포인트 테스트

#### curl을 사용한 테스트

```bash
# 메인 페이지
curl -I http://localhost:8080/

# About 페이지
curl -I http://localhost:8080/about.html

# Health Check 엔드포인트
curl http://localhost:8080/health

# CSS 파일
curl -I http://localhost:8080/style.css
```

**예상 응답**:
```
HTTP/1.1 200 OK
Server: nginx/1.25.3
Content-Type: text/html
```

#### PowerShell을 사용한 테스트 (Windows)

```powershell
# 메인 페이지 테스트
Invoke-WebRequest -Uri http://localhost:8080/ -Method Head

# Health Check 테스트
Invoke-RestMethod -Uri http://localhost:8080/health

# 응답 시간 측정
Measure-Command { Invoke-WebRequest -Uri http://localhost:8080/ }
```

### 4. 로그 확인

```bash
# 실시간 액세스 로그
docker exec nginx-sample tail -f /var/log/nginx/access.log

# 에러 로그
docker exec nginx-sample tail -f /var/log/nginx/error.log

# 최근 100줄
docker exec nginx-sample tail -n 100 /var/log/nginx/access.log
```

### 5. 컨테이너 정리

```bash
# 컨테이너 중지
docker stop nginx-sample

# 컨테이너 삭제
docker rm nginx-sample

# 이미지 삭제
docker rmi nginx-sample:latest
```

---

## OpenShift 테스트

OpenShift에 배포된 애플리케이션을 테스트합니다.

### 1. 배포 상태 확인

```bash
# OpenShift 로그인
oc login --token=xxx --server=https://api.cluster.example.com:6443

# 프로젝트 선택
oc project nginx-sample-dev

# 모든 리소스 확인
oc get all

# Pod 상태 확인
oc get pods

# 예상 출력:
# NAME                            READY   STATUS    RESTARTS   AGE
# nginx-sample-xxxxx-xxxxx        1/1     Running   0          5m
```

### 2. Route URL 가져오기

```bash
# Route URL 확인
oc get route nginx-sample

# URL만 추출
export APP_URL=$(oc get route nginx-sample -o jsonpath='{.spec.host}')
echo "Application URL: https://$APP_URL"
```

출력 예시:
```
Application URL: https://nginx-sample-nginx-sample-dev.apps.cluster.example.com
```

### 3. 브라우저 테스트

브라우저에서 Route URL로 접속:

```bash
# macOS/Linux
open https://$APP_URL

# Windows PowerShell
start https://$APP_URL

# WSL
explorer.exe https://$APP_URL
```

**확인 체크리스트**:
- [ ] HTTPS 연결이 정상적으로 작동하는가?
- [ ] 메인 페이지가 로드되는가?
- [ ] About 페이지로 이동이 가능한가?
- [ ] 스타일이 제대로 적용되었는가?
- [ ] 반응형 디자인이 작동하는가? (모바일, 태블릿, 데스크톱)

### 4. HTTP 요청 테스트

#### curl을 사용한 테스트

```bash
# URL 변수 설정
APP_URL=$(oc get route nginx-sample -o jsonpath='{.spec.host}')

# HTTP → HTTPS 리다이렉트 테스트
curl -I http://$APP_URL

# HTTPS 요청
curl -I https://$APP_URL

# Health Check
curl https://$APP_URL/health

# 응답 시간 측정
time curl -s -o /dev/null -w "%{http_code}\n" https://$APP_URL

# 상세 정보 출력
curl -w "\nHTTP Code: %{http_code}\nTime Total: %{time_total}s\n" \
  -s -o /dev/null https://$APP_URL
```

#### PowerShell 테스트 (Windows)

```powershell
# Route URL 가져오기
$APP_URL = oc get route nginx-sample -o jsonpath='{.spec.host}'

# HTTP 요청 테스트
Invoke-WebRequest -Uri "https://$APP_URL" -Method Get

# Health Check 테스트
Invoke-RestMethod -Uri "https://$APP_URL/health"

# 응답 시간 측정
Measure-Command {
    Invoke-WebRequest -Uri "https://$APP_URL" -UseBasicParsing
}

# 상태 코드만 확인
(Invoke-WebRequest -Uri "https://$APP_URL").StatusCode
```

### 5. Pod 로그 확인

```bash
# 실시간 로그
oc logs -f deployment/nginx-sample

# 최근 로그 100줄
oc logs deployment/nginx-sample --tail=100

# 특정 Pod의 로그
POD_NAME=$(oc get pods -l app=nginx-sample -o jsonpath='{.items[0].metadata.name}')
oc logs $POD_NAME

# 액세스 로그 확인
oc exec $POD_NAME -- tail -f /var/log/nginx/access.log
```

### 6. Health Check 검증

```bash
# Readiness Probe 상태 확인
oc get pods -o wide

# Pod 상세 정보에서 Probe 확인
oc describe pod $POD_NAME | grep -A 5 "Readiness"
oc describe pod $POD_NAME | grep -A 5 "Liveness"

# Health 엔드포인트 직접 테스트
curl https://$APP_URL/health

# 예상 응답: healthy
```

---

## 기능 테스트

애플리케이션의 각 기능을 상세히 테스트합니다.

### 1. 페이지 접근성 테스트

#### 모든 페이지 테스트

```bash
APP_URL=$(oc get route nginx-sample -o jsonpath='{.spec.host}')

# 메인 페이지
echo "Testing main page..."
curl -s -o /dev/null -w "Main Page: %{http_code}\n" https://$APP_URL/

# About 페이지
echo "Testing about page..."
curl -s -o /dev/null -w "About Page: %{http_code}\n" https://$APP_URL/about.html

# Health 엔드포인트
echo "Testing health endpoint..."
curl -s -o /dev/null -w "Health: %{http_code}\n" https://$APP_URL/health

# CSS 파일
echo "Testing CSS..."
curl -s -o /dev/null -w "CSS: %{http_code}\n" https://$APP_URL/style.css
```

**예상 출력**:
```
Main Page: 200
About Page: 200
Health: 200
CSS: 200
```

#### 404 에러 테스트

```bash
# 존재하지 않는 페이지
curl -I https://$APP_URL/nonexistent.html

# 예상: HTTP/1.1 404 Not Found
```

### 2. 정적 파일 캐싱 테스트

```bash
# CSS 파일 캐시 헤더 확인
curl -I https://$APP_URL/style.css | grep -i "cache-control"

# 예상 출력: Cache-Control: public, immutable
```

### 3. 보안 헤더 테스트

```bash
# 보안 헤더 확인
curl -I https://$APP_URL/ | grep -E "X-Frame-Options|X-Content-Type-Options|X-XSS-Protection"

# 예상 출력:
# X-Frame-Options: SAMEORIGIN
# X-Content-Type-Options: nosniff
# X-XSS-Protection: 1; mode=block
```

### 4. Gzip 압축 테스트

```bash
# Gzip 압축 확인
curl -H "Accept-Encoding: gzip" -I https://$APP_URL/style.css | grep -i "content-encoding"

# 예상 출력: Content-Encoding: gzip
```

### 5. 반응형 디자인 테스트

**브라우저 개발자 도구 사용**:

1. 브라우저에서 애플리케이션 열기
2. F12 키 또는 우클릭 → 검사
3. 반응형 디자인 모드 활성화 (Ctrl+Shift+M)
4. 다양한 화면 크기 테스트:
   - 모바일: 375x667 (iPhone SE)
   - 태블릿: 768x1024 (iPad)
   - 데스크톱: 1920x1080

**확인 사항**:
- [ ] 내비게이션이 작은 화면에서 조정되는가?
- [ ] 텍스트가 읽기 쉬운가?
- [ ] 이미지와 레이아웃이 적절히 조정되는가?

---

## 성능 테스트

애플리케이션의 성능을 측정하고 검증합니다.

### 1. 응답 시간 측정

#### curl을 사용한 측정

```bash
APP_URL=$(oc get route nginx-sample -o jsonpath='{.spec.host}')

# 상세 타이밍 정보
curl -w "\n\nDNS Lookup: %{time_namelookup}s\n\
TCP Connection: %{time_connect}s\n\
TLS Handshake: %{time_appconnect}s\n\
Server Processing: %{time_starttransfer}s\n\
Total Time: %{time_total}s\n" \
  -s -o /dev/null https://$APP_URL

# 10회 평균 응답 시간
for i in {1..10}; do
  curl -w "%{time_total}\n" -s -o /dev/null https://$APP_URL
done | awk '{sum+=$1; n++} END {print "Average: " sum/n "s"}'
```

### 2. Apache Bench (ab) 사용

```bash
# 설치 (필요시)
# Ubuntu/Debian: sudo apt-get install apache2-utils
# macOS: brew install httpd (ab 포함)
# Windows: https://www.apachelounge.com/download/

# 간단한 부하 테스트 (100 요청, 동시 10개)
ab -n 100 -c 10 https://$APP_URL/

# 더 높은 부하 (1000 요청, 동시 50개)
ab -n 1000 -c 50 https://$APP_URL/

# 결과 CSV로 저장
ab -n 100 -c 10 -g results.csv https://$APP_URL/
```

**중요 지표**:
- Requests per second (처리량)
- Time per request (평균 응답 시간)
- Failed requests (실패한 요청 수)

### 3. OpenShift에서 리소스 모니터링

```bash
# Pod 리소스 사용량 실시간 확인
oc adm top pod -l app=nginx-sample

# 부하 테스트 중 모니터링
watch -n 2 'oc adm top pod -l app=nginx-sample'

# 로그 실시간 확인
oc logs -f deployment/nginx-sample
```

### 4. 동시 접속 테스트

#### Siege 도구 사용

```bash
# 설치
# Ubuntu/Debian: sudo apt-get install siege
# macOS: brew install siege

# 10명의 동시 사용자, 1분간 테스트
siege -c 10 -t 1M https://$APP_URL

# 특정 URL 목록 테스트
cat > urls.txt <<EOF
https://$APP_URL/
https://$APP_URL/about.html
https://$APP_URL/health
EOF

siege -c 20 -t 2M -f urls.txt

# 결과 예시:
# Transactions: 1234 hits
# Availability: 100.00 %
# Response time: 0.15 secs
# Transaction rate: 20.57 trans/sec
```

### 5. 스케일링 테스트

```bash
# Replica를 3개로 증가
oc scale deployment/nginx-sample --replicas=3

# Pod 상태 확인
oc get pods -w

# 부하 분산 확인 (여러 번 요청 시 다른 Pod로 분산되는지)
for i in {1..10}; do
  curl -s https://$APP_URL/ | grep "hostname" || echo "Request $i completed"
done

# 리소스 사용량 확인
oc adm top pods -l app=nginx-sample

# 원래 Replica 수로 복원
oc scale deployment/nginx-sample --replicas=2
```

---

## 보안 테스트

애플리케이션의 보안을 검증합니다.

### 1. TLS/SSL 검증

```bash
APP_URL=$(oc get route nginx-sample -o jsonpath='{.spec.host}')

# SSL 인증서 정보 확인
echo | openssl s_client -connect $APP_URL:443 -servername $APP_URL 2>/dev/null | \
  openssl x509 -noout -text | grep -A 2 "Validity"

# TLS 버전 확인
curl -I --tlsv1.2 https://$APP_URL
curl -I --tlsv1.3 https://$APP_URL

# SSL Labs 테스트 (온라인)
# https://www.ssllabs.com/ssltest/analyze.html?d=$APP_URL
```

### 2. 보안 헤더 전체 검증

```bash
# 모든 보안 헤더 확인
curl -I https://$APP_URL/ | grep -E "^(X-|Strict-|Content-Security)"

# Security Headers 온라인 검사
# https://securityheaders.com/?q=https://$APP_URL
```

### 3. 취약점 스캔

#### nikto 사용

```bash
# 설치
# Ubuntu/Debian: sudo apt-get install nikto
# macOS: brew install nikto

# 기본 스캔
nikto -h https://$APP_URL

# 상세 스캔
nikto -h https://$APP_URL -Tuning 123bde
```

### 4. 포트 스캔

```bash
# nmap으로 포트 확인
nmap -p 80,443,8080 $APP_URL

# 예상: 80(filtered), 443(open), 8080(filtered)
```

### 5. HTTP 메서드 테스트

```bash
# 허용된 메서드 확인
curl -X OPTIONS -I https://$APP_URL

# 안전하지 않은 메서드 테스트 (차단되어야 함)
curl -X DELETE -I https://$APP_URL
curl -X PUT -I https://$APP_URL
curl -X TRACE -I https://$APP_URL
```

---

## 자동화 테스트

테스트를 자동화하여 반복 가능한 검증을 수행합니다.

### 1. 간단한 테스트 스크립트

#### Bash 스크립트 작성

`test-app.sh` 파일 생성:

```bash
#!/bin/bash

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# OpenShift에서 URL 가져오기
APP_URL=$(oc get route nginx-sample -o jsonpath='{.spec.host}')

if [ -z "$APP_URL" ]; then
  echo -e "${RED}ERROR: Could not get route URL${NC}"
  exit 1
fi

echo "Testing application at: https://$APP_URL"
echo "=========================================="

# 테스트 함수
test_endpoint() {
  local url=$1
  local expected_code=$2
  local name=$3

  echo -n "Testing $name... "

  status_code=$(curl -s -o /dev/null -w "%{http_code}" "$url")

  if [ "$status_code" -eq "$expected_code" ]; then
    echo -e "${GREEN}PASS${NC} ($status_code)"
    return 0
  else
    echo -e "${RED}FAIL${NC} (Expected: $expected_code, Got: $status_code)"
    return 1
  fi
}

# 테스트 실행
passed=0
failed=0

# 메인 페이지
test_endpoint "https://$APP_URL/" 200 "Main Page" && ((passed++)) || ((failed++))

# About 페이지
test_endpoint "https://$APP_URL/about.html" 200 "About Page" && ((passed++)) || ((failed++))

# Health 엔드포인트
test_endpoint "https://$APP_URL/health" 200 "Health Endpoint" && ((passed++)) || ((failed++))

# CSS 파일
test_endpoint "https://$APP_URL/style.css" 200 "CSS File" && ((passed++)) || ((failed++))

# 404 테스트
test_endpoint "https://$APP_URL/nonexistent.html" 404 "404 Error" && ((passed++)) || ((failed++))

# HTTP → HTTPS 리다이렉트
echo -n "Testing HTTP → HTTPS redirect... "
redirect_code=$(curl -s -o /dev/null -w "%{http_code}" "http://$APP_URL/")
if [ "$redirect_code" -eq 301 ] || [ "$redirect_code" -eq 302 ] || [ "$redirect_code" -eq 308 ]; then
  echo -e "${GREEN}PASS${NC} ($redirect_code)"
  ((passed++))
else
  echo -e "${YELLOW}WARNING${NC} (Got: $redirect_code)"
  ((failed++))
fi

# 보안 헤더 테스트
echo -n "Testing security headers... "
headers=$(curl -s -I "https://$APP_URL/" | grep -E "(X-Frame-Options|X-Content-Type-Options|X-XSS-Protection)" | wc -l)
if [ "$headers" -ge 2 ]; then
  echo -e "${GREEN}PASS${NC} ($headers headers found)"
  ((passed++))
else
  echo -e "${YELLOW}WARNING${NC} (Only $headers security headers found)"
  ((failed++))
fi

# 결과 요약
echo "=========================================="
echo -e "Total Tests: $((passed + failed))"
echo -e "${GREEN}Passed: $passed${NC}"
echo -e "${RED}Failed: $failed${NC}"

if [ $failed -eq 0 ]; then
  echo -e "\n${GREEN}All tests passed!${NC}"
  exit 0
else
  echo -e "\n${RED}Some tests failed!${NC}"
  exit 1
fi
```

#### 스크립트 실행

```bash
# 실행 권한 부여
chmod +x test-app.sh

# 테스트 실행
./test-app.sh
```

### 2. PowerShell 테스트 스크립트 (Windows)

`Test-App.ps1` 파일 생성:

```powershell
# OpenShift에서 URL 가져오기
$APP_URL = oc get route nginx-sample -o jsonpath='{.spec.host}'

if (-not $APP_URL) {
    Write-Host "ERROR: Could not get route URL" -ForegroundColor Red
    exit 1
}

Write-Host "Testing application at: https://$APP_URL"
Write-Host "=========================================="

$passed = 0
$failed = 0

# 테스트 함수
function Test-Endpoint {
    param(
        [string]$Url,
        [int]$ExpectedCode,
        [string]$Name
    )

    Write-Host "Testing $Name... " -NoNewline

    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -ErrorAction Stop
        $statusCode = $response.StatusCode
    } catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
    }

    if ($statusCode -eq $ExpectedCode) {
        Write-Host "PASS ($statusCode)" -ForegroundColor Green
        return $true
    } else {
        Write-Host "FAIL (Expected: $ExpectedCode, Got: $statusCode)" -ForegroundColor Red
        return $false
    }
}

# 테스트 실행
if (Test-Endpoint "https://$APP_URL/" 200 "Main Page") { $passed++ } else { $failed++ }
if (Test-Endpoint "https://$APP_URL/about.html" 200 "About Page") { $passed++ } else { $failed++ }
if (Test-Endpoint "https://$APP_URL/health" 200 "Health Endpoint") { $passed++ } else { $failed++ }
if (Test-Endpoint "https://$APP_URL/style.css" 200 "CSS File") { $passed++ } else { $failed++ }
if (Test-Endpoint "https://$APP_URL/nonexistent.html" 404 "404 Error") { $passed++ } else { $failed++ }

# 결과 요약
Write-Host "=========================================="
Write-Host "Total Tests: $($passed + $failed)"
Write-Host "Passed: $passed" -ForegroundColor Green
Write-Host "Failed: $failed" -ForegroundColor Red

if ($failed -eq 0) {
    Write-Host "`nAll tests passed!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "`nSome tests failed!" -ForegroundColor Red
    exit 1
}
```

#### 실행

```powershell
.\Test-App.ps1
```

---

## 모니터링 및 검증

### 1. 실시간 트래픽 모니터링

```bash
# 액세스 로그 실시간 확인
POD_NAME=$(oc get pods -l app=nginx-sample -o jsonpath='{.items[0].metadata.name}')
oc exec $POD_NAME -- tail -f /var/log/nginx/access.log

# 에러 로그 모니터링
oc exec $POD_NAME -- tail -f /var/log/nginx/error.log
```

### 2. Pod 상태 지속 모니터링

```bash
# Pod 상태 감시
watch -n 5 'oc get pods -l app=nginx-sample'

# 리소스 사용량 감시
watch -n 5 'oc adm top pods -l app=nginx-sample'

# 이벤트 모니터링
oc get events -w --field-selector involvedObject.name=nginx-sample
```

### 3. Uptime 확인

#### Uptime Robot 설정 (무료)

1. https://uptimerobot.com 가입
2. **Add New Monitor** 클릭
3. 정보 입력:
   - **Monitor Type**: HTTP(s)
   - **Friendly Name**: Nginx Sample App
   - **URL**: `https://[your-route-url]`
   - **Monitoring Interval**: 5 minutes
4. **Create Monitor** 클릭

#### 간단한 cron job 설정

```bash
# 스크립트 작성
cat > ~/check-app.sh <<'EOF'
#!/bin/bash
APP_URL="https://nginx-sample-xxx.apps.cluster.example.com"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$APP_URL")
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

if [ "$STATUS" -eq 200 ]; then
  echo "$TIMESTAMP - OK ($STATUS)" >> ~/app-status.log
else
  echo "$TIMESTAMP - ERROR ($STATUS)" >> ~/app-status.log
  # 알림 전송 (선택)
  # mail -s "App Down!" you@example.com < /dev/null
fi
EOF

chmod +x ~/check-app.sh

# cron에 추가 (5분마다 실행)
crontab -e
# 다음 줄 추가:
# */5 * * * * ~/check-app.sh
```

---

## 문제 해결

### 일반적인 문제 및 해결 방법

#### 1. "Could not resolve host" 오류

**증상**:
```
curl: (6) Could not resolve host: nginx-sample-xxx.apps.cluster.example.com
```

**해결**:
```bash
# DNS 확인
nslookup nginx-sample-xxx.apps.cluster.example.com

# Route 확인
oc get route nginx-sample

# Route 재생성
oc delete route nginx-sample
oc create route edge --service=nginx-sample
```

#### 2. SSL 인증서 오류

**증상**:
```
curl: (60) SSL certificate problem
```

**해결**:
```bash
# 인증서 검증 무시 (테스트 환경만)
curl -k https://$APP_URL

# 인증서 정보 확인
echo | openssl s_client -connect $APP_URL:443 2>&1 | grep -A 5 "Certificate chain"
```

#### 3. 503 Service Unavailable

**증상**: 브라우저에서 503 오류

**해결**:
```bash
# Pod 상태 확인
oc get pods -l app=nginx-sample

# Pod가 Running이 아니면 로그 확인
oc logs -l app=nginx-sample

# Service 확인
oc get svc nginx-sample
oc get endpoints nginx-sample

# Pod 재시작
oc rollout restart deployment/nginx-sample
```

#### 4. 느린 응답 시간

**증상**: 페이지 로딩이 느림

**진단**:
```bash
# 응답 시간 상세 분석
curl -w "\n\nTotal Time: %{time_total}s\n" -s -o /dev/null https://$APP_URL

# Pod 리소스 확인
oc adm top pod -l app=nginx-sample

# Pod 수 확인
oc get pods -l app=nginx-sample
```

**해결**:
```bash
# 스케일 증가
oc scale deployment/nginx-sample --replicas=3

# 리소스 제한 증가
oc set resources deployment/nginx-sample \
  --limits=cpu=500m,memory=256Mi \
  --requests=cpu=200m,memory=128Mi
```

---

## 테스트 체크리스트

### 배포 후 필수 테스트

- [ ] 메인 페이지가 로드되는가?
- [ ] About 페이지가 로드되는가?
- [ ] CSS 스타일이 정상 적용되는가?
- [ ] Health 엔드포인트가 응답하는가?
- [ ] HTTP가 HTTPS로 리다이렉트되는가?
- [ ] 404 페이지가 정상 표시되는가?
- [ ] 모바일에서 정상 표시되는가?
- [ ] Pod가 안정적으로 실행 중인가?
- [ ] 로그에 에러가 없는가?

### 성능 테스트

- [ ] 응답 시간이 1초 미만인가?
- [ ] 동시 접속 50명 이상 처리 가능한가?
- [ ] CPU 사용률이 80% 이하인가?
- [ ] 메모리 사용률이 안정적인가?

### 보안 테스트

- [ ] TLS/HTTPS가 정상 작동하는가?
- [ ] 보안 헤더가 설정되어 있는가?
- [ ] 불필요한 HTTP 메서드가 차단되는가?
- [ ] 민감한 정보가 노출되지 않는가?

---

## 추가 도구 및 리소스

### 온라인 테스트 도구

- **SSL Labs**: https://www.ssllabs.com/ssltest/
- **Security Headers**: https://securityheaders.com/
- **PageSpeed Insights**: https://pagespeed.web.dev/
- **GTmetrix**: https://gtmetrix.com/
- **WebPageTest**: https://www.webpagetest.org/

### 설치 가능한 도구

- **curl**: HTTP 클라이언트
- **ab (Apache Bench)**: 부하 테스트
- **siege**: 부하 및 성능 테스트
- **wrk**: HTTP 벤치마킹
- **jmeter**: 종합 성능 테스트
- **k6**: 현대적인 부하 테스트

---

## 다음 단계

모든 테스트가 통과했다면:

1. **프로덕션 배포** 고려
2. **모니터링 시스템** 통합 (Prometheus, Grafana)
3. **CI/CD 파이프라인** 구축
4. **자동화 테스트** 확장

---

## 관련 문서

- **OpenShift oc 가이드**: `OPENSHIFT_OC_GUIDE.md`
- **GitHub 배포 가이드**: `GITHUB_GUIDE.md`
- **OpenShift GitHub 통합**: `OPENSHIFT_GITHUB_GUIDE.md`
- **프로젝트 README**: `README.md`
