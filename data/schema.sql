-- =============================================================
-- LLMOps 2강: Supabase 스키마 - 대화 저장 테이블 추가
-- =============================================================
-- 기존 테이블(documents, schedules, fan_letters)에 더해
-- 대화 기록을 저장하는 conversations 테이블을 추가합니다.
-- =============================================================

-- Step 1: pgvector 확장 (이미 실행했다면 스킵)
CREATE EXTENSION IF NOT EXISTS vector;

-- =============================================================
-- 기존 테이블 (Service Deployment 1~2강에서 생성, 참고용)
-- =============================================================

-- documents 테이블 (RAG용)
-- CREATE TABLE IF NOT EXISTS documents (...);

-- schedules 테이블 (스케줄 조회용)
-- CREATE TABLE IF NOT EXISTS schedules (...);

-- fan_letters 테이블 (팬레터 저장용)
-- CREATE TABLE IF NOT EXISTS fan_letters (...);

-- =============================================================
-- 🆕 LLMOps 2강: conversations 테이블 - 대화 기록 저장
-- =============================================================

CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- 세션 정보
    session_id TEXT NOT NULL,
    user_id TEXT,

    -- 메시지 내용
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,

    -- 라우팅 정보 (분석용)
    intent TEXT,                        -- chat, rag, tool
    tool_name TEXT,                     -- 사용된 Tool (있는 경우)
    tool_result JSONB,                  -- Tool 실행 결과 (있는 경우)

    -- 메타데이터
    metadata JSONB DEFAULT '{}',        -- 추가 정보 (토큰 수, 응답 시간 등)

    -- 타임스탬프
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX IF NOT EXISTS idx_conversations_session
ON conversations(session_id);

CREATE INDEX IF NOT EXISTS idx_conversations_user
ON conversations(user_id)
WHERE user_id IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_conversations_created
ON conversations(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_conversations_intent
ON conversations(intent)
WHERE intent IS NOT NULL;

-- =============================================================
-- 🆕 LLMOps 2강: 유틸리티 함수들
-- =============================================================

-- 세션별 대화 기록 조회
CREATE OR REPLACE FUNCTION get_conversation_history(
    p_session_id TEXT,
    p_limit INT DEFAULT 50
)
RETURNS TABLE(
    id UUID,
    role TEXT,
    content TEXT,
    intent TEXT,
    tool_name TEXT,
    created_at TIMESTAMPTZ
)
LANGUAGE sql STABLE
AS $$
    SELECT
        id, role, content, intent, tool_name, created_at
    FROM conversations
    WHERE session_id = p_session_id
    ORDER BY created_at ASC
    LIMIT p_limit;
$$;

-- 대화 통계 조회 (intent별 분포)
CREATE OR REPLACE FUNCTION get_conversation_stats(
    p_start_date TIMESTAMPTZ DEFAULT NOW() - INTERVAL '7 days',
    p_end_date TIMESTAMPTZ DEFAULT NOW()
)
RETURNS TABLE(
    intent TEXT,
    count BIGINT,
    percentage NUMERIC
)
LANGUAGE sql STABLE
AS $$
    WITH total AS (
        SELECT COUNT(*) as total_count
        FROM conversations
        WHERE created_at BETWEEN p_start_date AND p_end_date
        AND role = 'user'
    )
    SELECT
        c.intent,
        COUNT(*) as count,
        ROUND(COUNT(*) * 100.0 / NULLIF(t.total_count, 0), 2) as percentage
    FROM conversations c, total t
    WHERE c.created_at BETWEEN p_start_date AND p_end_date
    AND c.role = 'user'
    AND c.intent IS NOT NULL
    GROUP BY c.intent, t.total_count
    ORDER BY count DESC;
$$;

-- Tool 사용 통계
CREATE OR REPLACE FUNCTION get_tool_usage_stats(
    p_start_date TIMESTAMPTZ DEFAULT NOW() - INTERVAL '7 days',
    p_end_date TIMESTAMPTZ DEFAULT NOW()
)
RETURNS TABLE(
    tool_name TEXT,
    usage_count BIGINT,
    success_count BIGINT,
    failure_count BIGINT
)
LANGUAGE sql STABLE
AS $$
    SELECT
        tool_name,
        COUNT(*) as usage_count,
        COUNT(*) FILTER (WHERE (tool_result->>'success')::boolean = true) as success_count,
        COUNT(*) FILTER (WHERE (tool_result->>'success')::boolean = false) as failure_count
    FROM conversations
    WHERE created_at BETWEEN p_start_date AND p_end_date
    AND tool_name IS NOT NULL
    GROUP BY tool_name
    ORDER BY usage_count DESC;
$$;

-- 세션 삭제 (GDPR 대응)
CREATE OR REPLACE FUNCTION delete_session_conversations(p_session_id TEXT)
RETURNS INT
LANGUAGE plpgsql
AS $$
DECLARE
    deleted_count INT;
BEGIN
    DELETE FROM conversations
    WHERE session_id = p_session_id;

    GET DIAGNOSTICS deleted_count = ROW_COUNT;

    RETURN deleted_count;
END;
$$;

-- =============================================================
-- 확인용 쿼리
-- =============================================================

-- 최근 대화 확인
-- SELECT * FROM conversations ORDER BY created_at DESC LIMIT 10;

-- 세션별 대화 기록
-- SELECT * FROM get_conversation_history('session-123');

-- Intent 분포 통계
-- SELECT * FROM get_conversation_stats();

-- Tool 사용 통계
-- SELECT * FROM get_tool_usage_stats();
