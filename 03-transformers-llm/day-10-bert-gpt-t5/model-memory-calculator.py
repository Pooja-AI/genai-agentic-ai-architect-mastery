for name,p in [('BERT',109482240),('GPT2',124439808),('T5',60506624),('Modern',8028164096)]:
    print(name, {label:round(p*b/1e9,3) for label,b in [('FP32',4),('FP16',2),('INT8',1),('INT4',.5)]})
