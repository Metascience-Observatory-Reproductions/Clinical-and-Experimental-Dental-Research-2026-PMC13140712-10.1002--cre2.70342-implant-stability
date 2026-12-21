"""Search the seed-42 NumPy stream for implant 1's printed Traditional_ISQ, 46.36.

Checks the first 5,000 normal draws (with and without one uniform draw before them, i.e. both
alignments of the polar method's pairs) as 60 + 5z and 65 + 4z, and the first 5,000 uniform
draws as 20 + 40u, for a value that prints as 46.36.
"""
import numpy as np

TARGET = "46.36"
hits = {}
for name, skip, a, b in [("normal, 60 + 5z", 0, 60, 5), ("normal, 60 + 5z, one uniform first", 1, 60, 5),
                         ("normal, 65 + 4z", 0, 65, 4), ("normal, 65 + 4z, one uniform first", 1, 65, 4)]:
    rs = np.random.RandomState(42)
    rs.random_sample(skip)
    z = rs.standard_normal(5000)
    hits[name] = [i for i, v in enumerate(a + b * z) if f"{v:.2f}" == TARGET]
u = np.random.RandomState(42).random_sample(5000)
hits["uniform, 20 + 40u"] = [i for i, v in enumerate(20 + 40 * u) if f"{v:.2f}" == TARGET]
for k, v in hits.items():
    print(f"{k}: positions {v if v else 'none'}")
rs = np.random.RandomState(42)
rs.choice(3, 100)
rs.uniform(20, 60, 100)
print(f"implant 1 in the table's program: {rs.normal(60, 5, 1)[0]:.2f}")
