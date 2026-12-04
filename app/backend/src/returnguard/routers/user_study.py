"""Public: the user study (app/user_study/README.md).

Anyone with the link may take part, without an account. Each answer compares two
systems' write-ups for one benchmark case, records which system was shown as A, and
is anonymous: the participant id is a random UUID the browser keeps. The results are
public aggregates, plus comments with contact details masked.
"""

import math
import statistics
import uuid
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from itertools import combinations
from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from returnguard.auth import DbSession
from returnguard.config import get_settings
from returnguard.models import StudyChoice, StudySystem, StudyTrust, UserStudyVote
from returnguard.pipeline.privacy import mask_contact_details
from returnguard.ratelimit import rate_limit

log = structlog.get_logger(__name__)

router = APIRouter(prefix="/api/user-study", tags=["user-study"])

SYSTEM_LABELS = {
    StudySystem.QWEN: "Pipeline · Qwen 3.8 27B",
    StudySystem.GPT_OSS: "Pipeline · gpt-oss-120b (text), Qwen (photos)",
    StudySystem.SINGLE: "Single prompt · Qwen 3.8 27B",
}

CaseId = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")]


class VoteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    participant_id: uuid.UUID
    case_id: CaseId
    system_a: StudySystem
    system_b: StudySystem
    better: StudyChoice
    trust: StudyTrust
    comment: str | None = Field(None, max_length=1000)
    elapsed_ms: int | None = Field(None, ge=0, le=3_600_000)

    @model_validator(mode="after")
    def _two_different_systems(self) -> "VoteIn":
        if self.system_a == self.system_b:
            raise ValueError("system_a and system_b must differ")
        return self


@router.post(
    "/votes",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(rate_limit(get_settings().user_study_rate_limit, "user_study"))],
)
async def submit_vote(vote: VoteIn, db: DbSession) -> Response:
    """Record one comparison. Sending the same participant and case again replaces
    the earlier answer, so a retried request never counts twice."""
    comment = mask_contact_details(vote.comment.strip()) if vote.comment else ""
    values = {
        "participant_id": vote.participant_id,
        "case_id": vote.case_id,
        "system_a": vote.system_a,
        "system_b": vote.system_b,
        "better": vote.better,
        "trust": vote.trust,
        "comment": comment or None,
        "elapsed_ms": vote.elapsed_ms,
    }
    stmt = insert(UserStudyVote).values(**values)
    stmt = stmt.on_conflict_do_update(
        index_elements=[UserStudyVote.participant_id, UserStudyVote.case_id],
        set_={k: stmt.excluded[k] for k in values if k not in ("participant_id", "case_id")},
    )
    await db.execute(stmt)
    await db.commit()
    log.info("user_study.vote", case_id=vote.case_id, better=vote.better.value)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Results ------------------------------------------------------------------------


class SystemStats(BaseModel):
    system: StudySystem
    label: str
    comparisons: int
    wins: int
    losses: int
    ties: int
    both_bad: int
    # Share of decisive answers (a win or a loss) this system won; null with none.
    win_rate: float | None
    win_rate_ci95: list[float] | None
    trusted: int
    distrusted: int
    trust_rate: float | None


class PairStats(BaseModel):
    """Head to head: `x` and `y` in a fixed order (StudySystem order)."""

    x: StudySystem
    y: StudySystem
    comparisons: int
    x_better: int
    y_better: int
    ties: int
    both_bad: int
    # Two-sided exact sign test on the decisive answers (ties left out).
    better_p: float | None
    x_trusted: int
    y_trusted: int
    trust_ties: int
    neither_trusted: int
    trust_p: float | None


class CaseStats(BaseModel):
    case_id: str
    comparisons: int
    wins: dict[StudySystem, int]
    appearances: dict[StudySystem, int]
    both_bad: int


class CommentOut(BaseModel):
    case_id: str
    comment: str
    # The system judged better, or "tie" / "both_bad".
    verdict: str
    created_at: datetime


class StudySummary(BaseModel):
    votes: int
    participants: int
    median_seconds_per_comparison: float | None
    systems: list[SystemStats]
    pairs: list[PairStats]
    cases: list[CaseStats]
    comments: list[CommentOut]


class ResultsOut(StudySummary):
    """Human answers at the top level; the simulated pilot kept apart, never mixed in."""

    simulated: StudySummary | None = None


def sign_test(a: int, b: int) -> float | None:
    """Two-sided exact binomial test of a vs b at p = 0.5; None with no data."""
    n = a + b
    if n == 0:
        return None
    k = min(a, b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / float(2**n)
    return round(min(1.0, 2 * tail), 4)


def wilson(x: int, n: int, z: float = 1.96) -> list[float] | None:
    if n == 0:
        return None
    p = x / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3)]


