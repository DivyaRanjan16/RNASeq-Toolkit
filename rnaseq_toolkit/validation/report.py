"""
Validation Report.

This module defines the ValidationReport class, which is used to accumulate
and represent errors and warnings detected during the validation of RNA-seq tables.
"""

from typing import List


class ValidationReport:
    """
    A class to collect and represent validation errors and warnings.

    Attributes
    ----------
    errors : list of str
        List of error messages collected during validation.
    warnings : list of str
        List of warning messages collected during validation.
    """

    def __init__(self) -> None:
        """Initialize an empty validation report."""
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def add_error(self, message: str) -> None:
        """
        Add an error message to the report.

        Parameters
        ----------
        message : str
            The error message describing the detected issue.
        """
        self.errors.append(message)

    def add_warning(self, message: str) -> None:
        """
        Add a warning message to the report.

        Parameters
        ----------
        message : str
            The warning message describing the detected issue.
        """
        self.warnings.append(message)

    @property
    def is_valid(self) -> bool:
        """
        Check if the validation was successful (contains zero errors).

        Returns
        -------
        bool
            True if there are no errors, False otherwise.
        """
        return len(self.errors) == 0

    def has_errors(self) -> bool:
        """
        Check if the report contains any error messages.

        Returns
        -------
        bool
            True if the report has errors, False otherwise.
        """
        return len(self.errors) > 0


    def __repr__(self) -> str:
        """
        Get a developer-friendly representation of the validation report.

        Returns
        -------
        str
            A string showing the status and counts of errors and warnings.
        """
        return (
            f"ValidationReport(is_valid={self.is_valid}, "
            f"errors={len(self.errors)}, warnings={len(self.warnings)})"
        )

    def __str__(self) -> str:
        """
        Get a user-friendly string representation of the validation report.

        Returns
        -------
        str
            A formatted string listing all errors and warnings.
        """
        lines = ["Validation Report Summary:"]
        lines.append(f"Status: {'PASSED' if self.is_valid else 'FAILED'}")
        lines.append(f"Errors: {len(self.errors)}")
        lines.append(f"Warnings: {len(self.warnings)}")

        if self.errors:
            lines.append("\nErrors:")
            for err in self.errors:
                lines.append(f"❌ {err}")

        if self.warnings:
            lines.append("\nWarnings:")
            for warn in self.warnings:
                lines.append(f"⚠️ {warn}")

        return "\n".join(lines)
