"""
Analytics Router — READ-ONLY Institutional Dashboards
=====================================================
Strict Rules:
  - No INSERT, UPDATE, DELETE
  - No Domain mutation
  - No DecisionEngine invocation
  - Pure SELECT queries only
  - Separate /analytics/* namespace
"""
from fastapi import APIRouter, Depends
from typing import Annotated, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import os

router = APIRouter(prefix="/analytics", tags=["analytics"])


# ============================================================
# Response Models (Read-Only DTOs)
# ============================================================

class GovernanceHealthResponse(BaseModel):
    system_state: str
    total_users: int
    active_decisors: int
    decisions_by_level: Dict[str, int]
    decisions_by_status: Dict[str, int]
    waiting_decisions_count: int
    l3_decisions_per_decisor: List[Dict[str, Any]]

class DecisionLifecycleResponse(BaseModel):
    status_distribution: Dict[str, int]
    total_decisions: int
    total_versions: int
    decisions_with_multiple_versions: int
    version_counts: List[Dict[str, Any]]
    recent_decisions: List[Dict[str, Any]]

class IntelligenceMemoryResponse(BaseModel):
    total_ai_interactions: int
    interactions_per_model: Dict[str, int]
    cr_timeline: List[Dict[str, Any]]
    recent_interactions: List[Dict[str, Any]]

class RiskConflictResponse(BaseModel):
    total_contracts: int
    avg_cr: float
    cr_distribution: List[Dict[str, Any]]
    high_risk_decisions: List[Dict[str, Any]]
    decisions_by_level_and_status: List[Dict[str, Any]]


# ============================================================
# Dependency: Get raw DB session (SELECT-only)
# ============================================================

def _get_analytics_session():
    """Returns a read-only session factory for analytics queries"""
    env = os.environ.get("AEGIS_ENV", "prod").lower()
    if env == "dev":
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
        engine = create_engine(db_url, pool_size=3, max_overflow=5)
        Session = sessionmaker(bind=engine)
        return Session()
    return None


# ============================================================
# 1. GOVERNANCE HEALTH DASHBOARD
# ============================================================

@router.get("/governance", response_model=GovernanceHealthResponse)
def governance_health():
    """Reveal whether the organization is governable. Pure SELECT."""
    session = _get_analytics_session()
    if not session:
        return GovernanceHealthResponse(
            system_state="UNKNOWN", total_users=0, active_decisors=0,
            decisions_by_level={}, decisions_by_status={},
            waiting_decisions_count=0, l3_decisions_per_decisor=[]
        )
    
    try:
        from sqlalchemy import text
        
        # Current system state (latest user statuses)
        active = session.execute(text("""
            SELECT COUNT(DISTINCT id) FROM users u1
            WHERE surrogate_id = (SELECT MAX(surrogate_id) FROM users u2 WHERE u2.id = u1.id)
            AND status = 'ACTIVE'
        """)).scalar() or 0
        
        total_users = session.execute(text("""
            SELECT COUNT(DISTINCT id) FROM users
        """)).scalar() or 0
        
        system_state = "NORMAL" if active > 0 else "SAFE_MODE"
        
        # Decisions by level (latest version per decision)
        levels = session.execute(text("""
            SELECT level, COUNT(*) FROM (
                SELECT DISTINCT ON (id) id, level FROM decisions ORDER BY id, surrogate_id DESC
            ) latest GROUP BY level
        """)).fetchall()
        decisions_by_level = {str(r[0]): r[1] for r in levels}
        
        # Decisions by status (latest version)
        statuses = session.execute(text("""
            SELECT status, COUNT(*) FROM (
                SELECT DISTINCT ON (id) id, status FROM decisions ORDER BY id, surrogate_id DESC
            ) latest GROUP BY status
        """)).fetchall()
        decisions_by_status = {str(r[0]): r[1] for r in statuses}
        
        # WAITING decisions
        waiting = decisions_by_status.get("WAITING", 0)
        
        # L3 decisions per decisor
        l3_per_decisor = session.execute(text("""
            SELECT decisor_id, COUNT(*) as count FROM (
                SELECT DISTINCT ON (id) id, decisor_id, level FROM decisions ORDER BY id, surrogate_id DESC
            ) latest WHERE level = 'L3' GROUP BY decisor_id ORDER BY count DESC
        """)).fetchall()
        l3_list = [{"decisor_id": str(r[0]), "count": r[1]} for r in l3_per_decisor]
        
        return GovernanceHealthResponse(
            system_state=system_state,
            total_users=total_users,
            active_decisors=active,
            decisions_by_level=decisions_by_level,
            decisions_by_status=decisions_by_status,
            waiting_decisions_count=waiting,
            l3_decisions_per_decisor=l3_list
        )
    finally:
        session.close()


