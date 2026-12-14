# Mathematical intuition

TF = count(term)/document length; IDF = ln(N/DF); TF-IDF = TF × IDF. For N=1000 and DF=10, IDF=4.605. Practical implementations may smooth and normalize.

Cosine similarity = dot(a,b)/(norm(a) norm(b)). For king=[.9,.8,.1], queen=[.8,.9,.1], car=[.1,.2,.9], compute using examples.py. Zero vectors are undefined. Similarity is directional, not a universal relevance threshold.

RNN: $h_t=\tanh(W_{xh}x_t+W_{hh}h_{t-1}+b)$. Scalar example: h0=0, input [1,2,3], weights .5 and .8. h1≈.4621, h2≈.8788. This is forward computation, not training.

Gradient intuition: repeated multiplier .5 yields .5^50≈8.88e-16; 1.5^50≈6.38e8. Actual gradients involve Jacobian products.

LSTM: $C_t=f_t\odot C_{t-1}+i_t\odot\tilde C_t$. Additive update provides a gradient path; forget gates influence retention.

Attention: values [1,0], [0,1], [1,1] and weights [.7,.2,.1] give [.8,.3]. These weights are supplied, not learned in this toy example. Later: $\mathrm{softmax}(QK^T/\sqrt{d_k})V$. Full attention pairwise computation is O(n²d) for width d; naive score storage O(n²) per head. Optimized kernels can reduce memory without eliminating quadratic arithmetic.
