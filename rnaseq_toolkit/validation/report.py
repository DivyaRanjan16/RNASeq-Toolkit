"""
Container class for storing validation results.

This module defines the ValidationReport class used by
all validation modules in RNASeq-Toolkit.
"""

from typing import Any


class ValidationReport:
    """
    A report container for storing and organizing validation results.

    This class collects validation errors and warnings, determines whether
    validation passed, and provides summary formats.

    Attributes
    ----------
    errors : list of str
        List of critical validation errors.
    warnings : list of str
        List of non-critical validation warnings.
    """

    def __init__(self) -> None:
        """Initialize an empty validation report."""
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def add_error(self, message: str) -> None:
        """
        Add a validation error to the report.

        The message is stripped of leading and trailing whitespace.
        Empty or whitespace-only messages are ignored.

        Parameters
        ----------
        message : str
            The error message to add.
        """
        if not message:
            return
        cleaned = message.strip()
        if cleaned:
            self.errors.append(cleaned)

    def add_warning(self, message: str) -> None:
        """
        Add a validation warning to the report.

        The message is stripped of leading and trailing whitespace.
        Empty or whitespace-only messages are ignored.

        Parameters
        ----------
        message : str
            The warning message to add.
        """
        if not message:
            return
        cleaned = message.strip()
        if cleaned:
            self.warnings.append(cleaned)

    def has_errors(self) -> bool:
        """
        Check if the report contains any errors.

        Returns
        -------
        bool
            True if one or more errors are present, False otherwise.
        """
        return self.error_count > 0

    def has_warnings(self) -> bool:
        """
        Check if the report contains any warnings.

        Returns
        -------
        bool
            True if one or more warnings are present, False otherwise.
        """
        return self.warning_count > 0

    @property
    def passed(self) -> bool:
        """
        Check if validation passed (i.e., no errors detected).

        Returns
        -------
        bool
            True if errors list is empty, False otherwise.
        """
        return self.error_count == 0

    @property
    def error_count(self) -> int:
        """
        Get the total number of recorded errors.

        Returns
        -------
        int
            Number of errors.
        """
        return len(self.errors)

    @property
    def warning_count(self) -> int:
        """
        Get the total number of recorded warnings.

        Returns
        -------
        int
            Number of warnings.
        """
        return len(self.warnings)

    def __bool__(self) -> bool:
        """
        Return the boolean representation of the report, matching `passed`.

        Returns
        -------
        bool
            True if validation passed, False otherwise.
        """
        return self.passed

    def __len__(self) -> int:
        """
        Return the total number of errors and warnings.

        Returns
        -------
        int
            Sum of error and warning counts.
        """
        return self.error_count + self.warning_count

    def __str__(self) -> str:
        """
        Return the human-readable validation summary.

        Returns
        -------
        str
            A formatted multi-line validation summary.
        """
        return self.summary()

    def __repr__(self) -> str:
        """
        Return a debugging string representation of the ValidationReport.

        Returns
        -------
        str
            A string showing the class name, passed status, error count,
            and warning count.
        """
        return (
            f"{self.__class__.__name__}("
            f"passed={self.passed}, "
            f"errors={self.error_count}, "
            f"warnings={self.warning_count})"
        )

    def summary(self) -> str:
        """
        Produce a human-readable validation summary.

        Returns
        -------
        str
            A formatted multi-line summary of validation status, errors,
            and warnings.
        """
        parts = [
            "Validation Summary",
            "==================",
            "",
            f"Status: {'PASSED' if self.passed else 'FAILED'}"
        ]

        if self.errors:
            parts.append("")
            parts.append(f"Errors ({self.error_count})")
            parts.append("-" * len(f"Errors ({self.error_count})"))
            parts.append("")
            error_items = [f"• {err}" for err in self.errors]
            parts.append("\n".join(error_items))

        if self.warnings:
            parts.append("")
            parts.append(f"Warnings ({self.warning_count})")
            parts.append("-" * len(f"Warnings ({self.warning_count})"))
            parts.append("")
            warning_items = [f"• {warn}" for warn in self.warnings]
            parts.append("\n".join(warning_items))

        return "\n".join(parts)

    def to_dict(self) -> dict[str, Any]:
        """
        Convert the report to a dictionary representation.

        Returns
        -------
        dict of str to Any
            A dictionary containing passed status, errors, warnings,
            and counts.
        """
        return {
            "passed": self.passed,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "error_count": self.error_count,
            "warning_count": self.warning_count
        }