# ============================================================
# 2. DECISION LIFECYCLE DASHBOARD
# ============================================================

@router.get("/lifecycle", response_model=DecisionLifecycleResponse)
def decision_lifecycle():
    """Reveal how decisions evolve over time. Pure SELECT."""
    session = _get_analytics_session()
    if not session:
        return DecisionLifecycleResponse(
            status_distribution={}, total_decisions=0, total_versions=0,
            decisions_with_multiple_versions=0, version_counts=[], recent_decisions=[]
        )
    
    try:
        from sqlalchemy import text
        
        # Status distribution (latest version per decision)
        statuses = session.execute(text("""
            SELECT status, COUNT(*) FROM (
                SELECT DISTINCT ON (id) id, status FROM decisions ORDER BY id, surrogate_id DESC
            ) latest GROUP BY status
        """)).fetchall()
        status_dist = {str(r[0]): r[1] for r in statuses}
        
        total_decisions = session.execute(text("SELECT COUNT(DISTINCT id) FROM decisions")).scalar() or 0
        total_versions = session.execute(text("SELECT COUNT(*) FROM decisions")).scalar() or 0
        
        # Decisions with multiple versions (re-evaluations)
        multi = session.execute(text("""
            SELECT COUNT(*) FROM (
                SELECT id, COUNT(*) as versions FROM decisions GROUP BY id HAVING COUNT(*) > 1
            ) multi_versions
        """)).scalar() or 0
        
        # Version counts per decision (top 20)
        versions = session.execute(text("""
            SELECT id, COUNT(*) as versions, MIN(created_at) as first_seen, MAX(created_at) as last_seen
            FROM decisions GROUP BY id ORDER BY versions DESC LIMIT 20
        """)).fetchall()
        version_list = [
            {"decision_id": str(r[0]), "versions": r[1],
             "first_seen": r[2].isoformat() if r[2] else None,
             "last_seen": r[3].isoformat() if r[3] else None}
            for r in versions
        ]
        
        # Recent decisions (latest 20)
        recent = session.execute(text("""
            SELECT DISTINCT ON (id) id, title, level, status, created_at
            FROM decisions ORDER BY id, surrogate_id DESC
        """)).fetchall()
        recent_sorted = sorted(recent, key=lambda r: r[4] if r[4] else datetime.min, reverse=True)[:20]
        recent_list = [
            {"id": str(r[0]), "title": r[1], "level": str(r[2]),
             "status": str(r[3]), "created_at": r[4].isoformat() if r[4] else None}
            for r in recent_sorted
        ]
        
        return DecisionLifecycleResponse(
            status_distribution=status_dist,
            total_decisions=total_decisions,
            total_versions=total_versions,
            decisions_with_multiple_versions=multi,
            version_counts=version_list,
            recent_decisions=recent_list
        )
    finally:
        session.close()


# ============================================================
# 3. INTELLIGENCE & INSTITUTIONAL MEMORY DASHBOARD
# ============================================================