@dataclass
class _CaseTally:
    comparisons: int = 0
    both_bad: int = 0
    wins: Counter[StudySystem] = field(default_factory=Counter)
    appearances: Counter[StudySystem] = field(default_factory=Counter)


def _winner(v: UserStudyVote, choice: str) -> StudySystem | None:
    return v.system_a if choice == "a" else v.system_b if choice == "b" else None


def summarise(votes: list[UserStudyVote]) -> StudySummary:
    order = list(StudySystem)
    stats = {s: Counter[str]() for s in order}
    pairs: dict[tuple[StudySystem, StudySystem], Counter[str]] = {
        pair: Counter() for pair in combinations(order, 2)
    }
    cases: dict[str, _CaseTally] = defaultdict(_CaseTally)
    comments: list[CommentOut] = []
    for v in votes:
        shown = (v.system_a, v.system_b)
        better, trusted = _winner(v, v.better.value), _winner(v, v.trust.value)
        for s in shown:
            stats[s]["comparisons"] += 1
            if better is None:
                stats[s]["ties" if v.better == StudyChoice.TIE else "both_bad"] += 1
            else:
                stats[s]["wins" if better == s else "losses"] += 1
            if trusted is not None:
                stats[s]["trusted" if trusted == s else "distrusted"] += 1
        x, y = sorted(shown, key=order.index)
        pair = pairs[(x, y)]
        pair["comparisons"] += 1
        pair[
            "x_better"
            if better == x
            else "y_better"
            if better == y
            else ("ties" if v.better == StudyChoice.TIE else "both_bad")
        ] += 1
        pair[
            "x_trusted"
            if trusted == x
            else "y_trusted"
            if trusted == y
            else ("trust_ties" if v.trust == StudyTrust.TIE else "neither_trusted")
        ] += 1
        case = cases[v.case_id]
        case.comparisons += 1
        case.appearances.update(shown)
        if better is not None:
            case.wins[better] += 1
        elif v.better == StudyChoice.BOTH_BAD:
            case.both_bad += 1
        if v.comment:
            verdict = better.value if better else v.better.value
            comments.append(
                CommentOut(
                    case_id=v.case_id, comment=v.comment, verdict=verdict, created_at=v.created_at
                )
            )

    systems = []
    for s in order:
        c = stats[s]
        decisive, trust_n = c["wins"] + c["losses"], c["trusted"] + c["distrusted"]
        systems.append(
            SystemStats(
                system=s,
                label=SYSTEM_LABELS[s],
                comparisons=c["comparisons"],
                wins=c["wins"],
                losses=c["losses"],
                ties=c["ties"],
                both_bad=c["both_bad"],
                win_rate=round(c["wins"] / decisive, 3) if decisive else None,
                win_rate_ci95=wilson(c["wins"], decisive),
                trusted=c["trusted"],
                distrusted=c["distrusted"],
                trust_rate=round(c["trusted"] / trust_n, 3) if trust_n else None,
            )
        )
    elapsed = [v.elapsed_ms for v in votes if v.elapsed_ms is not None]
    return StudySummary(
        votes=len(votes),
        participants=len({v.participant_id for v in votes}),
        median_seconds_per_comparison=round(statistics.median(elapsed) / 1000, 1)
        if elapsed
        else None,
        systems=systems,
        pairs=[
            PairStats(
                x=x,
                y=y,
                comparisons=p["comparisons"],
                x_better=p["x_better"],
                y_better=p["y_better"],
                ties=p["ties"],
                both_bad=p["both_bad"],
                better_p=sign_test(p["x_better"], p["y_better"]),
                x_trusted=p["x_trusted"],
                y_trusted=p["y_trusted"],
                trust_ties=p["trust_ties"],
                neither_trusted=p["neither_trusted"],
                trust_p=sign_test(p["x_trusted"], p["y_trusted"]),
            )
            for (x, y), p in pairs.items()
        ],
        cases=[
            CaseStats(
                case_id=key,
                comparisons=c.comparisons,
                wins=dict(c.wins),
                appearances=dict(c.appearances),
                both_bad=c.both_bad,
            )
            for key, c in sorted(cases.items())
        ],
        comments=sorted(comments, key=lambda c: c.created_at, reverse=True),
    )


@router.get("/results", response_model=ResultsOut)
async def results(db: DbSession) -> ResultsOut:
    """Aggregate results, public and live. Small by design (one row per answer), so
    they're computed per request."""
    votes = list(await db.scalars(select(UserStudyVote).order_by(UserStudyVote.id)))
    human = summarise([v for v in votes if not v.simulated])
    simulated = [v for v in votes if v.simulated]
    return ResultsOut(**human.model_dump(), simulated=summarise(simulated) if simulated else None)
