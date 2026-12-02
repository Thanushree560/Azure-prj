"""Database persistence layer supporting Azure SQL Database and local SQLite fallback."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

import pandas as pd

from config import AppConfig, LOCAL_DB_PATH


def _hash_pin(pin: str) -> str:
    return hashlib.sha256(f"agrivision-salt::{pin}".encode("utf-8")).hexdigest()


class AdvisoryDatabaseService:
    """Manages farmer profiles, crop disease scan history, and expert consultations."""

    def __init__(self, config: AppConfig, db_path: Path | None = None) -> None:
        self.config = config
        self.db_path = db_path or LOCAL_DB_PATH
        self._sqlalchemy_engine = None

        if self.config.has_azure_sql:
            try:
                from sqlalchemy import create_engine  # type: ignore

                self._sqlalchemy_engine = create_engine(
                    self.config.azure_sql_connection_string,
                    pool_pre_ping=True,
                )
                with self._sqlalchemy_engine.connect():
                    pass
            except Exception:
                self._sqlalchemy_engine = None

        self._init_schema()

    @property
    def backend_name(self) -> str:
        if self._sqlalchemy_engine is not None:
            return "Azure SQL Database"
        return f"Local SQLite ({self.db_path.name})"

    @property
    def is_azure_active(self) -> bool:
        return self._sqlalchemy_engine is not None

    @contextmanager
    def _sqlite_conn(self) -> Iterator[sqlite3.Connection]:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        if self._sqlalchemy_engine is not None:
            self._init_azure_sql_schema()
            return

        with self._sqlite_conn() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS farmers (
                    farmer_id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    village TEXT NOT NULL,
                    district TEXT NOT NULL,
                    preferred_crop TEXT DEFAULT 'Tomato',
                    pin_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS analysis_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    farmer_id TEXT NOT NULL,
                    farmer_name TEXT NOT NULL,
                    crop_name TEXT NOT NULL,
                    disease_key TEXT NOT NULL,
                    disease_name TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    status TEXT NOT NULL,
                    inference_source TEXT NOT NULL,
                    blob_name TEXT NOT NULL,
                    local_image_path TEXT NOT NULL,
                    cloud_image_url TEXT,
                    top_predictions_json TEXT NOT NULL,
                    quality_notes TEXT,
                    farmer_notes TEXT,
                    is_demo INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS expert_consultations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analysis_id INTEGER NOT NULL,
                    farmer_id TEXT NOT NULL,
                    farmer_name TEXT NOT NULL,
                    village TEXT,
                    crop_name TEXT NOT NULL,
                    predicted_disease TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    farmer_question TEXT NOT NULL,
                    urgency TEXT NOT NULL,
                    review_status TEXT NOT NULL DEFAULT 'Pending Review',
                    expert_notes TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (analysis_id) REFERENCES analysis_history (id)
                );

                CREATE TABLE IF NOT EXISTS custom_diseases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    crop_name TEXT NOT NULL,
                    disease_name TEXT NOT NULL,
                    pathogen_type TEXT NOT NULL,
                    causal_agent TEXT NOT NULL,
                    severity_risk TEXT NOT NULL,
                    symptoms TEXT NOT NULL,
                    prevention TEXT NOT NULL,
                    sanitation TEXT NOT NULL,
                    added_by TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            self._ensure_default_farmer(conn)

    def _init_azure_sql_schema(self) -> None:
        assert self._sqlalchemy_engine is not None
        from sqlalchemy import text  # type: ignore

        ddl_statements = [
            """
            IF OBJECT_ID('farmers', 'U') IS NULL
            CREATE TABLE farmers (
                farmer_id NVARCHAR(64) PRIMARY KEY,
                full_name NVARCHAR(128) NOT NULL,
                village NVARCHAR(128) NOT NULL,
                district NVARCHAR(128) NOT NULL,
                preferred_crop NVARCHAR(64) DEFAULT 'Tomato',
                pin_hash NVARCHAR(128) NOT NULL,
                created_at NVARCHAR(64) NOT NULL
            )
            """,
            """
            IF OBJECT_ID('analysis_history', 'U') IS NULL
            CREATE TABLE analysis_history (
                id INT IDENTITY(1,1) PRIMARY KEY,
                farmer_id NVARCHAR(64) NOT NULL,
                farmer_name NVARCHAR(128) NOT NULL,
                crop_name NVARCHAR(64) NOT NULL,
                disease_key NVARCHAR(128) NOT NULL,
                disease_name NVARCHAR(128) NOT NULL,
                confidence FLOAT NOT NULL,
                status NVARCHAR(64) NOT NULL,
                inference_source NVARCHAR(128) NOT NULL,
                blob_name NVARCHAR(512) NOT NULL,
                local_image_path NVARCHAR(512) NOT NULL,
                cloud_image_url NVARCHAR(1024) NULL,
                top_predictions_json NVARCHAR(MAX) NOT NULL,
                quality_notes NVARCHAR(MAX) NULL,
                farmer_notes NVARCHAR(MAX) NULL,
                is_demo BIT DEFAULT 0,
                created_at NVARCHAR(64) NOT NULL
            )
            """,
            """
            IF OBJECT_ID('expert_consultations', 'U') IS NULL
            CREATE TABLE expert_consultations (
                id INT IDENTITY(1,1) PRIMARY KEY,
                analysis_id INT NOT NULL,
                farmer_id NVARCHAR(64) NOT NULL,
                farmer_name NVARCHAR(128) NOT NULL,
                village NVARCHAR(128) NULL,
                crop_name NVARCHAR(64) NOT NULL,
                predicted_disease NVARCHAR(128) NOT NULL,
                confidence FLOAT NOT NULL,
                farmer_question NVARCHAR(MAX) NOT NULL,
                urgency NVARCHAR(32) NOT NULL,
                review_status NVARCHAR(64) NOT NULL DEFAULT 'Pending Review',
                expert_notes NVARCHAR(MAX) NULL,
                created_at NVARCHAR(64) NOT NULL,
                updated_at NVARCHAR(64) NOT NULL
            )
            """,
        ]
        with self._sqlalchemy_engine.begin() as conn:
            for stmt in ddl_statements:
                conn.execute(text(stmt))

    def _ensure_default_farmer(self, conn: sqlite3.Connection) -> None:
        now = datetime.now(timezone.utc).isoformat()
        defaults = [
            ("FRM-101", "Ramesh Gowda", "Mandya", "Mandya", "Tomato", _hash_pin("1234"), now),
            ("FRM-102", "Lakshmi Devi", "Kolar", "Kolar", "Potato", _hash_pin("1234"), now),
            ("FRM-103", "Basavaraj Patil", "Haveri", "Haveri", "Corn (Maize)", _hash_pin("1234"), now),
        ]
        for row in defaults:
            conn.execute(
                """
                INSERT OR IGNORE INTO farmers (
                    farmer_id, full_name, village, district, preferred_crop, pin_hash, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                row,
            )

    def authenticate_or_register_farmer(
        self,
        farmer_id: str,
        full_name: str,
        village: str,
        district: str,
        preferred_crop: str,
        pin: str = "1234",
    ) -> dict[str, Any]:
        """Sign in an existing farmer or register a new profile."""
        clean_id = farmer_id.strip().upper() or "GUEST"
        now = datetime.now(timezone.utc).isoformat()
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            with self._sqlalchemy_engine.begin() as conn:
                row = conn.execute(
                    text("SELECT * FROM farmers WHERE farmer_id = :fid"),
                    {"fid": clean_id},
                ).mappings().first()
                if row:
                    return dict(row)
                conn.execute(
                    text(
                        """
                        INSERT INTO farmers (farmer_id, full_name, village, district, preferred_crop, pin_hash, created_at)
                        VALUES (:fid, :name, :village, :district, :crop, :pin_hash, :created_at)
                        """
                    ),
                    {
                        "fid": clean_id,
                        "name": full_name.strip() or "Farmer User",
                        "village": village.strip() or "Bengaluru Rural",
                        "district": district.strip() or "Bengaluru",
                        "crop": preferred_crop,
                        "pin_hash": _hash_pin(pin),
                        "created_at": now,
                    },
                )
                return {
                    "farmer_id": clean_id,
                    "full_name": full_name.strip() or "Farmer User",
                    "village": village.strip() or "Bengaluru Rural",
                    "district": district.strip() or "Bengaluru",
                    "preferred_crop": preferred_crop,
                    "created_at": now,
                }

        with self._sqlite_conn() as conn:
            row = conn.execute("SELECT * FROM farmers WHERE farmer_id = ?", (clean_id,)).fetchone()
            if row:
                return dict(row)
            conn.execute(
                """
                INSERT INTO farmers (farmer_id, full_name, village, district, preferred_crop, pin_hash, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_id,
                    full_name.strip() or "Farmer User",
                    village.strip() or "Bengaluru Rural",
                    district.strip() or "Bengaluru",
                    preferred_crop,
                    _hash_pin(pin),
                    now,
                ),
            )
            return {
                "farmer_id": clean_id,
                "full_name": full_name.strip() or "Farmer User",
                "village": village.strip() or "Bengaluru Rural",
                "district": district.strip() or "Bengaluru",
                "preferred_crop": preferred_crop,
                "created_at": now,
            }

    def list_farmers(self) -> list[dict[str, Any]]:
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            with self._sqlalchemy_engine.connect() as conn:
                rows = conn.execute(text("SELECT * FROM farmers ORDER BY farmer_id")).mappings().all()
                return [dict(r) for r in rows]

        with self._sqlite_conn() as conn:
            rows = conn.execute("SELECT * FROM farmers ORDER BY farmer_id").fetchall()
            return [dict(r) for r in rows]

    def save_analysis_record(
        self,
        farmer_id: str,
        farmer_name: str,
        crop_name: str,
        disease_key: str,
        disease_name: str,
        confidence: float,
        status: str,
        inference_source: str,
        blob_name: str,
        local_image_path: str,
        cloud_image_url: str | None,
        top_predictions: list[dict[str, Any]],
        quality_notes: str = "",
        farmer_notes: str = "",
        is_demo: bool = False,
        created_at: str | None = None,
    ) -> int:
        timestamp = created_at or datetime.now(timezone.utc).isoformat()
        top_json = json.dumps(top_predictions)

        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            with self._sqlalchemy_engine.begin() as conn:
                result = conn.execute(
                    text(
                        """
                        INSERT INTO analysis_history (
                            farmer_id, farmer_name, crop_name, disease_key, disease_name,
                            confidence, status, inference_source, blob_name, local_image_path,
                            cloud_image_url, top_predictions_json, quality_notes, farmer_notes,
                            is_demo, created_at
                        )
                        OUTPUT INSERTED.id
                        VALUES (
                            :farmer_id, :farmer_name, :crop_name, :disease_key, :disease_name,
                            :confidence, :status, :inference_source, :blob_name, :local_image_path,
                            :cloud_image_url, :top_predictions_json, :quality_notes, :farmer_notes,
                            :is_demo, :created_at
                        )
                        """
                    ),
                    {
                        "farmer_id": farmer_id,
                        "farmer_name": farmer_name,
                        "crop_name": crop_name,
                        "disease_key": disease_key,
                        "disease_name": disease_name,
                        "confidence": float(confidence),
                        "status": status,
                        "inference_source": inference_source,
                        "blob_name": blob_name,
                        "local_image_path": local_image_path,
                        "cloud_image_url": cloud_image_url,
                        "top_predictions_json": top_json,
                        "quality_notes": quality_notes,
                        "farmer_notes": farmer_notes,
                        "is_demo": 1 if is_demo else 0,
                        "created_at": timestamp,
                    },
                )
                return int(result.scalar_one())

        with self._sqlite_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO analysis_history (
                    farmer_id, farmer_name, crop_name, disease_key, disease_name,
                    confidence, status, inference_source, blob_name, local_image_path,
                    cloud_image_url, top_predictions_json, quality_notes, farmer_notes,
                    is_demo, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    farmer_id,
                    farmer_name,
                    crop_name,
                    disease_key,
                    disease_name,
                    float(confidence),
                    status,
                    inference_source,
                    blob_name,
                    local_image_path,
                    cloud_image_url,
                    top_json,
                    quality_notes,
                    farmer_notes,
                    1 if is_demo else 0,
                    timestamp,
                ),
            )
            return int(cursor.lastrowid)

    def get_history(self, farmer_id: str | None = None, limit: int = 200) -> pd.DataFrame:
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            query = "SELECT TOP (:limit) * FROM analysis_history"
            params: dict[str, Any] = {"limit": limit}
            if farmer_id:
                query += " WHERE farmer_id = :farmer_id"
                params["farmer_id"] = farmer_id
            query += " ORDER BY created_at DESC, id DESC"
            with self._sqlalchemy_engine.connect() as conn:
                return pd.read_sql(text(query), conn, params=params)

        with self._sqlite_conn() as conn:
            if farmer_id:
                df = pd.read_sql_query(
                    "SELECT * FROM analysis_history WHERE farmer_id = ? ORDER BY created_at DESC, id DESC LIMIT ?",
                    conn,
                    params=(farmer_id, limit),
                )
            else:
                df = pd.read_sql_query(
                    "SELECT * FROM analysis_history ORDER BY created_at DESC, id DESC LIMIT ?",
                    conn,
                    params=(limit,),
                )
            return df

    def create_expert_consultation(
        self,
        analysis_id: int,
        farmer_id: str,
        farmer_name: str,
        village: str,
        crop_name: str,
        predicted_disease: str,
        confidence: float,
        farmer_question: str,
        urgency: str = "Normal",
    ) -> int:
        now = datetime.now(timezone.utc).isoformat()
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            with self._sqlalchemy_engine.begin() as conn:
                result = conn.execute(
                    text(
                        """
                        INSERT INTO expert_consultations (
                            analysis_id, farmer_id, farmer_name, village, crop_name,
                            predicted_disease, confidence, farmer_question, urgency,
                            review_status, expert_notes, created_at, updated_at
                        )
                        OUTPUT INSERTED.id
                        VALUES (
                            :analysis_id, :farmer_id, :farmer_name, :village, :crop_name,
                            :predicted_disease, :confidence, :farmer_question, :urgency,
                            'Pending Review', '', :created_at, :updated_at
                        )
                        """
                    ),
                    {
                        "analysis_id": analysis_id,
                        "farmer_id": farmer_id,
                        "farmer_name": farmer_name,
                        "village": village,
                        "crop_name": crop_name,
                        "predicted_disease": predicted_disease,
                        "confidence": float(confidence),
                        "farmer_question": farmer_question,
                        "urgency": urgency,
                        "created_at": now,
                        "updated_at": now,
                    },
                )
                return int(result.scalar_one())

        with self._sqlite_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO expert_consultations (
                    analysis_id, farmer_id, farmer_name, village, crop_name,
                    predicted_disease, confidence, farmer_question, urgency,
                    review_status, expert_notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending Review', '', ?, ?)
                """,
                (
                    analysis_id,
                    farmer_id,
                    farmer_name,
                    village,
                    crop_name,
                    predicted_disease,
                    float(confidence),
                    farmer_question,
                    urgency,
                    now,
                    now,
                ),
            )
            return int(cursor.lastrowid)

    def get_expert_consultations(self, farmer_id: str | None = None) -> pd.DataFrame:
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            query = "SELECT * FROM expert_consultations"
            params: dict[str, Any] = {}
            if farmer_id:
                query += " WHERE farmer_id = :farmer_id"
                params["farmer_id"] = farmer_id
            query += " ORDER BY created_at DESC, id DESC"
            with self._sqlalchemy_engine.connect() as conn:
                return pd.read_sql(text(query), conn, params=params)

        with self._sqlite_conn() as conn:
            if farmer_id:
                return pd.read_sql_query(
                    "SELECT * FROM expert_consultations WHERE farmer_id = ? ORDER BY created_at DESC, id DESC",
                    conn,
                    params=(farmer_id,),
                )
            return pd.read_sql_query(
                "SELECT * FROM expert_consultations ORDER BY created_at DESC, id DESC",
                conn,
            )

    def update_expert_consultation(
        self,
        consultation_id: int,
        review_status: str,
        expert_notes: str,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            with self._sqlalchemy_engine.begin() as conn:
                conn.execute(
                    text(
                        """
                        UPDATE expert_consultations
                        SET review_status = :status, expert_notes = :notes, updated_at = :updated_at
                        WHERE id = :cid
                        """
                    ),
                    {
                        "status": review_status,
                        "notes": expert_notes,
                        "updated_at": now,
                        "cid": consultation_id,
                    },
                )
            return

        with self._sqlite_conn() as conn:
            conn.execute(
                """
                UPDATE expert_consultations
                SET review_status = ?, expert_notes = ?, updated_at = ?
                WHERE id = ?
                """,
                (review_status, expert_notes, now, consultation_id),
            )

    def count_records(self) -> int:
        if self._sqlalchemy_engine is not None:
            from sqlalchemy import text  # type: ignore

            with self._sqlalchemy_engine.connect() as conn:
                return int(conn.execute(text("SELECT COUNT(*) FROM analysis_history")).scalar_one())

        with self._sqlite_conn() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM analysis_history").fetchone()[0])

    def add_custom_disease(
        self,
        crop_name: str,
        disease_name: str,
        pathogen_type: str,
        causal_agent: str,
        severity_risk: str,
        symptoms: str,
        prevention: str,
        sanitation: str,
        added_by: str,
    ) -> int:
        """Allow a Pathologist (Admin) to register a new crop disease in the database."""
        now = datetime.now(timezone.utc).isoformat()
        with self._sqlite_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO custom_diseases (
                    crop_name, disease_name, pathogen_type, causal_agent,
                    severity_risk, symptoms, prevention, sanitation, added_by, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    crop_name.strip(),
                    disease_name.strip(),
                    pathogen_type.strip(),
                    causal_agent.strip(),
                    severity_risk.strip(),
                    symptoms.strip(),
                    prevention.strip(),
                    sanitation.strip(),
                    added_by.strip(),
                    now,
                ),
            )
            return int(cursor.lastrowid)

    def list_custom_diseases(self) -> pd.DataFrame:
        """Return all pathologist-registered custom diseases."""
        with self._sqlite_conn() as conn:
            return pd.read_sql_query("SELECT * FROM custom_diseases ORDER BY id DESC", conn)
