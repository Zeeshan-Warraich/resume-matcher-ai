
import pytest

from matcher.taxonomy.normalizer import extract_skills


def test_python_alias():
    result = extract_skills("I use Python3")
    assert "python" in result["canonical_skills"]


def test_nodejs_alias():
    result = extract_skills("I use NodeJS")
    assert "nodejs" in result["canonical_skills"]


def test_scikit_learn_alias():
    result = extract_skills("I use sklearn")
    assert "scikit-learn" in result["canonical_skills"]


def test_cpp_punctuation():
    result = extract_skills("I know C++")
    assert "cpp" in result["canonical_skills"]


def test_csharp_punctuation():
    result = extract_skills("I know C#")
    assert "csharp" in result["canonical_skills"]


def test_dotnet_punctuation():
    result = extract_skills("I use .NET")
    assert "dotnet" in result["canonical_skills"]


def test_react():
    result = extract_skills("I build apps with React")
    assert "react" in result["canonical_skills"]


def test_go_programming_language():
    result = extract_skills("I develop using Go")
    assert "go" in result["canonical_skills"]


def test_google_not_go():
    result = extract_skills("I use Google Sheets")
    assert "go" not in result["canonical_skills"]


def test_react_not_r():
    result = extract_skills("I use React")
    assert "r" not in result["canonical_skills"]


def test_duplicate_skills():
    result = extract_skills("Python, Python3 and python")
    assert result["canonical_skills"].count("python") == 1


def test_empty_text():
    result = extract_skills("")
    assert result["canonical_skills"] == []
    assert result["matched_aliases"] == []


def test_whitespace_text():
    result = extract_skills("   ")
    assert result["canonical_skills"] == []


def test_multiple_skills():
    result = extract_skills("Python, Docker and React")
    assert result["canonical_skills"] == ["docker", "python", "react"]


def test_google_sheets_false_positive():
    result = extract_skills("Google Sheets and good teamwork")
    assert result["canonical_skills"] == []


def test_case_insensitive():
    result = extract_skills("PYTHON and DOCKER")
    assert "python" in result["canonical_skills"]
    assert "docker" in result["canonical_skills"]


def test_matched_aliases():
    result = extract_skills("I know NodeJS and Python3")
    assert "NodeJS" in result["matched_aliases"]
    assert "Python3" in result["matched_aliases"]
