"""
Gemini 기반 채팅 애플리케이션 with NeMo Guardrails
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai
from nemoguardrails import RailsConfig, LLMRails
from nemoguardrails.llm.providers import register_llm_provider
from langchain_google_genai import ChatGoogleGenerativeAI

# 환경 변수 로드
load_dotenv()


class GeminiChatApp:
    """Gemini와 NeMo Guardrails를 통합한 채팅 애플리케이션"""

    def __init__(self, config_path="config"):
        """
        초기화

        Args:
            config_path: NeMo Guardrails 설정 파일 경로
        """
        # Gemini API 키 설정
        api_key = os.getenv("GOOGLE_API_KEY")
        print(f"API KEY : {api_key}")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY 환경 변수가 설정되지 않았습니다.")

        genai.configure(api_key=api_key)

        # NeMo Guardrails 설정 로드
        try:
            print("*" * 100)
            config = RailsConfig.from_path(config_path)
            print("*" * 100)

            # Gemini를 LangChain 호환 형식으로 래핑
            gemini_llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=api_key,
                temperature=0.7,
                convert_system_message_to_human=True
            )

            # LLMRails 초기화 시 커스텀 LLM 전달 (verbose 모드 활성화)
            self.rails = LLMRails(config, llm=gemini_llm, verbose=True)
            print("✅ NeMo Guardrails가 성공적으로 로드되었습니다.")
        except Exception as e:
            print(f"⚠️  Guardrails 로드 실패: {e}")
            print("⚠️  Guardrails 없이 실행됩니다.")
            import traceback
            traceback.print_exc()
            self.rails = None

        # Gemini 모델 초기화 (Guardrails 없이 사용할 경우)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.chat_session = None

    def start_chat(self):
        """채팅 세션 시작"""
        if self.rails:
            print("\n🛡️  NeMo Guardrails가 활성화된 채팅을 시작합니다.")
        else:
            print("\n💬 일반 채팅을 시작합니다.")
            self.chat_session = self.model.start_chat(history=[])

        print("종료하려면 'quit' 또는 'exit'를 입력하세요.\n")

    def chat_with_guardrails(self, user_message):
        """
        Guardrails를 사용한 채팅

        Args:
            user_message: 사용자 메시지

        Returns:
            봇 응답
        """
        try:
            # NeMo Guardrails 방식으로 응답 생성
            response = self.rails.generate(prompt=user_message)

            # 디버깅: 응답 구조 확인
            print(f"[DEBUG] Response type: {type(response)}")
            print(f"[DEBUG] Response: {response}")

            # 응답 형식 처리
            if isinstance(response, dict):
                # dict 형식인 경우
                content = response.get("content") or response.get("response") or str(response)
            elif isinstance(response, str):
                # 문자열 형식인 경우
                content = response
            else:
                content = str(response)

            return content if content else "응답을 생성할 수 없습니다."

        except Exception as e:
            print(f"[ERROR] Guardrails 오류: {e}")
            import traceback
            traceback.print_exc()
            return f"오류가 발생했습니다: {str(e)}"

    def chat_without_guardrails(self, user_message):
        """
        Guardrails 없이 Gemini와 직접 채팅

        Args:
            user_message: 사용자 메시지

        Returns:
            봇 응답
        """
        try:
            response = self.chat_session.send_message(user_message)
            return response.text
        except Exception as e:
            return f"오류가 발생했습니다: {str(e)}"

    def send_message(self, user_message):
        """
        메시지 전송

        Args:
            user_message: 사용자 메시지

        Returns:
            봇 응답
        """
        if self.rails:
            return self.chat_with_guardrails(user_message)
        else:
            return self.chat_without_guardrails(user_message)

    def run(self):
        """채팅 루프 실행"""
        self.start_chat()

        while True:
            try:
                # 사용자 입력 받기
                user_input = input("You: ").strip()

                # 종료 조건
                if user_input.lower() in ['quit', 'exit', '종료']:
                    print("\n채팅을 종료합니다. 안녕히 가세요!")
                    break

                # 빈 입력 무시
                if not user_input:
                    continue

                # 봇 응답 받기
                bot_response = self.send_message(user_input)
                print(f"Bot: {bot_response}\n")

            except KeyboardInterrupt:
                print("\n\n채팅을 종료합니다. 안녕히 가세요!")
                break
            except Exception as e:
                print(f"오류 발생: {str(e)}\n")


def main():
    """메인 함수"""
    print("=" * 60)
    print("Gemini 채팅 애플리케이션 with NeMo Guardrails")
    print("=" * 60)

    try:
        # 채팅 앱 초기화 및 실행
        app = GeminiChatApp(config_path="config")
        app.run()
    except Exception as e:
        print(f"애플리케이션 실행 오류: {str(e)}")


if __name__ == "__main__":
    main()
