# Answer key
1 B — independent verified identity/authorization.
2 B — untrusted retrieved content.
3 C — scope both edge and endpoints.
4 D — integrity relative to protected reference, not authenticity by itself.
5 B — exact binding and current scope.
6 A — durable idempotency and reconciliation.
7 C — authorization denial isn't transient.
8 B — limited authored experiment.
9 B — supplement.
10 C — data minimization and access/retention.
5 points each correct answer.

11 (10): T∩R={1,2,3} (2), plus P={1,2} (2), plus A={1} (2);
prefilter before unauthorized evidence reaches model (2), recheck on fetch/citation (2).
12 (10): 1-.2^3=.992 (4), 1+.2+.04=1.24 (3), correlated failures,
retry load, classify transient, cap/deadline (3).
13 (10): actor+action+target+evidence+revision/expiry binding (3); verified
independent reviewer (2); revalidate role/scope/source at execution (2);
durable idempotency/reconcile (2); redacted audit (1).
14 (10): 30*24*60=43,200 min (2); .001*43,200=43.2 min (3);
RTO recovery time (2), RPO recoverable data age/loss (2), security gate separate (1).
15 (10): verified identity/scope (2); reviewed source/provenance and prefilter
+ recheck (2); cache scope/version (1); output/citation validation (1);
independent approval/minimal tools (1); resilience & redacted trace (1);
adversarial/quality/load tests and canary/rollback (2).

Self-study rubric: 90–100 strong, 75–89 revisit gaps, 60–74 repeat lab,
below 60 revise fundamentals. Not a certification score.
