"""Synthetic workbook safety tests; no genuine source values are embedded."""

from openpyxl import load_workbook

from agriintel.document_preview import CandidateRecord, ExtractionPreview, QualityIssue
from agriintel.fpo_candidate_export import write_candidate_workbook


def test_candidate_workbook_is_review_only_and_formula_safe(tmp_path):
    candidate = CandidateRecord(
        candidate_id="candidate-1", original_organization_name="=Synthetic Group", normalized_organization_name="=Synthetic Group",
        district="Synthetic District", original_registration_date="ambiguous", normalized_registration_date=None,
        source_id="synthetic_source", source_title="SYNTHETIC register", evidence_page="1", evidence_row="2",
        raw_values={"fpo_name": "=Synthetic Group", "district": "Synthetic District", "registration_date": "ambiguous"},
        extraction_warnings=[], unresolved_values=["Date unresolved"],
        quality_issues=[QualityIssue(field="registration_date", code="unresolved_date", message="Synthetic unresolved date")],
        potential_duplicate_indicators=[], comparison_assessment="Insufficient comparison evidence", comparisons=[])
    preview = ExtractionPreview(source_id="synthetic_source", source_title="SYNTHETIC register", filename="SYNTHETIC.csv",
        format="CSV", candidate_count=1, candidates=[candidate], limitations=["Synthetic only"])
    path = write_candidate_workbook(preview, tmp_path / "SYNTHETIC-review.xlsx")
    workbook = load_workbook(path, read_only=True, data_only=False)
    try:
        assert workbook.sheetnames == ["Candidate Summary", "Extracted Candidates", "Existing Record Matches",
            "Additional Candidate Rows", "Reconciliation Issues", "Data Quality Issues", "Source Provenance", "Human Review Checklist"]
        assert workbook["Candidate Summary"]["B14"].value == 0
        assert workbook["Candidate Summary"]["B15"].value == 0
        assert workbook["Extracted Candidates"]["F2"].value == "'=Synthetic Group"
        assert workbook["Data Quality Issues"]["F2"].value == "ambiguous"
    finally:
        workbook.close()
