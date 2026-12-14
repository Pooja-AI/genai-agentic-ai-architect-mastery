# Mathematical intuition
- Scores: S = Q K^T.
- Stable softmax: exp(z-max(z))/sum(exp(z-max(z))). Subtracting a common constant cancels from numerator and denominator.
- Output: A V, where A = softmax(S/sqrt(dk) + mask).
- For independent zero-mean unit-variance q_i,k_i, E[q_i k_i]=0 and E[(q_i k_i)^2]=1. Independent terms give Var(sum q_i k_i)=dk; dividing by sqrt(dk) yields variance 1. Real learned activations need not satisfy these assumptions.
- Softmax derivative: ∂a_i/∂z_j = a_i(δ_ij-a_j); saturated probabilities can produce small gradients.
- Materialized score bytes = B H Lq Lk bytes_per_element.
