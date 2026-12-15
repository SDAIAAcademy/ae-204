    def submit(self, text: str, customer: str | None, key: str | None = None) -> str:
        """Insert a queued job and return its id. The same key twice returns the first job's id."""
        with self.lock:
            if key:
                row = self.db.execute("SELECT id FROM jobs WHERE idem_key = ?", (key,)).fetchone()
                if row:
                    return str(row["id"])
            count = self.db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            job_id = f"J-{count + 1:04d}"
            self.db.execute("INSERT INTO jobs (id, idem_key, text, customer, status) VALUES (?, ?, ?, ?, 'queued')",
                            (job_id, key, text, customer))
            self.db.commit()
            return job_id

    def due(self, now: float) -> list[dict[str, Any]]:
        """Queued jobs whose next_at has come."""
        with self.lock:
            query = "SELECT * FROM jobs WHERE status = 'queued' AND next_at <= ? ORDER BY id"
            rows = self.db.execute(query, (now,)).fetchall()
            return [dict(r) for r in rows]

    def done(self, job_id: str, draft_id: int) -> None:
        with self.lock:
            query = "UPDATE jobs SET status = 'done', draft_id = ?, error = NULL WHERE id = ?"
            self.db.execute(query, (draft_id, job_id))
            self.db.commit()

    def failed(self, job_id: str, now: float, error: str, retryable: bool) -> None:
        """One more attempt: wait 2, 4, 8, ... seconds; dead when not retryable or after MAX_ATTEMPTS."""
        with self.lock:
            attempts = self.db.execute("SELECT attempts FROM jobs WHERE id = ?", (job_id,)).fetchone()[0] + 1
            status = "dead" if not retryable or attempts >= MAX_ATTEMPTS else "queued"
            self.db.execute("UPDATE jobs SET attempts = ?, status = ?, next_at = ?, error = ? WHERE id = ?",
                            (attempts, status, now + 2**attempts, error, job_id))
            self.db.commit()

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self.lock:
            row = self.db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
            return dict(row) if row else None
