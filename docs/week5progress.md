# Week 5 Progress Report

For Week 5, I extended the AI rollout prototype by adding persistent monitoring, audit logging, and experiment reporting. In Week 4, the system supported A/B testing, feedback-based model evaluation, model performance tracking, and automated rollback. However, those results were stored in memory, which means they would reset when the API server restarted.

In Week 5, I added a SQLite-based audit database to persist important AI rollout events. The system now stores prediction events, feedback events, and rollback evaluation events. Each prediction record includes information such as request ID, request type, model version, rollout mode, experiment group, predicted severity, confidence score, latency, and timestamp.

I also updated the feedback and rollback flows so that submitted feedback and rollback decisions are saved persistently. This helps create an audit trail that can be used for monitoring, debugging, governance, and future analysis.

In addition, I added an experiment summary endpoint. This endpoint reads from the SQLite audit database and summarizes total predictions, total feedback records, model v1 performance, model v2 performance, latest rollback decision, and the system recommendation. This makes the project more enterprise-ready because the system can now retain evidence of AI decisions and rollout outcomes beyond a single server session.

I also created an experiment report export script that generates a markdown report from the persisted audit data. The report summarizes model performance, rollback status, and research interpretation for the Week 5 experiment.

This Week 5 work moves the project from in-memory monitoring toward persistent enterprise observability. The project now demonstrates AI-as-a-Service, model versioning, shadow deployment, canary rollout, asynchronous prediction, A/B testing, feedback collection, automated rollback, persistent audit logging, and experiment reporting.
