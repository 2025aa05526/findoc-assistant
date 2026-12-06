
import pytest
from pydantic import ValidationError

from src.schemas import (
    PageRecord,
    Chunk,
    Evidence,
    IndexManifest,
    ModelAnswer,
    Citation,
    FinalResponse,
    SessionState,
    LatencyMetrics,
)


@pytest.fixture
def pdf_record():
    return {
        "document_id": "D02",
        "filename": "Financial_Statements_FY2025.pdf",
        "format": "pdf",
        "page": 1,
        "text": "Total borrowings were INR 180 crore.",
    }


@pytest.fixture
def txt_record():
    return {
        "document_id": "D03",
        "filename": "Earnings_Call_FY2025.txt",
        "format": "txt",
        "section": "Working Capital",
        "line_start": 10,
        "line_end": 15,
        "text": "Management discussed working capital.",
    }


@pytest.fixture
def chunk(pdf_record):
    return Chunk(
        **pdf_record,
        chunk_id="D02-p001-c001",
        corpus_revision="v1",
        token_count=10,
    )


@pytest.fixture
def citation():
    return Citation(
        document_id="D02",
        filename="Financial_Statements_FY2025.pdf",
        format="pdf",
        page=1,
        chunk_id="D02-p001-c001",
    )


# Document ingestion tests

def test_valid_pdf_record(pdf_record):
    record = PageRecord(**pdf_record)

    assert record.page == 1
    assert record.format == "pdf"
    assert record.section is None


def test_valid_txt_record(txt_record):
    record = PageRecord(**txt_record)

    assert record.page is None
    assert record.section == "Working Capital"
    assert record.line_start == 10


@pytest.mark.parametrize(
    "changes",
    [
        {"page": None},
        {"page": 0},
        {"section": "Invalid PDF section"},
        {"text": ""},
        {"text": "   "},
    ],
)
def test_invalid_pdf_record(pdf_record, changes):
    pdf_record.update(changes)

    with pytest.raises(ValidationError):
        PageRecord(**pdf_record)


@pytest.mark.parametrize(
    "changes",
    [
        {"page": 1},
        {"line_start": 20, "line_end": 10},
        {"line_end": None},
        {
            "section": None,
            "line_start": None,
            "line_end": None,
        },
    ],
)
def test_invalid_txt_record(txt_record, changes):
    txt_record.update(changes)

    with pytest.raises(ValidationError):
        PageRecord(**txt_record)


# Chunking and retrieval tests

def test_valid_chunk(chunk):
    assert chunk.chunk_id == "D02-p001-c001"
    assert chunk.token_count > 0
    assert chunk.page == 1


def test_invalid_token_count(chunk):
    data = chunk.model_dump()
    data["token_count"] = 0

    with pytest.raises(ValidationError):
        Chunk(**data)


def test_valid_evidence(chunk):
    evidence = Evidence(chunk=chunk, score=0.85)

    assert evidence.score == 0.85
    assert evidence.chunk.chunk_id == chunk.chunk_id


@pytest.mark.parametrize(
    "score",
    [-1.5, 1.5, float("nan"), float("inf")],
)
def test_invalid_similarity_score(chunk, score):
    with pytest.raises(ValidationError):
        Evidence(chunk=chunk, score=score)


def test_valid_index_manifest():
    manifest = IndexManifest(
        embedding_model="sentence-transformers/all-MiniLM-L6-v2",
        dimension=384,
        chunk_size=200,
        chunk_overlap=30,
        file_hashes={},
        corpus_revision="v1",
        count=10,
    )

    assert manifest.dimension == 384
    assert manifest.chunk_overlap < manifest.chunk_size


def test_invalid_chunk_overlap():
    with pytest.raises(ValidationError):
        IndexManifest(
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            dimension=384,
            chunk_size=200,
            chunk_overlap=200,
            file_hashes={},
            corpus_revision="v1",
            count=10,
        )


# Structured LLM response tests

def test_valid_answer():
    answer = ModelAnswer(
        status="answered",
        answer="Total borrowings were INR 180 crore.",
        source_ids=["D02-p001-c001"],
    )

    assert answer.status == "answered"
    assert len(answer.source_ids) == 1


def test_valid_insufficient_evidence():
    answer = ModelAnswer(
        status="insufficient_evidence",
        answer="Information is not available.",
        source_ids=[],
    )

    assert answer.source_ids == []


def test_missing_source_ids():
    with pytest.raises(ValidationError):
        ModelAnswer(
            status="answered",
            answer="Revenue was INR 1250 crore.",
        )


@pytest.mark.parametrize(
    "changes",
    [
        {"source_ids": []},
        {
            "source_ids": [
                "D02-p001-c001",
                "D02-p001-c001",
            ]
        },
        {"status": "error"},
        {"answer": "   "},
        {"status": "insufficient_evidence"},
        {"status": "clarification"},
        {"unexpected_field": "invalid"},
    ],
)
def test_invalid_model_answer(changes):
    data = {
        "status": "answered",
        "answer": "Total borrowings were INR 180 crore.",
        "source_ids": ["D02-p001-c001"],
    }

    data.update(changes)

    with pytest.raises(ValidationError):
        ModelAnswer(**data)


def test_json_round_trip():
    original = ModelAnswer(
        status="answered",
        answer="Total borrowings were INR 180 crore.",
        source_ids=["D02-p001-c001"],
    )

    restored = ModelAnswer.model_validate_json(
        original.model_dump_json()
    )

    assert restored == original


def test_required_json_schema_fields():
    schema = ModelAnswer.model_json_schema()

    assert set(schema["required"]) == {
        "status",
        "answer",
        "source_ids",
    }


# Final application response tests

def test_valid_final_response(citation):
    response = FinalResponse(
        status="answered",
        answer="Total borrowings were INR 180 crore.",
        citations=[citation],
    )

    assert response.citations[0].page == 1


def test_answer_without_citations():
    with pytest.raises(ValidationError):
        FinalResponse(
            status="answered",
            answer="Total borrowings were INR 180 crore.",
        )


def test_duplicate_citations(citation):
    with pytest.raises(ValidationError):
        FinalResponse(
            status="answered",
            answer="Total borrowings were INR 180 crore.",
            citations=[citation, citation],
        )


def test_error_response_with_citations(citation):
    with pytest.raises(ValidationError):
        FinalResponse(
            status="error",
            answer="Application failure.",
            citations=[citation],
        )


def test_valid_error_response():
    response = FinalResponse(
        status="error",
        answer="The model is unavailable.",
    )

    assert response.citations == []


# Conversation state and execution metrics

def test_default_session_state():
    state = SessionState(session_id="session-001")

    assert state.recent_messages == []
    assert state.active_context.topic is None


def test_session_isolation():
    first = SessionState(session_id="session-001")
    second = SessionState(session_id="session-002")

    first.active_context.topic = "Revenue"

    assert second.active_context.topic is None


def test_valid_latency_metrics():
    latency = LatencyMetrics(
        retrieval=10.0,
        generation=1500.0,
        total=1520.0,
    )

    assert latency.total == 1520.0


def test_negative_latency():
    with pytest.raises(ValidationError):
        LatencyMetrics(retrieval=-1.0)


def test_skipped_stage_latency():
    latency = LatencyMetrics(total=5.0)

    assert latency.retrieval is None
    assert latency.generation is None
