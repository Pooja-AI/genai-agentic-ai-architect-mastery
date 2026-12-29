# Mathematical intuition — security and resilience

## 1. Authorization as set intersection
Let U be all candidates, T tenant allowed, R repo/revision allowed, P role/ACL
allowed, A approved/good-integrity sources. Eligible E=U ∩ T ∩ R ∩ P ∩ A.
Toy U={1,2,3,4,5,6}, T={1,2,3,4}, R={1,2,3}, P={1,2,4}, A={1,3,4,5}
-> E={1}. All hard constraints must hold. Revalidate at every boundary; no
weighted score can compensate for a denied permission. Explicit deny wins
in real policy when defined; toy role matching is simplified.

## 2. Exposure and defense evaluation
Ineligible candidate rate = ineligible candidate occurrences / all candidate
occurrences for a controlled benchmark. Count before and after prefilter.
Day 17 observes 50 ineligible candidate occurrences in facet-only enumeration
(repeated scans) and zero in scoped enumeration; these are not actual leaks.
End-to-end exposure rate = requests with observed unauthorized disclosure /
evaluated requests; define what counts and inspect slice counts. Attack test
pass rate=20/20 on this authored fixture. No live model or adversarial generality.

## 3. Zero failures does NOT mean zero risk
Under ideal independent Bernoulli tests with fixed unknown failure probability
p and zero failures in n trials, P(zero failures)=(1-p)^n. One-sided 95% upper
bound solves (1-p)^n=.05, so p_upper=1-.05^(1/n).
For n=20, p_upper≈.1391. Rule of three ≈3/n=.15. This statistical illustration
does not apply as a production risk estimate to correlated authored test
cases, which are not random samples. Increase realistic coverage and use
risk analysis, not a security guarantee from test counts.

## 4. Availability and error budgets
SLO 99.9% successful eligible requests over 30 days; allowed downtime under
a time-based interpretation=.001*30*24*60=43.2 minutes. For request-based
SLO at 100,000 eligible requests, 100 unsuccessful requests. Define metric,
window, excluded events and measurement; not interchangeable with time
budget. Unauthorized actions cannot consume an availability error budget.

## 5. Retry math and deadline
Ideal independent transient failure probability q=.2; at most 3 attempts:
P(success)=1-q^3=.992; expected attempts=1+q+q^2=1.24.
Real failures correlated, retries increase load and might worsen outage.
With 100ms deadline, first failed attempt 80ms, backoff 5ms, next attempt
needs 30ms -> exceeds 100ms (virtual schedule), abstain. Real tools receive
remaining deadline and cancellation, not oracle duration. Never retry
permission or validation failure. Backoff schedule often min(cap, base*2^i)
plus randomized jitter.

## 6. Independent dependency availability (idealized)
If three serial required dependencies each have 99.9% availability and
independent failures, P(all up)=.999^3=.997003≈99.7003%.
Redundancy only improves availability if failures aren't correlated and
failover works. Two independent alternatives each 99% available yield
1-(1-.99)^2=.9999, but ensure alternatives share correct scoped data.
No fail-open authorization during outage.

## 7. Approval binding and idempotency
Conceptually key=SHA256(canonical proposal including actor, tenant, repo,
revision, policy epoch, action, evidence digests, expiry, request ID).
Hash verifies immutable binding to a trusted registered proposal; NOT
authentication or signature by itself. Server records authenticated
reviewer's approval independently. Same key -> one logical result; durable
transaction or external idempotency mechanism needed in production.
If 3 delivery attempts each write a draft without dedup, up to 3 effects.
With valid transactional idempotency, one intended effect; retries return
same result. Handle unknown remote outcome via reconciliation.

## 8. Risk prioritization
Risk scoring illustrative: likelihood 1–5 times impact 1–5. Scope leakage
likelihood 2 impact 5 ->10; slow search likelihood 4 impact 2 ->8. Scores
prioritize review, not authorize actions or substitute for qualitative
impact. Low-frequency high-severity compromise may be unacceptable.
Track risk owner, controls, residual risk, mitigation due date and sign-off.
