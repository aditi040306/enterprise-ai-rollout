# Week 5 Experiment Report

Generated at: 2026-08-04T19:56:54.374893 UTC

## Objective

Week 5 focuses on persistent monitoring, audit logging, and experiment reporting for the enterprise AI rollout testbed.

## Overall Summary

- Total predictions: 80
- Total feedback records: 80
- Recommendation: Keep model v1 active because rollback was triggered.

## Model v1 Performance

- Total predictions: 42
- Feedback count: 42
- Correct predictions: 42
- Accuracy: 1.0
- Average latency ms: 0.0261

## Model v2 Performance

- Total predictions: 38
- Feedback count: 38
- Correct predictions: 17
- Accuracy: 0.4474
- Average latency ms: 0.0311

## Rollback Summary

- Rollback triggered: True
- Reason: Model v2 accuracy is below model v1 beyond allowed threshold
- Evaluated at: 2026-08-04T19:53:00.363903

## Research Interpretation

The experiment shows how enterprise AI systems can retain evidence of predictions, feedback, model performance, and rollback decisions. This persistent audit trail is important for monitoring, governance, debugging, and evaluating whether a new model version should continue rollout or be rolled back.
