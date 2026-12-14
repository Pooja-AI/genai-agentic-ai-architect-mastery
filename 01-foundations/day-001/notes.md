# Day 001 — AI, ML, deep learning and generative AI

## 1. Mental model
AI is the broad field of intelligent systems, including rules, search and planning. ML learns a function from data; deep learning uses multilayer neural networks. Generative models learn distributions or generation processes, and modern GenAI often uses deep learning. Agentic AI is a system design paradigm, not a strict subset of LLMs.

| Approach | Example | Output |
|---|---|---|
| Rules | Explicit compliance checks | Decision |
| Supervised ML | Fraud classifier | Risk score |
| Unsupervised ML | Customer clustering | Groups |
| Self-supervised ML | Next-token prediction | Learned representation/model |
| Reinforcement learning | Sequential control | Policy |
| GenAI | Report drafting | Content |
| Agentic AI | Incident investigation | Bounded actions and results |

## 2. Mathematical foundations
A model predicts $\hat y=f_\theta(x)$. Parameters are learned; hyperparameters include learning rate, batch size and architecture choices. For linear regression, $\hat y=wx+b$. With house sizes 1000, 1500, 2000, 2500 and prices 200000, 300000, 400000, 500000, the exact fit is w=200 and b=0. At 1800 square feet the prediction is $360000. This toy dataset is not a realistic appraisal model.

Mean squared error: $L=\frac1n\sum_i(\hat y_i-y_i)^2$. For targets [200,300,400] and predictions [180,270,360], MSE is 966.67 in squared units. RMSE restores the original units.

Gradients: $\partial L/\partial w=2\operatorname{mean}((\hat y-y)x)$ and $\partial L/\partial b=2\operatorname{mean}(\hat y-y)$. Gradient descent updates $w\leftarrow w-\eta\partial L/\partial w$. For L=(w-2)^2, w=-4 and learning rate .1, the gradient is -12 and the next weight is -2.8. Small rates converge slowly; excessive rates can diverge.

## 3. Training, inference and evaluation
```mermaid
flowchart LR
 A[Training data] --> B[Forward pass] --> C[Loss] --> D[Backpropagation] --> E[Optimizer update] --> B
 F[New input] --> G[Trained model] --> H[Prediction]
```
Training updates parameters. Inference normally does not. RAG changes context, not weights. Backpropagation calculates gradients; an optimizer applies updates. Train on training data, tune on validation data, and reserve a test set for final evaluation. Split by time, patient or entity where appropriate to avoid leakage.

Underfitting: high train and validation error. Overfitting: low train error but high validation error. Remedies include capacity adjustment, regularization, early stopping and representative data. Data drift changes input distribution; concept drift changes the relationship between inputs and targets.

Classification metrics: precision=TP/(TP+FP), recall=TP/(TP+FN), F1=2PR/(P+R). For 100 frauds, 80 detected, 20 missed and 40 false alarms, precision=66.7%, recall=80%, F1=72.7%. Accuracy can be misleading for rare classes. Threshold selection depends on business costs. Evaluate calibration separately.

## 4. Deep learning
A neuron computes z=wx+b (or a vector dot product plus bias), then a=f(z). With inputs .8,.9, weights .5,.7 and bias -.3, z=.73 and sigmoid(z)=.675. A sigmoid output is not automatically a calibrated probability.

ReLU=max(0,z); sigmoid=1/(1+exp(-z)); tanh maps to (-1,1); GELU=z*Phi(z). Without nonlinearities, stacked affine layers collapse to one affine transformation. Deep layers can learn increasingly complex representations. CNNs use convolution, RNNs recurrent state, LSTMs gated memory, transformers attention, autoencoders reconstruction, GANs adversarial training and diffusion models iterative denoising.

Cross entropy for a correct class with probability p is -log(p). For p=.8 loss=.223; p=.1 loss=2.303. Backpropagation uses the chain rule to compute derivatives through layers. Example: y=wx, L=(y-t)^2 gives dL/dw=2(y-t)x. For w=2,x=3,t=9, gradient=-18.

## 5. Generative AI and LLMs
Discriminative models typically estimate P(y|x); generative models learn P(x), P(x|condition), or an implicit generation process. Generative models can also classify. Causal LLMs factor sequence probability as the product of next-token conditional probabilities. Self-supervised pretraining derives targets from text itself.

Tokenization maps text to token IDs; embeddings map IDs to vectors; transformer layers compute contextual representations; output projection produces logits; softmax converts logits into probabilities; decoding selects tokens and repeats. Softmax p_i=exp(z_i/T)/sum_j exp(z_j/T) for T>0. Lower temperature concentrates probabilities; greedy decoding chooses the highest score. Neither guarantees truth. Context window is a token budget, not a database or persistent memory.

Typical stages: pretraining, supervised instruction tuning, optional preference optimization (RLHF or DPO), deployment. Fine-tuning changes parameters; prompting and RAG normally do not. Hallucination is plausible unsupported generation; mitigate with evidence retrieval, authorized tools, validation, abstention and human review. Evaluate rather than assuming grounding guarantees correctness.

## 6. Agentic AI
```mermaid
flowchart TD
 U[Goal] --> A[Model and orchestration]
 A --> B{Need tool?}
 B -->|No| F[Validated response]
 B -->|Yes| C[Authorization and argument validation]
 C --> D[Tool execution]
 D --> E[Observation and state]
 E --> A
```
Agents combine model-driven decisions, tools, state, orchestration and controls. Workflows use predefined paths; agents may choose paths dynamically. An agent does not necessarily learn via reinforcement learning. Prefer deterministic steps for predictable tasks. Bound loops by steps, time and cost; use least privilege, approvals, idempotency, audit logs and recovery. Tool outputs are untrusted data.

## 7. Architecture decision guide
| Need | Start with | Why |
|---|---|---|
| Stable compliance policy | Rules | Auditable deterministic behavior |
| Fraud risk score | Supervised ML | Calibrated predictive score and low latency |
| Current internal policy Q&A | RAG | Fresh evidence without retraining |
| Consistent specialized output behavior | Prompting, then fine-tuning if justified | Measure baseline before training |
| Variable incident investigation | Bounded agent | Dynamic tool selection with controls |

Enterprise incident assistant: authenticate user, retrieve authorized runbooks, classify incident, collect read-only diagnostics, propose remediation, obtain approval, execute idempotently, verify result, log trace. Track task success, tool accuracy, latency, cost and unsafe action rate. Use a rules engine for mandatory controls; never delegate authorization to the model. If the task is stable, use a workflow instead.

For resume practice, explain OpsMate or CWD using actual project facts: business goal, baseline, architecture, alternatives, security, failure handling, measured outcomes and personal contribution. Do not invent implementation details or metrics.

## 8. Revision
Explain AI vs ML vs DL vs GenAI vs agent; derive one gradient; explain loss vs metric, training vs inference, discriminative vs generative, token vs parameter, RAG vs fine-tuning, and workflow vs agent without notes.
