# LLMOps 3강 Mission

## 학습 목표

LLM 애플리케이션의 **관찰 가능성(Observability)** 구현하기

- Langfuse 연동으로 LLM 호출 추적
- 노드별 실행 흐름 시각화
- 토큰/비용 추적

## 환경 설정

```bash
uv sync && cp .env.example .env
```

## .env 설정

```bash
UPSTAGE_API_KEY=
SUPABASE_URL=
SUPABASE_KEY=

# Langfuse 설정 (필수)
ENABLE_LANGFUSE=true
LANGFUSE_PUBLIC_KEY=pk-lf-xxx
LANGFUSE_SECRET_KEY=sk-lf-xxx
LANGFUSE_HOST=https://cloud.langfuse.com
```

## 실행

```bash
uv run uvicorn app.main:app --reload
```

---

## 미션 개요

Langfuse를 연동하여 LLM 호출을 추적하고 디버깅할 수 있도록 구현합니다.

## TODO 목록

### 1. `app/core/tracing.py` - Langfuse 핵심 모듈

| TODO | 함수 | 내용 |
|------|------|------|
[v] | TODO 1 | `init_langfuse()` | API 키 확인 및 Langfuse 클라이언트 초기화 |
[v] | TODO 2 | `get_langfuse_handler()` | LangChain 콜백 핸들러 생성 |
[v] | TODO 3 | `create_langfuse_config()` | LangGraph용 config 생성 (callbacks + metadata) |

### 2. `app/api/routes/chat.py` - CallbackHandler 연결

| TODO | 위치 | 내용 |
|------|------|------|
[v] | TODO 1 | `chat()` | 체크포인터 모드에서 Langfuse config 병합 |
[v] | TODO 2 | `chat()` | 체크포인터 없을 때 Langfuse config 생성 |
[v] | TODO 3 | `stream_with_status()` | 스트리밍 + 체크포인터에서 Langfuse config 병합 |
[v] | TODO 4 | `stream_with_status()` | 스트리밍에서 Langfuse config 생성 |

### 3. `app/graph/nodes.py` - config 전달

| TODO | 함수 | 내용 |
|------|------|------|
[v] | TODO 1 | `router_node()` | `config: RunnableConfig` 파라미터 추가 |
[v] | TODO 2 | `router_node()` | LLM 호출 시 `config=config` 전달 |
[v] | TODO 3 | `response_node()` | `config: RunnableConfig` 파라미터 추가 |
[v] | TODO 4 | `response_node()` | LLM 호출 시 `config=config` 전달 |
[v] | TODO 5 | `response_node()` | `trace_llm_generation()` 호출 (토큰/비용 추적) |

### 4. `app/main.py` - 앱 생명주기

| TODO | 위치 | 내용 |
|------|------|------|
[v] | TODO 1 | `lifespan()` | 앱 시작 시 Langfuse 초기화 (`init_langfuse()`) |
[v] | TODO 2 | `lifespan()` | 앱 종료 시 Langfuse 플러시 (`flush_langfuse()`) |
