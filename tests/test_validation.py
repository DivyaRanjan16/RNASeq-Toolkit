"""
Tests for validation module.

Implemented in Sprint 2.
"""

"""
Unit tests for the validation module.

Tests both:
1. ValidationReport
2. CountMatrixValidator
"""

import numpy as np
import pandas as pd

from rnaseq_toolkit.validation.report import ValidationReport
from rnaseq_toolkit.validation.counts import CountMatrixValidator


# ============================================================
# ValidationReport Tests
# ============================================================

def test_validation_report_initialization():
    """Test initialization of an empty ValidationReport."""

    report = ValidationReport()

    assert report.errors == []
    assert report.warnings == []
    assert report.passed is True
    assert report.error_count == 0
    assert report.warning_count == 0
    assert len(report) == 0


def test_add_error():
    """Test adding an error."""

    report = ValidationReport()

    report.add_error("Duplicate gene identifiers detected.")

    assert report.error_count == 1
    assert report.has_errors()
    assert report.passed is False
    assert "Duplicate gene identifiers detected." in report.errors


def test_add_warning():
    """Test adding a warning."""

    report = ValidationReport()

    report.add_warning("Too few samples.")

    assert report.warning_count == 1
    assert report.has_warnings()
    assert report.passed is True
    assert "Too few samples." in report.warnings


def test_bool_representation():
    """Test boolean representation."""

    report = ValidationReport()

    assert bool(report) is True

    report.add_error("Error")

    assert bool(report) is False


def test_len_representation():
    """Test __len__ implementation."""

    report = ValidationReport()

    report.add_error("Error 1")
    report.add_error("Error 2")
    report.add_warning("Warning 1")
    report.add_warning("Warning 2")
    report.add_warning("Warning 3")

    assert len(report) == 5


def test_to_dict():
    """Test dictionary conversion."""

    report = ValidationReport()

    report.add_error("Duplicate genes")
    report.add_warning("Few samples")

    result = report.to_dict()

    assert result["passed"] is False
    assert result["error_count"] == 1
    assert result["warning_count"] == 1
    assert "Duplicate genes" in result["errors"]
    assert "Few samples" in result["warnings"]


def test_summary():
    """Test summary generation."""

    report = ValidationReport()

    report.add_error("Duplicate genes")
    report.add_warning("Few samples")

    summary = report.summary()

    assert "Validation Summary" in summary
    assert "FAILED" in summary
    assert "Duplicate genes" in summary
    assert "Few samples" in summary


# ============================================================
# CountMatrixValidator Tests
# ============================================================

def test_valid_count_matrix():
    """A valid count matrix should pass validation."""

    df = pd.DataFrame(
        {
            "Sample1": [10, 20, 30],
            "Sample2": [15, 25, 35],
        },
        index=["GeneA", "GeneB", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.passed


def test_duplicate_gene_ids():
    """Duplicate gene identifiers should produce an error."""

    df = pd.DataFrame(
        {
            "Sample1": [10, 20, 30],
            "Sample2": [15, 25, 35],
        },
        index=["GeneA", "GeneA", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_errors()
    assert "Duplicate gene identifiers" in report.summary()


def test_missing_values():
    """Missing values should produce an error."""

    df = pd.DataFrame(
        {
            "Sample1": [10, np.nan, 30],
            "Sample2": [15, 25, 35],
        },
        index=["GeneA", "GeneB", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_errors()
    assert "Missing values" in report.summary()


def test_negative_counts():
    """Negative counts should produce an error."""

    df = pd.DataFrame(
        {
            "Sample1": [10, -5, 30],
            "Sample2": [15, 25, 35],
        },
        index=["GeneA", "GeneB", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_errors()
    assert report.error_count == 1
    assert "negative" in report.summary().lower()


def test_non_integer_counts():
    """Decimal counts should produce an error."""

    df = pd.DataFrame(
        {
            "Sample1": [10, 20.5, 30],
            "Sample2": [15, 25, 35],
        },
        index=["GeneA", "GeneB", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_errors()
    assert report.error_count == 1
    assert "non-integer" in report.summary().lower()


def test_duplicate_sample_names():
    """Duplicate sample names should produce an error."""

    df = pd.DataFrame(
        np.array([[10, 15], [20, 25], [30, 35]]),
        columns=["Sample1", "Sample1"],
        index=["GeneA", "GeneB", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_errors()
    assert "Duplicate sample names" in report.summary()


def test_empty_dataframe():
    """Empty DataFrame should produce an error."""

    df = pd.DataFrame()

    report = CountMatrixValidator(df).validate()

    assert report.has_errors()
    assert "empty" in report.summary().lower()


def test_too_few_genes_warning():
    """Too few genes should produce a warning."""

    df = pd.DataFrame(
        {
            "Sample1": [10, 20],
            "Sample2": [15, 25],
        },
        index=["GeneA", "GeneB"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_warnings()
    assert "gene" in report.summary().lower()


def test_too_few_samples_warning():
    """Too few samples should produce a warning."""

    df = pd.DataFrame(
        {
            "Sample1": [10, 20, 30],
        },
        index=["GeneA", "GeneB", "GeneC"],
    )

    report = CountMatrixValidator(df).validate()

    assert report.has_warnings()
    assert "sample" in report.summary().lower()