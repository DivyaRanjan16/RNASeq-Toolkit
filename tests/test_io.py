"""
Unit tests for loader.py
"""

from pathlib import Path

import pandas as pd
import pytest

from rnaseq_toolkit.io.loader import load_table


def test_load_valid_csv(tmp_path):
    """Test loading a valid CSV file."""

    file = tmp_path / "counts.csv"

    file.write_text(
        "GeneID,S1,S2\n"
        "GeneA,10,20\n"
        "GeneB,30,40\n"
    )

    df = load_table(file)

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2, 2)
    assert list(df.columns) == ["S1", "S2"]


def test_load_valid_tsv(tmp_path):
    """Test loading a valid TSV file."""

    file = tmp_path / "counts.tsv"

    file.write_text(
        "GeneID\tS1\tS2\n"
        "GeneA\t10\t20\n"
        "GeneB\t30\t40\n"
    )

    df = load_table(file)

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2, 2)


def test_missing_file():
    """Test loading a non-existent file."""

    with pytest.raises(FileNotFoundError):
        load_table("does_not_exist.csv")


def test_empty_file(tmp_path):
    """Test loading an empty file."""

    file = tmp_path / "empty.csv"

    file.touch()

    with pytest.raises(pd.errors.EmptyDataError):
        load_table(file)


def test_directory_input(tmp_path):
    """Passing a directory instead of a file."""

    with pytest.raises(IsADirectoryError):
        load_table(tmp_path)


def test_unsupported_extension(tmp_path):
    """Test unsupported file extension."""

    file = tmp_path / "counts.fasta"

    file.write_text(">gene\nATCG")

    with pytest.raises(ValueError):
        load_table(file)