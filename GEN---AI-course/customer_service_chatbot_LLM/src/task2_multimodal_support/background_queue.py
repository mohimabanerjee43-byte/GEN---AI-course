from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from uuid import uuid4


class BackgroundQueue:
    """
    A lightweight in-memory queue for background processing.

    Note: Jobs and their results are lost if the application stops.
    Use a persistent queue for production deployments.
    """

    def __init__(self, max_workers=2):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.jobs = {}
        self.lock = Lock()

    def submit(self, function, *args, **kwargs):
        """Submit a task and return its job ID."""

        job_id = str(uuid4())

        with self.lock:
            self.jobs[job_id] = {
                "status": "queued",
                "result": None,
                "error": None,
                "notification": None,
            }

        future = self.executor.submit(
            self._run_job,
            job_id,
            function,
            args,
            kwargs,
        )

        with self.lock:
            self.jobs[job_id]["future"] = future

        return job_id

    def _run_job(self, job_id, function, args, kwargs):
        """Execute a job and record its outcome."""

        with self.lock:
            self.jobs[job_id]["status"] = "processing"

        try:
            result = function(*args, **kwargs)

            with self.lock:
                self.jobs[job_id]["result"] = result
                self.jobs[job_id]["status"] = "completed"
                self.jobs[job_id]["notification"] = (
                    "Processing completed."
                )

        except Exception as exc:
            with self.lock:
                self.jobs[job_id]["status"] = "failed"
                self.jobs[job_id]["error"] = type(exc).__name__
                self.jobs[job_id]["notification"] = (
                    "Processing failed. Please try again."
                )

    def get_status(self, job_id):
        """Return the status of a job without exposing internal objects."""

        with self.lock:
            job = self.jobs.get(job_id)

            if job is None:
                return {
                    "job_id": job_id,
                    "status": "not_found",
                }

            return {
                "job_id": job_id,
                "status": job["status"],
                "result": job["result"],
                "error": job["error"],
                "notification": job["notification"],
            }

    def shutdown(self, wait=True):
        """Shut down the background worker pool."""

        self.executor.shutdown(wait=wait)