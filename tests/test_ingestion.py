from langchain_core.documents import Document

from ingestion.loader import load_repository
from ingestion.splitter import split_documents


def make_repo(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("def a():\n    return 1\n")
    (tmp_path / "README.md").write_text("# Title\n\nHello\n")
    (tmp_path / "empty.py").write_text("   \n")
    (tmp_path / "notes.txt").write_text("ignored")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "x.py").write_text("x = 1\n")
    return tmp_path


def test_loader_collects_py_and_md_and_skips_noise(tmp_path):
    docs = load_repository(str(make_repo(tmp_path)))
    by_source = {d.metadata["source"].replace("\\", "/"): d for d in docs}
    assert set(by_source) == {"pkg/a.py", "README.md"}
    assert by_source["pkg/a.py"].metadata["file_type"] == "code"
    assert by_source["README.md"].metadata["file_type"] == "doc"


def test_splitter_keeps_metadata_and_bounds_chunks():
    big = "def f():\n    pass\n\n" * 400
    docs = [
        Document(page_content=big, metadata={"source": "a.py", "file_type": "code"}),
        Document(page_content="# H\n\n" + "text " * 500, metadata={"source": "r.md", "file_type": "doc"}),
    ]
    chunks = split_documents(docs)
    assert len(chunks) > 2
    assert all(c.metadata["source"] in {"a.py", "r.md"} for c in chunks)
    assert all(len(c.page_content) <= 1500 for c in chunks)


def test_splitter_rejects_unknown_file_type():
    import pytest

    with pytest.raises(ValueError):
        split_documents([Document(page_content="x", metadata={"file_type": "binary"})])
