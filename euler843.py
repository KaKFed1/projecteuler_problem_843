"""Project Euler 843 - Periodic Circles (fast version, standard library only).

1. A periodic circle holds only 0 and c, so a step is new[i] = old[i-1] ^ old[i+1].
2. For n = 2^a * m (m odd) only m matters; the factor 2^a just lets a
   period be doubled up to a times.
3. For odd d = 2h+1 the needed polynomial is g(h) = x*g(h-1) + g(h-2).
"""
from math import gcd, lcm
from time import perf_counter

def mod(a, f):
    d = f.bit_length()
    while (shift := a.bit_length() - d) >= 0:
        a ^= f << shift
    return a

def div(a, f):
    d, q = f.bit_length(), 0
    while (shift := a.bit_length() - d) >= 0:
        a ^= f << shift
        q |= 1 << shift
    return q

def poly_gcd(a, b):
    while b:
        a, b = b, mod(a, b)
    return a

def square(a, f):
    return mod(int(f"{a:b}", 4), f)     # squaring over GF(2) spreads the bits

def x_power(e, f):
    r = 1
    for bit in f"{e:b}":
        r = square(r, f)
        if bit == "1":
            r = mod(r << 1, f)
    return r

def power(a, e, f):
    r = 1
    for bit in f"{e:b}":
        r = square(r, f)
        if bit == "1":
            product, b, s = 0, a, r
            while b:
                if b & 1:
                    product ^= s
                s <<= 1
                b >>= 1
            r = mod(product, f)
    return r

def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    s = ((n - 1) & (1 - n)).bit_length() - 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        y = pow(a, (n - 1) >> s, n)
        if y == 1 or y == n - 1:
            continue
        for _ in range(s - 1):
            y = y * y % n
            if y == n - 1:
                break
        else:
            return False
    return True

def factorint(n):
    """Prime factorisation (trial division, then Pollard rho)."""
    result, todo = {}, [n]
    for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        while todo[0] % p == 0:
            todo[0] //= p
            result[p] = result.get(p, 0) + 1
    while todo:
        n = todo.pop()
        if n == 1:
            continue
        if is_prime(n):
            result[n] = result.get(n, 0) + 1
            continue
        c, d = 0, n
        while d == n:
            c += 1
            a = b = 2
            d = 1
            while d == 1:
                a = (a * a + c) % n
                b = (b * b + c) % n
                b = (b * b + c) % n
                d = gcd(a - b, n)
        todo += [d, n // d]
    return result

def orders(f):
    """Orders of all roots of a squarefree polynomial f (x does not divide f)."""
    found, z, degree = set(), 2, 0
    while f > 1:
        degree += 1
        z = square(z, f)                        # x^(2^degree) mod f
        g = poly_gcd(f, mod(z ^ 2, f))          # all factors of this degree
        if g == 1:
            continue
        f = div(f, g)
        z = mod(z, f) if f > 1 else 0
        total = (1 << degree) - 1
        groups = [(g, 1)]                       # split the roots by their order
        for p, e in factorint(total).items():
            new_groups = []
            for h, order in groups:
                y = x_power(total // p**e, h)
                for k in range(e + 1):
                    part = poly_gcd(h, y ^ 1)
                    if part > 1:
                        new_groups.append((part, order * p**k))
                        h = div(h, part)
                    if h == 1:
                        break
                    y = power(y, p, h)
            groups = new_groups
        found.update(order for _, order in groups)
    return found

def S(N):
    g = [1, 0b11]
    while len(g) <= N // 2:
        g.append((g[-1] << 1) ^ g[-2])

    new_orders = {}                             # odd d -> orders first seen at d
    all_periods = {1}
    for m in range(1, N + 1, 2):
        if m > 1:
            f = g[m // 2]
            for d in range(3, m // 3 + 1, 2):
                if m % d == 0:
                    f = div(f, poly_gcd(f, g[d // 2]))
            new_orders[m] = orders(f)

        base = set().union(*(t for d, t in new_orders.items() if m % d == 0))
        n, a = m, 0
        while n <= N:
            if n >= 3:
                periods = {1}
                for t in base:
                    options = [t << k for k in range(a + 1)]
                    periods |= {lcm(p, q) for p in periods for q in options}
                all_periods |= periods
            n, a = 2 * n, a + 1
    return sum(all_periods)

if __name__ == "__main__":
    start = perf_counter()
    answer = S(100)
    elapsed = perf_counter() - start

    print(answer)
    try:
        with open("time.txt") as file:
            old_times = file.read()
    except FileNotFoundError:
        old_times = ""
    with open("time.txt", "w") as file:
        file.write(f"{elapsed:.6f} seconds\n" + old_times)
