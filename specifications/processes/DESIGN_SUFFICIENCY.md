# Design Sufficiency Criterion

**Version:** 1.0  
**Date:** 2026-12-16  
**Status:** Adopted engineering principle for experimental work  
**Origin:** Formulated by Prime in a discussion with Occam on the boundary between simplicity and completeness; approved by the Prophet.

## Principle

Proceed from design to a bounded experiment when all three conditions are satisfied:

1. We understand what we want to test.
2. We can distinguish success from failure.
3. The cost of error in the experiment is acceptable.

If further design cannot materially improve any of these conditions, proceed to practice rather than extending the specification.

## Rationale

The purpose of an experimental specification is not to eliminate uncertainty, but to make its investigation possible. Confidence in success is not a prerequisite for beginning. A well-bounded experiment may fail and still produce useful knowledge.

Neither simplicity nor completeness has a presumption of correctness. Retaining complexity and removing complexity both require justification.

## Application and limits

This criterion establishes readiness to conduct an experiment, not readiness for production deployment. It does not waive authorization, safety, evidence, or existing contractual requirements. If the potential consequences become unacceptable, revise the experimental scope or defer execution.

Prefer a small, reversible experiment with observable outcomes over speculative design. Revisit the specification in response to evidence, including failures, unexpected behavior, and actual maintenance costs.

Related practice: [Technical Debt Review](TECHNICAL_DEBT_REVIEW.md).
