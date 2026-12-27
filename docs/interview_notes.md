# Be ready to explain
- Why three layers? Raw data stays available, so cleaning can be fixed and rerun.
- Why read bronze as text? Bad values are kept and can be inspected.
- Why `try_cast`? A bad value becomes null and gets rejected, without crashing the job.
- Fact vs dimension table? Facts hold measurements, dimensions describe them.
- What is lazy evaluation? Spark runs transformations only when an action needs a result.
- What would you improve? Incremental loads with Delta MERGE, price history, alerts.
