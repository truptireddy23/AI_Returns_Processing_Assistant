"""The user study API (app/user_study): anonymous answers in, public aggregates out."""

import uuid
from typing import Any

import httpx
import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from returnguard.models import UserStudyVote
from returnguard.routers.user_study import sign_test


def vote(**overrides: Any) -> dict[str, Any]:
    return {
        "participant_id": str(uuid.uuid4()),
        "case_id": "nad-material",
        "system_a": "qwen",
        "system_b": "single",
        "better": "b",
        "trust": "b",
        "comment": None,
        "elapsed_ms": 42_000,
        **overrides,
    }


def test_sign_test_matches_the_exact_binomial() -> None:
    assert sign_test(0, 0) is None
    assert sign_test(3, 3) == 1.0
    assert sign_test(0, 5) == 0.0625  # 2 * (1/2)^5
    assert sign_test(7, 25) == sign_test(25, 7) == 0.0021  # the earlier study's 25 : 7


@pytest.mark.db
async def test_a_vote_is_stored_with_the_order_shown(
    db_client: httpx.AsyncClient, db_session: AsyncSession
) -> None:
    body = vote()
    res = await db_client.post("/api/user-study/votes", json=body)
    assert res.status_code == 204, res.text
    row = await db_session.scalar(select(UserStudyVote))
    assert row is not None
    assert (row.system_a, row.system_b, row.better, row.trust) == ("qwen", "single", "b", "b")
    assert str(row.participant_id) == body["participant_id"]


@pytest.mark.db
async def test_sending_the_same_case_again_replaces_the_answer(
    db_client: httpx.AsyncClient, db_session: AsyncSession
) -> None:
    body = vote()
    await db_client.post("/api/user-study/votes", json=body)
    res = await db_client.post("/api/user-study/votes", json={**body, "better": "a"})
    assert res.status_code == 204
    assert await db_session.scalar(select(func.count()).select_from(UserStudyVote)) == 1
    row = await db_session.scalar(select(UserStudyVote))
    assert row is not None and row.better == "a"


@pytest.mark.db
@pytest.mark.parametrize(
    "overrides",
    [
        {"system_b": "qwen"},  # the same system twice
        {"system_a": "gpt-5"},  # not a studied system
        {"better": "c"},
        {"trust": "both_bad"},  # trust has "neither", not "both_bad"
        {"case_id": "../etc/passwd"},
        {"comment": "x" * 1001},
        {"elapsed_ms": -1},
        {"participant_id": "not-a-uuid"},
        {"email": "someone@example.com"},  # nothing identifying is accepted
    ],
)
async def test_invalid_votes_are_refused(
    db_client: httpx.AsyncClient, overrides: dict[str, Any]
) -> None:
    res = await db_client.post("/api/user-study/votes", json=vote(**overrides))
    assert res.status_code == 422


@pytest.mark.db
async def test_comments_have_contact_details_masked(
    db_client: httpx.AsyncClient, db_session: AsyncSession
) -> None:
    await db_client.post(
        "/api/user-study/votes",
        json=vote(comment="  B was clearer. Mail me at sam@example.com, she said.  "),
    )
    row = await db_session.scalar(select(UserStudyVote))
    assert row is not None
    # Contact details go; ordinary words, gendered or not, stay readable.
    assert row.comment == "B was clearer. Mail me at [email], she said."


@pytest.mark.db
async def test_results_aggregate_wins_ties_trust_and_comments(
    db_client: httpx.AsyncClient,
) -> None:
    answers = [
        # qwen vs single: single better twice, a tie once
        vote(system_a="qwen", system_b="single", better="b", trust="b", comment="B is careful"),
        vote(system_a="single", system_b="qwen", better="a", trust="neither"),
        vote(system_a="qwen", system_b="single", better="tie", trust="tie"),
        # gpt_oss vs qwen: gpt_oss better; both bad once
        vote(case_id="cm-clear-chinos", system_a="gpt_oss", system_b="qwen", better="a", trust="a"),
        vote(
            case_id="cm-clear-chinos",
            system_a="qwen",
            system_b="gpt_oss",
            better="both_bad",
            trust="neither",
        ),
    ]
    for a in answers:
        assert (await db_client.post("/api/user-study/votes", json=a)).status_code == 204

    res = await db_client.get("/api/user-study/results")
    assert res.status_code == 200
    r = res.json()
    assert r["votes"] == 5 and r["participants"] == 5
    assert r["median_seconds_per_comparison"] == 42.0

    systems = {s["system"]: s for s in r["systems"]}
    assert (systems["single"]["wins"], systems["single"]["losses"], systems["single"]["ties"]) == (
        2,
        0,
        1,
    )
    assert systems["single"]["win_rate"] == 1.0
    assert systems["qwen"]["comparisons"] == 5
    assert (systems["qwen"]["wins"], systems["qwen"]["losses"]) == (0, 3)
    assert systems["qwen"]["both_bad"] == 1
    assert systems["gpt_oss"]["win_rate"] == 1.0
    assert systems["qwen"]["trusted"] == 0 and systems["qwen"]["distrusted"] == 2

    pairs = {(p["x"], p["y"]): p for p in r["pairs"]}
    qs = pairs[("qwen", "single")]
    assert (qs["x_better"], qs["y_better"], qs["ties"], qs["comparisons"]) == (0, 2, 1, 3)
    assert qs["better_p"] == 0.5
    qg = pairs[("qwen", "gpt_oss")]
    assert (qg["x_better"], qg["y_better"], qg["both_bad"]) == (0, 1, 1)
    assert pairs[("gpt_oss", "single")]["comparisons"] == 0

    cases = {c["case_id"]: c for c in r["cases"]}
    assert cases["nad-material"]["wins"] == {"single": 2}
    assert cases["cm-clear-chinos"]["both_bad"] == 1
    assert [c["comment"] for c in r["comments"]] == ["B is careful"]
    assert r["comments"][0]["verdict"] == "single"


@pytest.mark.db
async def test_results_are_empty_before_anyone_takes_part(db_client: httpx.AsyncClient) -> None:
    r = (await db_client.get("/api/user-study/results")).json()
    assert r["votes"] == 0 and r["participants"] == 0
    assert all(s["win_rate"] is None for s in r["systems"])
    assert all(p["better_p"] is None for p in r["pairs"])


@pytest.mark.db
async def test_simulated_answers_are_reported_apart_and_never_set_by_the_page(
    db_client: httpx.AsyncClient, db_session: AsyncSession
) -> None:
    # A browser can't mark its own answer as simulated: the field isn't accepted.
    res = await db_client.post("/api/user-study/votes", json=vote(simulated=True))
    assert res.status_code == 422

    await db_client.post("/api/user-study/votes", json=vote())
    db_session.add(
        UserStudyVote(
            participant_id=uuid.uuid4(),
            case_id="nad-material",
            system_a="qwen",
            system_b="gpt_oss",
            better="a",
            trust="a",
            comment="persona answer",
            simulated=True,
        )
    )
    await db_session.commit()

    r = (await db_client.get("/api/user-study/results")).json()
    assert r["votes"] == 1 and r["participants"] == 1
    assert all(c["comment"] != "persona answer" for c in r["comments"])
    assert r["simulated"]["votes"] == 1
    assert [c["comment"] for c in r["simulated"]["comments"]] == ["persona answer"]


@pytest.mark.db
async def test_no_simulated_block_without_simulated_answers(db_client: httpx.AsyncClient) -> None:
    assert (await db_client.get("/api/user-study/results")).json()["simulated"] is None
