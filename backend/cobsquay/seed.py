"""冷启动种子：fixtures + 默认账号 quay01。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cobsquay import auth, db

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "fixtures"


def load_fixture(name: str) -> Any:
    path = FIXTURES_DIR / name
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def seed_users(conn) -> None:
    password_hash = auth.hash_password("quay01")
    conn.execute(
        """
        INSERT OR IGNORE INTO users (id, username, password_hash, display_name)
        VALUES (1, 'quay01', ?, '码头值班员')
        """,
        (password_hash,),
    )


def seed_versions(conn) -> None:
    versions = load_fixture("frame_versions.json")
    for row in versions:
        conn.execute(
            """
            INSERT OR IGNORE INTO frame_versions (id, magic_hex, label, registered)
            VALUES (?, ?, ?, ?)
            """,
            (row["id"], row["magic_hex"], row["label"], 1 if row.get("registered", True) else 0),
        )


def seed_berths(conn) -> None:
    berths = load_fixture("berths.json")
    for row in berths:
        conn.execute(
            """
            INSERT OR IGNORE INTO berths (id, code, name, lane)
            VALUES (?, ?, ?, ?)
            """,
            (row["id"], row["code"], row["name"], row["lane"]),
        )


def seed_sample_feeds(conn) -> None:
    from cobsquay.stuffing.cobs import wrap_telemetry_cobs_slip
    from cobsquay.stuffing.slip import hex_preview

    samples = load_fixture("sample_feeds.json")
    for row in samples:
        # 刀10 复现样本（QY-LEN-LIE-10）是谎报样本，只供测试/演示加载，
        # 不进 telemetry_feeds——甲路径下谎报帧本就不得落投喂表。
        if not row.get("berth_id"):
            continue
        exists = conn.execute(
            "SELECT 1 FROM telemetry_feeds WHERE id = ?", (row["id"],)
        ).fetchone()
        if exists:
            continue
        payload = bytes.fromhex(row["raw_hex"])
        stuffed = row.get("stuffed_hex") or ""
        preview = row.get("payload_preview") or hex_preview(payload, 32)
        if not stuffed:
            stuffed = wrap_telemetry_cobs_slip(payload).hex()
        conn.execute(
            """
            INSERT INTO telemetry_feeds
            (id, berth_id, hoist_label, raw_hex, payload_preview, stuffed_hex, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["id"],
                row["berth_id"],
                row["hoist_label"],
                row["raw_hex"],
                preview,
                stuffed,
                row.get("created_by", "quay01"),
            ),
        )


def seed_lineperf(conn) -> None:
    rows = load_fixture("lineperf_seed.json")
    for row in rows:
        conn.execute(
            """
            INSERT OR IGNORE INTO lineperf_samples
            (id, berth_id, bps, budget_bps, stable, kit_green)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                row["id"],
                row["berth_id"],
                row["bps"],
                row["budget_bps"],
                1 if row.get("stable") else 0,
                1 if row.get("kit_green") else 0,
            ),
        )


def seed_refuse(conn) -> None:
    rows = load_fixture("refuse_seed.json")
    for row in rows:
        conn.execute(
            """
            INSERT OR IGNORE INTO refuse_frames
            (id, source, frame_hex, reason_code, reason_text)
            VALUES (?, ?, ?, ?, ?)
            """,
            (row["id"], row["source"], row["frame_hex"], row["reason_code"], row["reason_text"]),
        )


def run_seed(force: bool = False) -> dict[str, Any]:
    db.migrate()
    with db.transaction() as conn:
        if force:
            conn.executescript(
                """
                DELETE FROM formal_hoist_entries;
                DELETE FROM sandbox_runs;
                DELETE FROM telemetry_feeds;
                DELETE FROM refuse_frames;
                DELETE FROM lineperf_samples;
                DELETE FROM hoist_audit;
                """
            )
        seed_users(conn)
        seed_versions(conn)
        seed_berths(conn)
        seed_sample_feeds(conn)
        seed_lineperf(conn)
        seed_refuse(conn)
        count_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        count_berths = conn.execute("SELECT COUNT(*) FROM berths").fetchone()[0]
    return {"users": count_users, "berths": count_berths, "db": db.db_path()}