
import math

# The function we want to differentiate
def f(x):
    return math.sin(x)

# Our finite-difference approximation
def second_derivative(x, h):
    return (f(x + h) - 2 * f(x) + f(x - h)) / (h * h)

x = 1.0

# We know the exact answer mathematically
exact = -math.sin(x)

print(f"Exact second derivative = {exact:.10f}")
print()

previous_error = None

for h in [0.2, 0.1, 0.05, 0.025, 0.0125]:

    approximate = second_derivative(x, h)

    error = abs(approximate - exact)

    if previous_error is None:
        ratio = "-"
    else:
        ratio = f"{previous_error / error:.2f}"

    print(
        f"h={h:<7} "
        f"approx={approximate:.10f} "
        f"error={error:.8f} "
        f"ratio={ratio}"
    )

    previous_error = error
