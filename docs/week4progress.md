# Week 4 Progress Report

For Week 4, I extended the AI rollout prototype by adding A/B testing, feedback-based model evaluation, and automated rollback logic. In Week 3, the system supported asynchronous prediction processing, canary rollout, operational monitoring, and load testing. In Week 4, I focused on how an enterprise AI service can evaluate a newer model version using real or simulated feedback before deciding whether to continue rollout or roll back to the stable model.

I added A/B testing support to the rollout configuration. The system can now assign requests to experiment group A or group B. Group A continues to use model v1, while group B is routed to model v2. The API response now includes a request ID and experiment group so that predictions can later be connected to feedback and model performance metrics.

I also added a feedback endpoint. After a prediction is generated, feedback can be submitted using the request ID and actual severity. This allows the system to compare the predicted severity with the actual severity and calculate whether the prediction was correct. This step connects the AI API to continuous improvement because the system can now evaluate model quality after deployment instead of only returning predictions.

In addition, I added model-level performance tracking. The system now tracks total predictions, feedback count, correct predictions, accuracy, and average latency separately for model v1 and model v2. This allows the two model versions to be compared during A/B testing.

The main Week 4 feature is automated rollback evaluation. I added a rollback endpoint that compares model v1 and model v2 using feedback count, accuracy difference, and latency threshold. If model v2 performs worse than model v1 beyond the configured threshold, the system disables A/B testing and canary rollout and routes traffic back to model v1.

I also created a feedback simulation script to test the full flow. The script enables A/B testing, sends multiple prediction requests, submits feedback for each request, prints model performance, and evaluates whether rollback should be triggered.

This Week 4 work extends the project from canary rollout into a more complete enterprise AI release management workflow. The project now demonstrates model versioning, shadow deployment, canary rollout, asynchronous processing, monitoring, A/B testing, feedback collection, model performance comparison, and automated rollback.