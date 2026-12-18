from rank_bm25 import BM25Okapi
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.config import get_settings
from app.core.tenant import current_context
from app.models.policy_models import PolicyDocument

router = APIRouter(prefix="/api/v1/rag", tags=["rag"])


@router.post("/search")
def rag_search(query: str, payer: str | None = None, equipment: str | None = None, db: Session = Depends(get_db), context=Depends(current_context)):
    _, organization_id = context
    settings = get_settings()
    policies = db.query(PolicyDocument).filter_by(organization_id=organization_id)
    if settings.app_env == "development":
        policies = policies.filter(
            PolicyDocument.status.in_(["draft", "verified", "published"])
        )
    else:
        policies = policies.filter(
            PolicyDocument.status.in_(["verified", "published"]),
            PolicyDocument.synthetic_marked.is_(False),
        )
    items = policies.all()
    if not items:
        return {"results": [], "status": "insufficient_policy_evidence"}
    corpus = [item.content.lower().split() for item in items]
    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(query.lower().split())
    ranked = sorted(zip(items, scores), key=lambda pair: pair[1], reverse=True)
    results = [
        {
            "policy_id": item.id,
            "policy_title": item.title,
            "policy_version": item.version,
            "source_url": item.source_url,
            "effective_date": item.effective_date,
            "source_document_id": item.id,
            "retrieval_score": round(float(score), 6),
            "retrieved_chunk": item.content[:500],
            "synthetic": item.synthetic_marked,
            "synthetic_notice": (
                "SYNTHETIC_DEVELOPMENT_FIXTURE_NOT_OFFICIAL_POLICY"
                if item.synthetic_marked else None
            ),
        }
        for item, score in ranked[:10]
        if score > 0
    ]
    return {"results": results, "status": "ok" if results else "insufficient_policy_evidence"}
