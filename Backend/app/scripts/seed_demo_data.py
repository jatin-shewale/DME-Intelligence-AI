import argparse
import hashlib
import json
import os
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def read_json(relative_path: str) -> list[dict]:
    with (DATA_DIR / relative_path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed synthetic DME development data.")
    parser.add_argument(
        "--local",
        action="store_true",
        help="Use the local SQLite database regardless of DATABASE_URL in .env.",
    )
    args = parser.parse_args()
    if args.local:
        os.environ["DATABASE_URL"] = "sqlite:///./dme.db"

    from sqlalchemy.exc import OperationalError

    from app.core.config import get_settings
    from app.core.db import Base, SessionLocal, engine
    from app.core.security import hash_password
    from app.integrations.storage.local import LocalStorage
    from app.models.core_models import Organization, Patient, Provider, User
    from app.models.operations_models import DMECase, Document, DocumentProcessingJob, Equipment
    from app.models.policy_models import Payer, PolicyDocument

    settings = get_settings()
    if settings.app_env == "development" and settings.database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    storage = LocalStorage()
    try:
        organization = db.query(Organization).filter_by(slug="demo-dme").first()
    except OperationalError as exc:
        db.close()
        raise SystemExit(
            "Could not connect to the configured database. For local setup, run "
            "`python -m app.scripts.seed_demo_data --local`, or set "
            "DATABASE_URL=sqlite:///./dme.db in Backend\\.env. "
            "For PostgreSQL, start the database and run `alembic upgrade head` first."
        ) from exc
    if organization is None:
        organization = Organization(name="Demo DME Synthetic Organization", slug="demo-dme")
        db.add(organization)
        db.flush()

    admin = db.query(User).filter_by(organization_id=organization.id, email="admin@example.test").first()
    if admin is None:
        admin = User(
            organization_id=organization.id,
            email="admin@example.test",
            password_hash=hash_password("DemoPassword123!"),
            full_name="Demo Administrator",
            role="administrator",
        )
        db.add(admin)
        db.flush()

    patients: list[Patient] = []
    for item in read_json("synthetic/patients.json"):
        patient = db.query(Patient).filter_by(organization_id=organization.id, member_id=item["member_id"]).first()
        if patient is None:
            patient = Patient(
                organization_id=organization.id,
                first_name=item["first_name"],
                middle_name=item.get("middle_name"),
                last_name=item["last_name"],
                date_of_birth=item["date_of_birth"],
                address=item["address"],
                phone=item["phone"],
                member_id=item["member_id"],
            )
            db.add(patient)
            db.flush()
        patients.append(patient)

    providers: list[Provider] = []
    for item in read_json("synthetic/providers.json"):
        provider = db.query(Provider).filter_by(organization_id=organization.id, npi=item["npi"]).first()
        if provider is None:
            provider = Provider(
                organization_id=organization.id,
                name=item["name"],
                npi=item["npi"],
                organization_name=item["organization_name"],
                address=item["address"],
                specialty=item["specialty"],
            )
            db.add(provider)
            db.flush()
        providers.append(provider)

    for item in read_json("synthetic/equipment_catalog.json"):
        if db.query(Equipment).filter_by(
            organization_id=organization.id,
            name=item["name"],
            hcpcs_code=item["hcpcs_code"],
        ).first() is None:
            db.add(Equipment(
                organization_id=organization.id,
                name=item["name"],
                category=item["category"],
                hcpcs_code=item["hcpcs_code"],
                catalog_version="synthetic-v1",
                metadata_json={"aliases": item["aliases"], "synthetic": True},
            ))

    case_list = read_json("synthetic/dme_cases.json")
    cases: list[DMECase] = []
    for index, item in enumerate(case_list):
        case = db.query(DMECase).filter_by(organization_id=organization.id, case_number=item["case_number"]).first()
        if case is None:
            case = DMECase(
                organization_id=organization.id,
                patient_id=patients[index % len(patients)].id,
                provider_id=providers[index % len(providers)].id,
                case_number=item["case_number"],
                status=item["status"],
                data={
                    "equipment": item["equipment"],
                    "scenario": item["scenario"],
                    "synthetic": True,
                },
            )
            db.add(case)
            db.flush()
        cases.append(case)

    for item in read_json("synthetic/documents_manifest.json"):
        if db.query(Document).filter_by(organization_id=organization.id, filename=item["filename"]).first() is not None:
            continue
        text = (
            f"SYNTHETIC TEST DOCUMENT\n"
            f"Document ID: {item['document_id']}\n"
            f"Document Type: {item['document_type']}\n"
            f"Fictional patient data only.\n"
            f"Prescriber order, diagnosis, or clinical evidence may appear according to this mock fixture.\n"
        ).encode("utf-8")
        key = storage.save(organization.id, item["filename"], text)
        document = Document(
            organization_id=organization.id,
            case_id=cases[item["case_index"]].id,
            filename=item["filename"],
            mime_type="text/plain",
            size_bytes=len(text),
            sha256=hashlib.sha256(text).hexdigest(),
            storage_key=key,
            status="uploaded",
            classification={
                "document_type": item["document_type"],
                "confidence": 0.85,
                "review_required": False,
                "synthetic": True,
            },
        )
        db.add(document)
        db.flush()
        db.add(DocumentProcessingJob(
            organization_id=organization.id,
            document_id=document.id,
            status="queued",
        ))

    payer_plans = read_json("synthetic/payer_plans.json")
    for item in payer_plans:
        payer = db.query(Payer).filter_by(name=item["payer"]).first()
        if payer is None:
            payer = Payer(name=item["payer"], payer_type=item["payer_type"])
            db.add(payer)
            db.flush()

    fixture_files = [
        ("policy_fixtures/medicare/sleep_apnea.txt", "Synthetic Medicare", "sleep_apnea"),
        ("policy_fixtures/medicaid/state_xx_dme.txt", "Synthetic State Medicaid", "dme"),
        ("policy_fixtures/commercial/example_health_dme.txt", "Example Commercial Health", "dme"),
    ]
    for relative_path, payer_name, category in fixture_files:
        content = (DATA_DIR / relative_path).read_text(encoding="utf-8")
        checksum = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if db.query(PolicyDocument).filter_by(organization_id=organization.id, content_checksum=checksum).first() is not None:
            continue
        payer = db.query(Payer).filter_by(name=payer_name).first()
        db.add(PolicyDocument(
            organization_id=organization.id,
            payer_id=payer.id if payer else None,
            title=f"Mock {payer_name} Policy",
            version="synthetic-2026.01",
            status="draft",
            source_url="https://example.test/synthetic-policy",
            effective_date="2026-01-01",
            jurisdiction="Development fixture",
            equipment_category=category,
            hcpcs_codes=["E0601", "E0250", "E0431"],
            content=content,
            synthetic_marked=True,
            content_checksum=checksum,
            provenance={
                "synthetic": True,
                "source": "local_mock_fixture",
                "not_official": True,
                "notice": "SYNTHETIC_DEVELOPMENT_FIXTURE_NOT_OFFICIAL_POLICY",
            },
        ))

    db.commit()
    db.close()
    print(
        "Seeded 25 synthetic patients, 10 synthetic providers, 30 synthetic cases, "
        "50 synthetic documents, equipment catalog, payer plans, and mock policy fixtures."
    )


if __name__ == "__main__":
    main()
