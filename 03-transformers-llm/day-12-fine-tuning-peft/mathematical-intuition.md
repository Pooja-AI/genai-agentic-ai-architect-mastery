# Mathematics — SFT, LoRA and QLoRA

## Masked next-token loss
Let vocabulary scores z_t and probability p_t=softmax(z_t). Let m_t be 1 for a supervised target and 0 otherwise. L= -Σ_t m_t log p_t(y_t)/Σ_t m_t. Here each target is the next token relative to the prediction position. If correct assistant probabilities are 0.8, 0.5 and 0.25, L=-(ln .8+ln .5+ln .25)/3≈0.767528 nats. Prompt and pad targets are ignored, yet prompt tokens influence assistant predictions via attention. At least one supervised target is required.

## Full vs partial weight updates
Full gradient descent: W0←W0−η∇_W L. Frozen base: W0 remains constant, while A,B←A,B−η respective gradients. In LoRA, y=W0 x+s B A x, s=α/r. Given upstream g=∂L/∂y:
- ∂L/∂B=s·g(Ax)^T
- ∂L/∂A=s·B^T g x^T
- ∂L/∂x=W0^Tg+s·A^TB^Tg
For a batch, sum/average according to the loss reduction. At B=0, initial A gradient is zero but B gradient can be nonzero.

## Tiny worked matrix
W0=[[1,2],[3,4]], x=[2,1], A=[[1,2]], B=[[.1],[.2]], r=1, α=2.
W0x=[4,10], Ax=[4], B(Ax)=[.4,.8], scaled correction=[.8,1.6]. Output=[4.8,11.6]. Merge W'=W0+2BA=[[1.2,2.4],[3.4,4.8]]. W'x gives same output.

## Parameter calculation
For one 4096×4096 linear layer: full=16,777,216, LoRA rank 8=8(4096+4096)=65,536. Ratio=.390625% or 256× fewer trainable parameters at this layer. Two projections (Q,V) across 32 layers, assuming both square: 32×2×65,536=4,194,304 trainable adapter parameters. Relative to a hypothetical 8B base: ≈0.05243% (LoRA additions excluded from denominator). GQA can reduce V shape; all-linear adaptation adds more.

## Memory intuition (decimal GB, illustrative)
8B dense base BF16 weights: 8e9×2=16GB. Full mixed-precision AdamW example at 16 bytes/param: 128GB state (weights, grads, master and moments). LoRA BF16 base 16GB plus trainable adapter states, e.g. 4,194,304×16≈67.1MB using same illustrative accounting. QLoRA 4-bit raw base codes: 8e9×0.5=4GB plus overhead. Actual allocation is larger and depends on implementation. Do not equate weight storage with GPU requirement.

## Evaluation
Task accuracy = correct/total. For tool calling, measure exact tool name and validated arguments; measure execution success separately. For schema output, measure parse + schema validity. Compare same test set and report uncertainty, subgroup results and safety regressions.
