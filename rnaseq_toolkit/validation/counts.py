"""
Validation of RNA-seq raw count matrices.

This module provides the CountMatrixValidator class to perform sanity checks on
the input count DataFrame, ensuring all requirements for downstream RNA-seq
analyses (like DESeq2 or edgeR) are met.
"""

import pandas as pd
import numpy as np
import pandas.api.types as ptypes

from .report import ValidationReport

# Validation Configuration Constants
MAX_EXAMPLES = 10
MIN_GENES = 1000
MIN_SAMPLES = 2


class CountMatrixValidator:
    """
    Validator for RNA-seq raw count matrices.

    Parameters
    ----------
    df : pandas.DataFrame
        The RNA-seq raw count matrix to validate.

    Attributes
    ----------
    df : pandas.DataFrame
        The count matrix under validation.
    report : ValidationReport
        The report compiling all validation errors and warnings.
    """

    def __init__(self, df: pd.DataFrame) -> None:
        """
        Initialize the validator with a count matrix DataFrame.

        Parameters
        ----------
        df : pandas.DataFrame
            The raw count matrix to validate.

        Raises
        ------
        TypeError
            If the input df is not a pandas DataFrame.
        """
        if not isinstance(df, pd.DataFrame):
            raise TypeError(f"Input must be a pandas DataFrame, got {type(df).__name__}")
        self.df: pd.DataFrame = df
        self.report: ValidationReport = ValidationReport()

    def validate(self) -> ValidationReport:
        """
        Orchestrate and run all validation checks on the count matrix.

        Returns
        -------
        ValidationReport
            The validation report containing all collected errors and warnings.
        """
        self.check_empty_dataframe()
        if self.report.has_errors():
            return self.report

        self.check_missing_gene_ids()
        self.check_duplicate_gene_ids()
        self.check_duplicate_sample_names()
        self.check_missing_values()
        self.check_numeric_values()
        self.check_negative_counts()
        self.check_integer_counts()
        self.check_matrix_dimensions()

        return self.report

    # --- Helper Methods ---

    def _is_empty(self) -> bool:
        """
        Check if the DataFrame is empty.

        Returns
        -------
        bool
            True if the DataFrame contains no data, False otherwise.
        """
        return self.df.empty

    def _to_numeric(self, series: pd.Series) -> pd.Series:
        """
        Safely convert a Series to numeric type, coercing errors to NaN.

        Parameters
        ----------
        series : pandas.Series
            The series to convert.

        Returns
        -------
        pandas.Series
            The coerced numeric series.
        """
        return pd.to_numeric(series, errors="coerce")

    def _format_examples(self, examples: list, bullet: bool = False) -> str:
        """
        Format a list of examples into a clean string representation.

        Parameters
        ----------
        examples : list
            A list of items to format as examples.
        bullet : bool, default False
            Whether to prefix each example with a bullet point '- '.

        Returns
        -------
        str
            A formatted string of examples.
        """
        prefix = "- " if bullet else ""
        return "\n".join(f"{prefix}{ex}" for ex in examples)

    def _add_error(self, message: str) -> None:
        """
        Add an error message to the validation report.

        Parameters
        ----------
        message : str
            The error message describing the detected issue.
        """
        self.report.add_error(message)

    def _add_warning(self, message: str) -> None:
        """
        Add a warning message to the validation report.

        Parameters
        ----------
        message : str
            The warning message describing the detected issue.
        """
        self.report.add_warning(message)

    # --- Validation Methods ---

    def check_empty_dataframe(self) -> None:
        """
        Check if the input DataFrame is empty.

        Checks if the DataFrame has zero rows or zero columns,
        and adds an error message to the validation report if empty.
        """
        if self.df.shape[0] == 0 and self.df.shape[1] == 0:
            self._add_error("Empty DataFrame detected. The count matrix contains no rows or columns.")
        elif self.df.shape[0] == 0:
            self._add_error("Empty DataFrame detected. The count matrix has zero rows.")
        elif self.df.shape[1] == 0:
            self._add_error("Empty DataFrame detected. The count matrix has zero columns.")

    def check_missing_gene_ids(self) -> None:
        """
        Check for missing, empty, or whitespace-only gene identifiers.

        Inspects the DataFrame index for NaN values, empty strings,
        or whitespace-only string values. Adds an error message to the
        validation report if any are detected.
        """
        if self._is_empty():
            return

        nan_mask = pd.isna(self.df.index)
        empty_str_mask = np.array([
            isinstance(val, str) and val.strip() == ""
            for val in self.df.index
        ])
        missing_mask = nan_mask | empty_str_mask

        if missing_mask.any():
            num_missing = missing_mask.sum()
            row_positions = np.where(missing_mask)[0] + 1
            examples = row_positions[:MAX_EXAMPLES].tolist()

            msg = (
                f"Missing gene identifiers detected.\n"
                f"Number of missing gene IDs: {num_missing}\n"
                f"Row positions of missing gene IDs: {examples}"
            )
            self._add_error(msg)

    def check_duplicate_gene_ids(self) -> None:
        """
        Check for duplicate gene identifiers in the matrix index.

        Identifies duplicate index entries and reports the total count of
        duplicated genes along with up to MAX_EXAMPLES duplicates.
        """
        if self._is_empty():
            return

        duplicated_mask = self.df.index.duplicated(keep="first")
        if duplicated_mask.any():
            duplicate_ids = self.df.index[duplicated_mask].unique()
            num_duplicates = len(duplicate_ids)

            examples = [str(x) for x in duplicate_ids[:MAX_EXAMPLES]]
            examples_str = self._format_examples(examples)

            msg = (
                f"Duplicate gene identifiers detected.\n\n"
                f"Number of duplicated genes: {num_duplicates}\n\n"
                f"Examples:\n{examples_str}"
            )
            self._add_error(msg)

    def check_duplicate_sample_names(self) -> None:
        """
        Check for duplicate sample names in column headers.

        Identifies duplicate column names and reports the count and up to
        MAX_EXAMPLES of duplicated names.
        """
        if self._is_empty():
            return

        columns = pd.Series(self.df.columns)
        duplicated_mask = columns.duplicated(keep="first")
        if duplicated_mask.any():
            duplicate_names = columns[duplicated_mask].unique()
            num_duplicates = len(duplicate_names)

            examples = [str(x) for x in duplicate_names[:MAX_EXAMPLES]]
            examples_str = self._format_examples(examples)

            msg = (
                f"Duplicate sample names detected in columns.\n\n"
                f"Number of duplicated sample names: {num_duplicates}\n\n"
                f"Examples:\n{examples_str}"
            )
            self._add_error(msg)

    def check_missing_values(self) -> None:
        """
        Check for any missing cells (NaN or None) in expression counts.

        Identifies the total count of missing cells and lists the affected
        columns along with their respective missing value counts.
        """
        if self._is_empty():
            return

        missing_counts = self.df.isna().sum()
        total_missing = missing_counts.sum()

        if total_missing > 0:
            lines = [
                "Missing values detected in the count matrix.",
                f"Total number of missing cells: {total_missing}",
                "",
                "Affected columns and missing value counts:"
            ]
            for col_name, count in missing_counts.items():
                if count > 0:
                    lines.append(f"- {col_name}: {count}")

            self._add_error("\n".join(lines))

    def check_numeric_values(self) -> None:
        """
        Check that all expression values in the matrix are numeric.

        Inspects column data types and individual cells to ensure no
        non-numeric values (e.g., text, strings, boolean values) exist.
        Excludes missing values from this check.
        """
        if self._is_empty():
            return

        non_numeric_cols = []  # List of tuples: (col_idx, col_name)
        examples_by_col = {}   # col_idx -> list of examples

        for col_idx, (col_name, series) in enumerate(self.df.items()):
            if ptypes.is_numeric_dtype(series) and not ptypes.is_bool_dtype(series):
                continue

            is_num = series.apply(
                lambda x: isinstance(x, (int, float, np.integer, np.floating))
                and not isinstance(x, bool)
            )
            is_missing = series.isna()
            non_numeric_mask = ~is_num & ~is_missing

            if non_numeric_mask.any():
                non_numeric_cols.append((col_idx, col_name))
                examples_by_col[col_idx] = series[non_numeric_mask].unique()[:MAX_EXAMPLES]
            elif ptypes.is_bool_dtype(series):
                non_numeric_cols.append((col_idx, col_name))
                examples_by_col[col_idx] = [True, False]

        if non_numeric_cols:
            lines = [
                "Non-numeric values detected in the expression counts.",
                f"Affected columns: {', '.join(str(c[1]) for c in non_numeric_cols)}",
                "",
                "Examples of non-numeric values:"
            ]
            for col_idx, col_name in non_numeric_cols:
                examples_str = ", ".join(repr(x) for x in examples_by_col[col_idx])
                lines.append(f"- Column '{col_name}' (index {col_idx}): {examples_str}")

            self._add_error("\n".join(lines))

    def check_negative_counts(self) -> None:
        """
        Check for negative expression values (counts less than 0).

        Finds any counts below 0 and reports the total count and examples
        containing their row (gene) and column (sample) coordinates.
        """
        if self._is_empty():
            return

        negative_examples = []
        total_negatives = 0

        for col_idx, (col_name, series) in enumerate(self.df.items()):
            numeric_series = self._to_numeric(series)
            neg_mask = (numeric_series < 0) & numeric_series.notna()
            neg_count = neg_mask.sum()

            if neg_count > 0:
                total_negatives += neg_count
                row_indices = np.where(neg_mask)[0]
                for r_idx in row_indices:
                    gene_id = self.df.index[r_idx]
                    val = series.iloc[r_idx]
                    negative_examples.append(f"Row (GeneID): '{gene_id}', Column (Sample): '{col_name}', Value: {val}")

        if total_negatives > 0:
            examples = negative_examples[:MAX_EXAMPLES]
            examples_str = self._format_examples(examples, bullet=True)
            msg = (
                f"Negative count values detected.\n\n"
                f"Total number of negative cells: {total_negatives}\n\n"
                f"Examples:\n{examples_str}"
            )
            self._add_error(msg)

    def check_integer_counts(self) -> None:
        """
        Check that all expression values are integers.

        Ensures that every numeric count is a whole number (no fractional part),
        which is required for downstream tools like DESeq2 and edgeR.
        """
        if self._is_empty():
            return

        non_integer_examples = []
        total_non_integers = 0

        for col_idx, (col_name, series) in enumerate(self.df.items()):
            numeric_series = self._to_numeric(series)
            non_int_mask = (numeric_series % 1 != 0) & numeric_series.notna()
            non_int_count = non_int_mask.sum()

            if non_int_count > 0:
                total_non_integers += non_int_count
                row_indices = np.where(non_int_mask)[0]
                for r_idx in row_indices:
                    gene_id = self.df.index[r_idx]
                    val = series.iloc[r_idx]
                    non_integer_examples.append(f"Row (GeneID): '{gene_id}', Column (Sample): '{col_name}', Value: {val}")

        if total_non_integers > 0:
            examples = non_integer_examples[:MAX_EXAMPLES]
            examples_str = self._format_examples(examples, bullet=True)
            msg = (
                f"Non-integer count values detected. DESeq2 and edgeR require raw integer counts.\n\n"
                f"Total number of non-integer cells: {total_non_integers}\n\n"
                f"Examples:\n{examples_str}"
            )
            self._add_error(msg)

    def check_matrix_dimensions(self) -> None:
        """
        Check that the count matrix has minimum recommended dimensions.

        Checks if the number of genes is at least MIN_GENES, and the number of
        samples is at least MIN_SAMPLES. Adds warning messages if either
        threshold is not met.
        """
        num_genes = self.df.shape[0]
        num_samples = self.df.shape[1]

        if num_genes < MIN_GENES:
            self._add_warning(
                f"Too few genes detected. The count matrix contains {num_genes} genes, "
                f"but a minimum of {MIN_GENES} is recommended."
            )
        if num_samples < MIN_SAMPLES:
            self._add_warning(
                f"Too few samples detected. The count matrix contains {num_samples} samples, "
                f"but a minimum of {MIN_SAMPLES} is recommended."
            )
