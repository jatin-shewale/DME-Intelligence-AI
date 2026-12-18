from app.agents.document_classifier.agent import DocumentClassificationAgent
from app.agents.equipment_identification.agent import EquipmentIdentificationAgent
from app.agents.patient_extraction.agent import PatientExtractionAgent
from app.agents.provider_extraction.agent import ProviderExtractionAgent, valid_npi


def test_deterministic_classification():
    result = DocumentClassificationAgent().execute({"text": "Letter of Medical Necessity for CPAP"})
    assert result.output["document_type"] == "Letter of Medical Necessity"


def test_patient_extraction():
    result = PatientExtractionAgent().execute({"text": "DOB: 1988-04-12 Member ID: SYNTH-123"})
    assert "date_of_birth" in result.output["fields"]
    assert "member_id" in result.output["fields"]


def test_npi_format():
    assert not valid_npi("123")


def test_equipment_identification():
    result = EquipmentIdentificationAgent().execute({"text": "Prescribe continuous positive airway pressure CPAP"})
    assert result.output["candidates"][0]["hcpcs_code"] == "E0601"
