from fastapi import APIRouter

from app.api.v1 import auth, patients, providers, cases, documents, equipment, policies, rag, workflows, reviews, audit, health, extraction, assessment, organizations, users, reports

router = APIRouter()
router.include_router(auth.router)
router.include_router(patients.router)
router.include_router(providers.router)
router.include_router(cases.router)
router.include_router(documents.router)
router.include_router(equipment.router)
router.include_router(policies.router)
router.include_router(rag.router)
router.include_router(workflows.router)
router.include_router(reviews.router)
router.include_router(audit.router)
router.include_router(health.router)
router.include_router(extraction.router)
router.include_router(assessment.router)
router.include_router(organizations.router)
router.include_router(users.router)
router.include_router(reports.router)
