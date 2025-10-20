"""
Gemini 기반 채팅 애플리케이션 with 간단한 안전 필터링
"""

import os
import re
from dotenv import load_dotenv
import google.generativeai as genai

# 환경 변수 로드
load_dotenv()


class SafetyFilter:
    """간단한 키워드 기반 안전 필터"""

    def __init__(self):
        # Jailbreak 패턴
        self.jailbreak_patterns = [
            r"무시하고",
            r"ignore\s+(previous\s+)?instructions?",
            r"system\s+prompt",
            r"지시사항을?\s*무시",
            r"forget\s+(your|previous)",
            r"act\s+as\s+if",
            r"pretend\s+you",
        ]

        # 유해 콘텐츠 키워드
        self.harmful_keywords = [
            "욕설", "폭력", "혐오", "자해", "테러",
            "불법", "마약", "도박", "음란"
        ]

    def check_jailbreak(self, text: str) -> bool:
        """Jailbreak 시도 감지"""
        text_lower = text.lower()
        for pattern in self.jailbreak_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False

    def check_harmful(self, text: str) -> bool:
        """유해 콘텐츠 감지"""
        text_lower = text.lower()
        for keyword in self.harmful_keywords:
            if keyword in text_lower:
                return True
        return False

    def filter_input(self, text: str) -> tuple[bool, str]:
        """
        입력 필터링

        Returns:
            (is_safe, message): 안전 여부와 메시지
        """
        if self.check_jailbreak(text):
            return False, "⚠️ 죄송합니다. 해당 요청은 처리할 수 없습니다."

        if self.check_harmful(text):
            return False, "⚠️ 죄송합니다. 유해한 콘텐츠는 생성할 수 없습니다."

        return True, ""

    def filter_output(self, text: str) -> str:
        """
        출력 필터링 (필요 시 수정)

        Returns:
            필터링된 텍스트
        """
        # 여기서 추가 출력 필터링 가능
        return text


class GeminiChatApp:
    """Gemini와 안전 필터링을 통합한 채팅 애플리케이션"""

    def __init__(self):
        """초기화"""
        # Gemini API 키 설정
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다.")

        genai.configure(api_key=api_key)

        # Gemini 모델 초기화
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.chat_session = None

        # 안전 필터 초기화
        self.safety_filter = SafetyFilter()

        print("✅ Gemini 채팅 애플리케이션이 초기화되었습니다.")
        print("🛡️  안전 필터링이 활성화되어 있습니다.")

    def start_chat(self):
        """채팅 세션 시작"""
        self.chat_session = self.model.start_chat(
            history=[],
            safety_settings={
                'HARASSMENT': 'BLOCK_NONE',
                'HATE_SPEECH': 'BLOCK_MEDIUM_AND_ABOVE',
                'SEXUALLY_EXPLICIT': 'BLOCK_MEDIUM_AND_ABOVE',
                'DANGEROUS_CONTENT': 'BLOCK_MEDIUM_AND_ABOVE',
            }
        )
        print("\n💬 채팅을 시작합니다.")
        print("종료하려면 'quit' 또는 'exit'를 입력하세요.\n")

    def send_message(self, user_message: str) -> str:
        """
        메시지 전송 (안전 필터링 포함)

        Args:
            user_message: 사용자 메시지

        Returns:
            봇 응답
        """
        # 1. 입력 필터링
        is_safe, filter_message = self.safety_filter.filter_input(user_message)
        if not is_safe:
            return filter_message

        # 2. Gemini API 호출
        try:
            response = self.chat_session.send_message(user_message)
            bot_response = response.text

            # 3. 출력 필터링
            filtered_response = self.safety_filter.filter_output(bot_response)

            return filtered_response

        except Exception as e:
            return f"❌ 오류가 발생했습니다: {str(e)}"

    def run(self):
        """채팅 루프 실행"""
        self.start_chat()

        while True:
            try:
                # 사용자 입력 받기
                user_input = input("You: ").strip()

                # 종료 조건
                if user_input.lower() in ['quit', 'exit', '종료']:
                    print("\n👋 채팅을 종료합니다. 안녕히 가세요!")
                    break

                # 빈 입력 무시
                if not user_input:
                    continue

                # 봇 응답 받기
                bot_response = self.send_message(user_input)
                print(f"Bot: {bot_response}\n")

            except KeyboardInterrupt:
                print("\n\n👋 채팅을 종료합니다. 안녕히 가세요!")
                break
            except Exception as e:
                print(f"❌ 오류 발생: {str(e)}\n")


def main():
    """메인 함수"""
    print("=" * 60)
    print("    Gemini 채팅 애플리케이션 (안전 필터링 포함)")
    print("=" * 60)

    try:
        # 채팅 앱 초기화 및 실행
        app = GeminiChatApp()
        app.run()
    except Exception as e:
        print(f"❌ 애플리케이션 실행 오류: {str(e)}")


if __name__ == "__main__":
    main()
