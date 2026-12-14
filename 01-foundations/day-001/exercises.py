"""Day 001: standard-library-only exercises; run python exercises.py."""
import math


def precision_recall(y_true, y_pred):
    if len(y_true) != len(y_pred) or any(v not in (0, 1) for v in [*y_true, *y_pred]):
        raise ValueError('Expected equally sized binary labels')
    tp = sum(a == b == 1 for a, b in zip(y_true, y_pred))
    fp = sum(a == 0 and b == 1 for a, b in zip(y_true, y_pred))
    fn = sum(a == 1 and b == 0 for a, b in zip(y_true, y_pred))
    return tp / (tp + fp) if tp + fp else 0.0, tp / (tp + fn) if tp + fn else 0.0


def fit_linear(xs, ys, rate=0.1, epochs=3000):
    # Scaled units: thousands of square feet and thousands of dollars.
    w = b = 0.0
    for _ in range(epochs):
        errors = [w*x+b-y for x, y in zip(xs, ys)]
        dw = 2*sum(e*x for e,x in zip(errors,xs))/len(xs)
        db = 2*sum(errors)/len(xs)
        w, b = w-rate*dw, b-rate*db
    return w, b


def softmax(logits, temperature=1.0):
    if temperature <= 0 or not logits:
        raise ValueError('Positive temperature and nonempty logits required')
    peak = max(logits)
    exps = [math.exp((v-peak)/temperature) for v in logits]
    return [v/sum(exps) for v in exps]


def sigmoid(z):
    return 1/(1+math.exp(-z)) if z >= 0 else math.exp(z)/(1+math.exp(z))


if __name__ == '__main__':
    w,b = fit_linear([1,1.5,2,2.5],[200,300,400,500])
    print(f'Weight={w:.3f}, bias={b:.3f}, prediction=${(w*1.8+b)*1000:,.2f}')
    assert abs(w*1.8+b-360) < .01
    print('Neuron:', sigmoid(.73))
    for t in [.2,1,2]:
        p = softmax([4,2,1.5,1,.5],t)
        print('Temperature',t,':', [round(v,4) for v in p])
        assert math.isclose(sum(p),1)
    p,r = precision_recall([1]*100+[0]*40,[1]*80+[0]*20+[1]*40)
    print(f'Precision={p:.3f}, recall={r:.3f}, F1={2*p*r/(p+r):.3f}')
    assert math.isclose(p,2/3) and math.isclose(r,.8)
    # Practice: implement MSE, change learning rate, and add a held-out test set.
