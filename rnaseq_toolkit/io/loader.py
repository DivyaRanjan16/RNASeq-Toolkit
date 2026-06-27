"""
RNASeq-Toolkit

Module:
    loader.py

Description:
    Functions for loading tabular input files used in bulk RNA-seq analysis.

Author:
    Divya Ranjan Pradhan

License:
    MIT
"""

from pathlib import Path

import pandas as pd

SUPPORTED_DELIMITERS = {
    ".csv": ",",
    ".tsv": "\t",
    ".tab": "\t",
    ".txt": "\t",
}


def load_table(
    file_path: str | Path,
    index_col: int | str | None = 0,
    header: int | None = 0,
    **kwargs,
) -> pd.DataFrame:
    """
    Load a tabular file into a pandas DataFrame.

    Supported file formats (v0.1):
        - CSV (.csv)
        - TSV (.tsv)
        - TAB (.tab)
        - TXT (.txt, assumed tab-delimited)

    Parameters
    ----------
    file_path : str or pathlib.Path
        Path to the input file.

    index_col : int, str or None, optional
        Column to use as the DataFrame index.
        Default is 0.

    header : int or None, optional
        Row to use as the column names.
        Default is 0.

    **kwargs
        Additional keyword arguments passed directly to
        pandas.read_csv().

    Returns
    -------
    pandas.DataFrame
        Loaded tabular data.

    Raises
    ------
    FileNotFoundError
        If the input file does not exist.

    IsADirectoryError
        If the supplied path is a directory.

    pandas.errors.EmptyDataError
        If the file is empty.

    pandas.errors.ParserError
        If pandas cannot parse the file.

    UnicodeDecodeError
        If the file encoding is invalid.

    PermissionError
        If the file cannot be accessed.

    ValueError
        If the file extension is unsupported.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Input file not found:\n{path}"
        )

    if path.is_dir():
        raise IsADirectoryError(
            f"Expected a file but received a directory:\n{path}"
        )

    if path.stat().st_size == 0:
        raise pd.errors.EmptyDataError(
            f"The file '{path.name}' is empty."
        )

    suffix = path.suffix.lower()

    if suffix not in SUPPORTED_DELIMITERS:
        supported = ", ".join(SUPPORTED_DELIMITERS.keys())
        raise ValueError(
            f"Unsupported file format '{suffix}'. "
            f"Supported formats are: {supported}"
        )

    separator = SUPPORTED_DELIMITERS[suffix]

    return pd.read_csv(
        path,
        sep=kwargs.pop("sep", separator),
        index_col=index_col,
        header=header,
        **kwargs,
    )


def load_counts(
    file_path: str | Path,
    **kwargs,
) -> pd.DataFrame:
    """
    Load an RNA-seq count matrix.

    Parameters
    ----------
    file_path : str or pathlib.Path
        Path to the count matrix.

    Returns
    -------
    pandas.DataFrame
        RNA-seq count matrix.
    """

    return load_table(
        file_path=file_path,
        index_col=0,
        header=0,
        **kwargs,
    )


def load_metadata(
    file_path: str | Path,
    **kwargs,
) -> pd.DataFrame:
    """
    Load sample metadata.

    Parameters
    ----------
    file_path : str or pathlib.Path
        Path to the metadata file.

    Returns
    -------
    pandas.DataFrame
        Metadata table.
    """

    return load_table(
        file_path=file_path,
        index_col=0,
        header=0,
        **kwargs,
    )


def load_gene_lengths(
    file_path: str | Path,
    **kwargs,
) -> pd.DataFrame:
    """
    Load gene length information.

    Parameters
    ----------
    file_path : str or pathlib.Path
        Path to the gene length file.

    Returns
    -------
    pandas.DataFrame
        Gene length table.
    """

    return load_table(
        file_path=file_path,
        index_col=0,
        header=0,
        **kwargs,
    )