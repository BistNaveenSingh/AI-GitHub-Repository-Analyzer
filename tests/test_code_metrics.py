"""
Tests for code metrics and quality scoring.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analyzer.metrics import calculate_quality_score, QualityIssue


class TestQualityScoring:
    """Test quality score calculation."""

    def test_perfect_score(self):
        score = calculate_quality_score(
            total_files=10,
            issues=[],
            avg_complexity=2.0,
            maintainability=80.0,
            missing_docstring_ratio=0.0,
        )
        assert score == 100

    def test_high_issues_reduce_score(self):
        issues = [
            QualityIssue(severity="HIGH", category="test", message="test", file_path="f.py")
            for _ in range(5)
        ]
        score = calculate_quality_score(
            total_files=10,
            issues=issues,
            avg_complexity=2.0,
            maintainability=80.0,
            missing_docstring_ratio=0.0,
        )
        assert score < 100
        assert score >= 75

    def test_high_complexity_reduces_score(self):
        score = calculate_quality_score(
            total_files=10,
            issues=[],
            avg_complexity=15.0,
            maintainability=80.0,
            missing_docstring_ratio=0.0,
        )
        assert score < 100

    def test_missing_docstrings_reduce_score(self):
        score = calculate_quality_score(
            total_files=10,
            issues=[],
            avg_complexity=2.0,
            maintainability=80.0,
            missing_docstring_ratio=1.0,
        )
        assert score < 100

    def test_score_never_below_zero(self):
        issues = [
            QualityIssue(severity="HIGH", category="test", message="test", file_path="f.py")
            for _ in range(100)
        ]
        score = calculate_quality_score(
            total_files=10,
            issues=issues,
            avg_complexity=50.0,
            maintainability=0.0,
            missing_docstring_ratio=1.0,
        )
        assert score >= 0

    def test_score_never_above_100(self):
        score = calculate_quality_score(
            total_files=10,
            issues=[],
            avg_complexity=1.0,
            maintainability=100.0,
            missing_docstring_ratio=0.0,
        )
        assert score <= 100

    def test_none_maintainability(self):
        score = calculate_quality_score(
            total_files=10,
            issues=[],
            avg_complexity=2.0,
            maintainability=None,
            missing_docstring_ratio=0.0,
        )
        assert score == 100
