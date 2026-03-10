"""
핵심 설정 및 공통 모듈

이 패키지에서 애플리케이션 전반에 걸쳐 사용되는
설정, 프롬프트, 유틸리티를 관리합니다.

모듈:
    - config.py: 환경변수 설정 관리
    - prompts.py: LLM 프롬프트 정의
    - llm.py: LLM 클라이언트 관리 (LiteLLM Router)

LLMOps 2강 추가:
    - token_counter.py: 토큰 수 계산
    - cost_tracker.py: 비용 추적 및 알림
    - checkpointer.py: LangGraph 체크포인터 관리
"""

from app.core.config import settings

__all__ = ["settings"]
