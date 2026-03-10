"""
pydantic-settings를 사용한 타입 안전한 설정 관리

Production에서는 환경변수를 통해 설정을 주입받습니다.
이 모듈은 환경변수를 타입 안전하게 파싱하고 검증합니다.

사용법:
    from app.core.config import settings

    # 환경변수 값 사용
    api_key = settings.upstage_api_key
    db_url = settings.supabase_url

LLMOps 1강에서 추가된 설정:
    - USE_LITELLM: LiteLLM 사용 여부 (기본값: false)
    - GEMINI_API_KEY: Gemini API 키 (Fallback용)
    - LITELLM_NUM_RETRIES: 재시도 횟수 (기본값: 3)
    - LITELLM_TIMEOUT: 타임아웃 (기본값: 30초)
    - LITELLM_FALLBACK_MODEL: Fallback 모델 (기본값: gemini/gemini-2.5-flash)

LLMOps 2강에서 추가된 설정:
    - ENABLE_CHECKPOINTER: 체크포인터 활성화 (기본값: false)
    - CHECKPOINTER_TYPE: 체크포인터 타입 (memory/sqlite/postgres)
    - ENABLE_COST_TRACKING: 비용 추적 활성화 (기본값: false)
    - MAX_CONTEXT_TOKENS: Context Window 최대 토큰 (기본값: 3000)
    - DAILY_COST_LIMIT: 일일 비용 한도 (기본값: 1.0 USD)

🆕 LLMOps 3강에서 추가된 설정:
    - ENABLE_LANGFUSE: Langfuse 활성화 (기본값: true)
    - LANGFUSE_PUBLIC_KEY: Langfuse 공개 키
    - LANGFUSE_SECRET_KEY: Langfuse 비밀 키
    - LANGFUSE_HOST: Langfuse 호스트 URL
    - LANGFUSE_FLUSH_INTERVAL: 플러시 간격 (초)
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    애플리케이션 설정 클래스

    pydantic-settings를 사용하여 환경변수를 자동으로 로드합니다.
    각 필드는 환경변수 이름과 1:1로 매핑됩니다. (대소문자 무시)

    예시:
        UPSTAGE_API_KEY=xxx  ->  settings.upstage_api_key
    """

    # ===== 환경 설정 =====
    # 개발/운영 환경 구분
    environment: Literal["development", "staging", "production", "test"] = "development"

    # 디버그 모드 (개발 환경에서만 True)
    debug: bool = True

    # ===== LLM API 설정 =====
    # Upstage Solar API 키 (필수)
    upstage_api_key: str = ""

    # 기본 LLM 모델명
    # Upstage Solar 모델: solar-pro, solar-mini
    llm_model: str = "solar-pro2"

    # ===== 데이터베이스 설정 =====
    # Supabase 프로젝트 URL
    supabase_url: str = ""

    # Supabase API 키 (anon key 또는 service_role key)
    supabase_key: str = ""

    # ===== API 서버 설정 =====
    # 서버 호스트
    host: str = "0.0.0.0"

    # 서버 포트
    port: int = 8000

    # LiteLLM 사용 여부
    use_litellm: bool = False

    # LiteLLM 재시도 횟수
    litellm_num_retries: int = 3

    # Gemini API 키 (Fallback용)
    gemini_api_key: str = ""

    # LiteLLM Fallback 모델
    litellm_fallback_model: str = "gemini/gemini-2.5-flash"

    # LiteLLM 타임아웃 (초) - Fallback 전환 기준
    # 10초: solar-pro2 지연 시 빠르게 Gemini fallback으로 전환
    litellm_timeout: int = 10

    # 라우터 LLM 모델
    router_llm_model: str = "solar-mini"

    # LLMOps 2강: Supabase PostgreSQL 연결 문자열 (체크포인터용)
    # 형식: postgresql://user:password@host:port/dbname
    # Settings > Database > Connection string
    supabase_connection_string: str = ""

    # ===== 외부 서비스 설정 =====
    # LLMOps 2강: Discord Webhook URL (비용 알림 전송용)
    discord_webhook_url: str = ""

    # 체크포인터 활성화 여부
    enable_checkpointer: bool = True

    # 체크포인터 타입 (postgres 또는 memory)
    checkpointer_type: Literal["postgres", "memory"] = "postgres"

    # 비용 추적 활성화 여부
    enable_cost_tracking: bool = True

    # 일일 비용 한도 (USD)
    # 이 금액을 초과하면 Discord 알림 발송
    daily_cost_limit: float = 1.0

    # 메시지 트리밍 시 유지할 최대 토큰 수
    max_context_tokens: int = 3000

    # ===== 🆕 LLMOps 3강: Langfuse Observability 설정 =====
    # Langfuse 활성화 여부
    enable_langfuse: bool = True

    # Langfuse API 키
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""

    # Langfuse 호스트 URL (Cloud 또는 Self-hosted)
    langfuse_host: str = "https://us.cloud.langfuse.com"

    # Langfuse 이벤트 플러시 간격 (초)
    langfuse_flush_interval: int = 5

    # pydantic-settings 설정
    model_config = SettingsConfigDict(
        # .env 파일 경로
        env_file=".env",
        # .env 파일 인코딩
        env_file_encoding="utf-8",
        # 대소문자 무시
        case_sensitive=False,
        # 추가 필드 무시 (환경변수에 정의되지 않은 값)
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    설정 객체를 반환합니다 (싱글톤 패턴)

    lru_cache 데코레이터를 사용하여 설정 객체를 캐싱합니다.
    이렇게 하면 애플리케이션 전체에서 동일한 설정 객체를 사용합니다.

    Returns:
        Settings: 설정 객체
    """
    return Settings()


# 전역 설정 객체
# 다른 모듈에서 `from app.core.config import settings`로 사용
settings = get_settings()
