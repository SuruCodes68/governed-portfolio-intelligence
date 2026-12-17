from governed_portfolio.retrieval import BM25Index, Chunk, chunk_markdown, tokenize


def test_tokenize_removes_stopwords():
    assert tokenize("The human approval and paper order") == [
        "human",
        "approval",
        "paper",
        "order",
    ]


def test_chunk_markdown_by_heading():
    text = "# Title\nIntro text\n\n## Risk\nRisk text\n\n## Approval\nApproval text"
    chunks = chunk_markdown("policy", text)
    assert [chunk.heading for chunk in chunks] == ["Introduction", "Risk", "Approval"]


def test_bm25_ranks_relevant_chunk_first():
    chunks = [
        Chunk("a::0", "a", "Approval", "human approval before paper order"),
        Chunk("b::0", "b", "Energy", "oil energy shock and commodity prices"),
    ]
    results = BM25Index(chunks).search("human approval paper order")
    assert results[0][0].chunk_id == "a::0"


def test_bm25_blocks_superseded_chunk():
    chunks = [
        Chunk(
            "old::0",
            "old",
            "Approval",
            "human approval before paper order",
            status="superseded",
        ),
        Chunk("new::0", "new", "Approval", "human approval required"),
    ]
    results = BM25Index(chunks).search("human approval")
    assert [chunk.chunk_id for chunk, _ in results] == ["new::0"]