@router.get("/intelligence", response_model=IntelligenceMemoryResponse)
def intelligence_memory():
    """Reveal AI influence without authority. Pure SELECT on ai_interaction_logs."""
    session = _get_analytics_session()
    if not session:
        return IntelligenceMemoryResponse(
            total_ai_interactions=0, interactions_per_model={},
            cr_timeline=[], recent_interactions=[]
        )
    
    try:
        from sqlalchemy import text
        
        total = session.execute(text("SELECT COUNT(*) FROM ai_interaction_logs")).scalar() or 0
        
        # Interactions per model
        model_counts = session.execute(text("""
            SELECT model_id, COUNT(*) FROM ai_interaction_logs GROUP BY model_id ORDER BY COUNT(*) DESC
        """)).fetchall()
        per_model = {str(r[0]): r[1] for r in model_counts}
        
        # CR Timeline from decision_contracts
        cr_data = session.execute(text("""
            SELECT decision_id, cr_accepted, created_at
            FROM decision_contracts ORDER BY created_at ASC LIMIT 200
        """)).fetchall()
        cr_timeline = [
            {"decision_id": str(r[0]), "cr": r[1], "timestamp": r[2].isoformat() if r[2] else None}
            for r in cr_data
        ]
        
        # Recent AI interactions
        recent = session.execute(text("""
            SELECT model_id, capability_id, prompt_ref, input_hash, output_hash, created_at
            FROM ai_interaction_logs ORDER BY created_at DESC LIMIT 50
        """)).fetchall()
        recent_list = [
            {"model": r[0], "capability": r[1], "prompt_ref": r[2],
             "input_hash": r[3][:12] + "...", "output_hash": r[4][:12] + "...",
             "timestamp": r[5].isoformat() if r[5] else None}
            for r in recent
        ]
        
        return IntelligenceMemoryResponse(
            total_ai_interactions=total,
            interactions_per_model=per_model,
            cr_timeline=cr_timeline,
            recent_interactions=recent_list
        )
    finally:
        session.close()


# ============================================================
# 4. RISK, CONFLICT & EXPOSURE DASHBOARD
# ============================================================

@router.get("/risk", response_model=RiskConflictResponse)
def risk_conflict():
    """Reveal structural tension and accumulated risk. Pure SELECT."""
    session = _get_analytics_session()
    if not session:
        return RiskConflictResponse(
            total_contracts=0, avg_cr=0.0, cr_distribution=[],
            high_risk_decisions=[], decisions_by_level_and_status=[]
        )
    
    try:
        from sqlalchemy import text
        
        total_contracts = session.execute(text("SELECT COUNT(*) FROM decision_contracts")).scalar() or 0
        avg_cr = session.execute(text("SELECT COALESCE(AVG(cr_accepted), 0) FROM decision_contracts")).scalar() or 0.0
        
        # CR distribution buckets
        cr_dist = session.execute(text("""
            SELECT 
                CASE 
                    WHEN cr_accepted >= 80 THEN 'HIGH (80-100)'
                    WHEN cr_accepted >= 60 THEN 'MEDIUM (60-79)'
                    WHEN cr_accepted >= 40 THEN 'LOW (40-59)'
                    ELSE 'CRITICAL (<40)'
                END as bucket,
                COUNT(*)
            FROM decision_contracts GROUP BY bucket ORDER BY bucket
        """)).fetchall()
        cr_distribution = [{"bucket": r[0], "count": r[1]} for r in cr_dist]
        
        # High-risk decisions (low CR + high level)
        high_risk = session.execute(text("""
            SELECT dc.decision_id, d.level, dc.cr_accepted, dc.created_at
            FROM decision_contracts dc
            JOIN (
                SELECT DISTINCT ON (id) id, level FROM decisions ORDER BY id, surrogate_id DESC
            ) d ON d.id = dc.decision_id
            WHERE dc.cr_accepted < 70
            ORDER BY dc.cr_accepted ASC LIMIT 20
        """)).fetchall()
        high_risk_list = [
            {"decision_id": str(r[0]), "level": str(r[1]), "cr": r[2],
             "timestamp": r[3].isoformat() if r[3] else None}
            for r in high_risk
        ]
        
        # Decisions grouped by level and status
        level_status = session.execute(text("""
            SELECT level, status, COUNT(*) FROM (
                SELECT DISTINCT ON (id) id, level, status FROM decisions ORDER BY id, surrogate_id DESC
            ) latest GROUP BY level, status ORDER BY level, status
        """)).fetchall()
        ls_list = [{"level": str(r[0]), "status": str(r[1]), "count": r[2]} for r in level_status]
        
        return RiskConflictResponse(
            total_contracts=total_contracts,
            avg_cr=round(float(avg_cr), 2),
            cr_distribution=cr_distribution,
            high_risk_decisions=high_risk_list,
            decisions_by_level_and_status=ls_list
        )
    finally:
        session.close()
