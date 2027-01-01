"""Occlusion of the shared kit; the lining of the petals keeps an open value, so it stays a light tint of its petal."""
import os
exec(compile(open(os.path.dirname(os.path.abspath(H)) + '/base/outfit/occlude.py').read(), 'occlude.py', 'exec'))
for a_, b_ in INNER:
    for i_ in range(a_, b_): C[i_] = (C[i_][0], max(C[i_][1], .92), C[i_][2])
