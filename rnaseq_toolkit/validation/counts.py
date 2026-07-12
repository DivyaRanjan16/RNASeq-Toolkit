"""
Validation module for RNA-seq raw count matrices.
"""

import numpy as np
import pandas as pd

from .report import ValidationReport


class CountMatrixValidator:
    """
    Validator for RNA-seq raw count matrices.

    This class performs quality control and validation on raw expression count
    matrices (in the form of pandas DataFrames) before downstream analysis.
    It checks for integrity issues such as empty matrices, missing/duplicate
    gene and sample IDs, missing expression values, non-numeric or negative
    counts, and decimal numbers where integers are expected.

    Attributes
    ----------
    df : pd.DataFrame
        The count matrix to validate. Rows must represent genes and columns
        must represent samples.
    report : ValidationReport
        The report accumulating any validation errors and warnings.
    MIN_GENES : int
        Minimum suggested number of genes (rows). Default is 100.
    MIN_SAMPLES : int
        Minimum suggested number of samples (columns). Default is 2.
    """

    MIN_GENES: int = 100
    MIN_SAMPLES: int = 2

    def __init__(self, df: pd.DataFrame) -> None:
        """
        Initialize the count matrix validator.

        Parameters
        ----------
        df : pd.DataFrame
            The count matrix to validate.

        Raises
        ------
        TypeError
            If input is not a pandas DataFrame.
        """
        if not isinstance(df, pd.DataFrame):
            raise TypeError("Input must be a pandas.DataFrame")

        self.df: pd.DataFrame = df
        self.report: ValidationReport = ValidationReport()

    def validate(self) -> ValidationReport:
        """
        Orchestrate and run all validation checks on the count matrix.

        This method runs all individual validation rules in sequence, collecting
        all errors and warnings without stopping at the first failure.

        Returns
        -------
        ValidationReport
            The validation report containing all collected errors and warnings.
        """
        self.check_empty_dataframe()
        self.check_missing_gene_ids()
        self.check_duplicate_gene_ids()
        self.check_duplicate_sample_names()
        self.check_missing_values()
        self.check_numeric_values()
        self.check_negative_counts()
        self.check_integer_counts()
        self.check_dimensions()
        return self.report

    def check_empty_dataframe(self) -> None:
        """
        Check if the DataFrame is empty (zero rows or zero columns).

        Adds a critical error to the report if the matrix is empty.
        """
        if self.df.empty or self.df.shape[0] == 0 or self.df.shape[1] == 0:
            self.report.add_error(
                "The count matrix is empty. It must contain at least one row and one column."
            )

    def check_missing_gene_ids(self) -> None:
        """
        Check for missing, empty, or whitespace-only gene identifiers.

        Adds a critical error to the report listing the number of missing
        gene IDs and examples of row positions where they occur.
        """
        nan_indices = np.where(self.df.index.isna())[0]

        empty_indices = []
        for i, val in enumerate(self.df.index):
            if pd.isna(val):
                continue
            if isinstance(val, str):
                if not val.strip():
                    empty_indices.append(i)
            elif val == "":
                empty_indices.append(i)

        all_missing_indices = sorted(list(nan_indices) + empty_indices)

        if all_missing_indices:
            total_missing = len(all_missing_indices)
            examples = [f"Row {idx + 1}" for idx in all_missing_indices[:5]]
            examples_str = "\n".join(examples)
            self.report.add_error(
                f"Missing or invalid gene identifiers detected.\n"
                f"Number of invalid gene IDs (NaN, empty, or whitespace-only): {total_missing}\n"
                f"Examples (1-based row numbers):\n{examples_str}"
            )

    def check_duplicate_gene_ids(self) -> None:
        """
        Check for duplicate gene identifiers (index values).

        Adds a critical error to the report listing the total number of
        duplicated gene IDs and examples of the duplicates.
        """
        if self.df.index.empty:
            return

        # Find duplicates (unique duplicate values)
        duplicated_mask = self.df.index.duplicated(keep="first")
        duplicated_ids = self.df.index[duplicated_mask]

        if not duplicated_ids.empty:
            unique_duplicates = pd.Series(duplicated_ids).unique()
            total_duplicates = len(unique_duplicates)
            examples = [str(val) for val in unique_duplicates[:10]]
            examples_str = "\n".join(examples)
            self.report.add_error(
                f"Duplicate gene identifiers detected.\n"
                f"Number of duplicated genes: {total_duplicates}\n"
                f"Examples:\n{examples_str}"
            )

    def check_duplicate_sample_names(self) -> None:
        """
        Check for duplicate sample names (column names).

        Adds a critical error to the report listing the duplicated sample names.
        """
        if self.df.columns.empty:
            return

        cols = pd.Series(self.df.columns)
        duplicated_cols = cols[cols.duplicated(keep="first")]

        if not duplicated_cols.empty:
            unique_duplicated_cols = duplicated_cols.unique()
            examples = [str(col) for col in unique_duplicated_cols[:10]]
            examples_str = "\n".join(examples)
            self.report.add_error(
                f"Duplicate sample names (column names) detected.\n"
                f"Number of duplicated samples: {len(unique_duplicated_cols)}\n"
                f"Examples:\n{examples_str}"
            )

    def check_missing_values(self) -> None:
        """
        Check for missing cells (NaN/None) in expression counts.

        Adds a critical error to the report listing the total number of missing
        values and the columns in which they are located.
        """
        missing_counts = self.df.isna().sum()
        total_missing = missing_counts.sum()

        if total_missing > 0:
            cols_with_missing = missing_counts[missing_counts > 0]
            examples = []
            for col, count in cols_with_missing.items():
                examples.append(f"Column '{col}': {count} missing value(s)")
            examples_str = "\n".join(examples[:10])
            self.report.add_error(
                f"Missing values (NaN/None) detected in count matrix.\n"
                f"Total missing values: {total_missing}\n"
                f"Affected columns:\n{examples_str}"
            )

    def check_numeric_values(self) -> None:
        """
        Check that all expression values in the count matrix are numeric.

        Reject non-numeric values (such as strings or text). Adds a critical
        error to the report listing the affected columns and examples.
        """
        non_numeric_details = {}

        for col_name, series in self.df.items():
            # Check for boolean dtype explicitly
            if pd.api.types.is_bool_dtype(series.dtype):
                non_numeric_details[col_name] = ["True", "False"]
                continue

            # If not a standard numeric dtype, check for parseability
            if not (pd.api.types.is_numeric_dtype(series.dtype) and not pd.api.types.is_bool_dtype(series.dtype)):
                original_nan = series.isna()
                coerced = pd.to_numeric(series, errors="coerce")
                non_numeric_mask = coerced.isna() & ~original_nan

                if non_numeric_mask.any():
                    non_numeric_vals = series[non_numeric_mask].unique()
                    examples = [str(val) for val in non_numeric_vals]
                    non_numeric_details[col_name] = examples

        if non_numeric_details:
            examples_list = []
            for col, vals in non_numeric_details.items():
                vals_str = ", ".join(f"'{v}'" for v in vals[:5])
                examples_list.append(f"Column '{col}': found non-numeric values like {vals_str}")
            examples_str = "\n".join(examples_list)
            self.report.add_error(
                f"Non-numeric values detected in expression counts.\n"
                f"Affected columns: {list(non_numeric_details.keys())}\n"
                f"Examples:\n{examples_str}"
            )

    def check_negative_counts(self) -> None:
        """
        Check for negative count values in the matrix.

        Adds a critical error to the report listing the total number of negative
        values and examples with their gene IDs and sample columns.
        """
        total_negatives = 0
        negative_examples = []

        for col_name, series in self.df.items():
            numeric_col = pd.to_numeric(series, errors="coerce")
            neg_mask = numeric_col < 0
            if neg_mask.any():
                neg_values = series[neg_mask]
                total_negatives += len(neg_values)
                for gene_id, val in neg_values.items():
                    if len(negative_examples) < 10:
                        negative_examples.append(f"Gene '{gene_id}' in Column '{col_name}': {val}")

        if total_negatives > 0:
            examples_str = "\n".join(negative_examples)
            self.report.add_error(
                f"Negative counts detected in matrix.\n"
                f"Number of negative count values: {total_negatives}\n"
                f"Examples:\n{examples_str}"
            )

    def check_integer_counts(self) -> None:
        """
        Check if count values are integers (raw counts).

        Reject decimal counts (e.g. 1.4, 3.8) since downstream tools like
        DESeq2 and edgeR require raw counts. Adds a critical error to the report
        if any decimal values are found.
        """
        total_decimals = 0
        decimal_examples = []

        for col_name, series in self.df.items():
            numeric_col = pd.to_numeric(series, errors="coerce")
            numeric_col = numeric_col.dropna()

            # Find values where value differs from its rounded integer equivalent
            decimal_mask = np.abs(numeric_col - np.round(numeric_col)) > 1e-9
            if decimal_mask.any():
                decimal_values = series[decimal_mask]
                total_decimals += len(decimal_values)
                for gene_id, val in decimal_values.items():
                    if len(decimal_examples) < 10:
                        decimal_examples.append(f"Gene '{gene_id}' in Column '{col_name}': {val}")

        if total_decimals > 0:
            examples_str = "\n".join(decimal_examples)
            self.report.add_error(
                f"Decimal (non-integer) counts detected in matrix.\n"
                f"Number of non-integer values: {total_decimals}\n"
                f"Reason: DESeq2 and edgeR require raw integer counts for analysis.\n"
                f"Examples:\n{examples_str}"
            )

    def check_dimensions(self) -> None:
        """
        Check if matrix dimensions meet minimum guidelines.

        Adds a warning to the report if the number of genes is below MIN_GENES
        or if the number of samples is below MIN_SAMPLES.
        """
        num_genes = self.df.shape[0]
        if num_genes < self.MIN_GENES:
            self.report.add_warning(
                f"Fewer than {self.MIN_GENES} genes detected. "
                f"The matrix contains {num_genes} gene(s). "
                "Downstream analysis might not have sufficient statistical power."
            )

        num_samples = self.df.shape[1]
        if num_samples < self.MIN_SAMPLES:
            self.report.add_warning(
                f"Fewer than {self.MIN_SAMPLES} samples detected. "
                f"The matrix contains {num_samples} sample(s). "
                "At least 2 samples are required for any comparative analysis."
            )
