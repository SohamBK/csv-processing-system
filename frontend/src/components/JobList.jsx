import { useEffect, useState } from "react";
import axios from "axios";

export default function JobList() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchJobs = async () => {
      try {
        const res = await axios.get("http://localhost:8000/api/v1/jobs");
        setJobs(res.data.data);
      } catch (err) {
        console.error("Error fetching jobs");
      } finally {
        setLoading(false);
      }
    };

    fetchJobs();

    const interval = setInterval(fetchJobs, 2000);

    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return <p className="text-gray-500 text-center mt-6">Loading jobs...</p>;
  }

  return (
    <div className="mt-6">
      {jobs.length === 0 && (
        <p className="text-gray-500 text-center">
          No jobs yet. Upload a CSV to start.
        </p>
      )}

      {jobs.map((job) => {
        const progress = job.progress.total
          ? Math.round((job.progress.processed / job.progress.total) * 100)
          : 0;

        return (
          <div key={job.jobId} className="bg-white p-4 rounded shadow mb-4">
            <p className="text-xs text-gray-500 break-all">ID: {job.jobId}</p>

            <p
              className={`font-medium ${
                job.status === "done"
                  ? "text-green-600"
                  : job.status === "failed"
                    ? "text-red-600"
                    : "text-yellow-600"
              }`}
            >
              Status: {job.status}
            </p>

            {job.status === "failed" && job.error && (
              <p className="text-sm mt-2 text-red-600">❌ {job.error}</p>
            )}

            {job.status !== "failed" && (
              <>
                <div className="w-full bg-gray-200 h-2 mt-2 rounded">
                  <div
                    className="bg-green-500 h-2 rounded"
                    style={{ width: `${progress}%` }}
                  />
                </div>

                <p className="text-sm mt-1">
                  {job.progress.processed} / {job.progress.total}
                </p>
              </>
            )}

            {job.status === "done" && job.summary && (
              <p className="text-sm mt-1">
                ✅ {job.summary.valid} | ❌ {job.summary.invalid}
              </p>
            )}

            {job.status === "done" && (
              <button
                onClick={() =>
                  window.open(
                    `http://localhost:8000/api/v1/jobs/result/${job.jobId}`,
                    "_blank",
                  )
                }
                className="mt-3 bg-green-600 text-white px-3 py-1 rounded hover:bg-green-700"
              >
                Download CSV
              </button>
            )}
          </div>
        );
      })}
    </div>
  );
}
