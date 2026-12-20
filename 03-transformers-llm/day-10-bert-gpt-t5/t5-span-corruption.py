tokens='I love learning about artificial intelligence and building enterprise AI systems'.split()
source=[]; target=[]; cursor=0
for i,(start,end) in enumerate([(2,4),(7,9)]):
    sentinel=f'<extra_id_{i}>'; source.extend(tokens[cursor:start]); source.append(sentinel)
    target.extend([sentinel]+tokens[start:end]); cursor=end
source.extend(tokens[cursor:]); target.append('<extra_id_2>')
print('Source:', ' '.join(source)); print('Target:', ' '.join(target))
assert target[1:3]==['learning','about']
