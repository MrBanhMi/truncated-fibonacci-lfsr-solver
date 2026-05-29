#!/usr/bin/env python3
import random
from secret import FLAG
from Crypto.Util.number import isPrime

N = 32

class PRNG:
    def __init__(self, modulus, coeffs, seed):
        self.modulus = modulus                          # secret
        self.coeffs = coeffs[:]                         # secret
        self.state = seed[:]
        self.answer = sum(seed) % modulus

    def next(self):
        assert len(self.coeffs) == len(self.state) == N
        new_val = sum((a * b) % self.modulus for a, b in zip(self.coeffs, self.state)) % self.modulus
        self.state = self.state[1:] + [new_val]
        return new_val >> 24

def get_prime(rng, nbits=60, offset=20):
    upper_bound = 2**nbits - 1
    lower_bound = 2**nbits - 2**offset
    
    while True:
        p = rng.randrange(lower_bound | 1, upper_bound, 2)
        if isPrime(p):
            return p

def main():
    rng  = random.SystemRandom()
    
    M    = get_prime(rng)
    C    = [rng.randrange(0, M) for _ in range(N)]
    SEED = [rng.randrange(0, M) for _ in range(N)]

    prng = PRNG(M, C, SEED)

    while True:
        print("[1] Submit answer")
        print("[2] Get hint")
        print("[3] Exit")

        choice = input(">>> ").strip()

        if choice == "1":
            try:
                user_ans = int(input("Enter your answer: ").strip())
            except ValueError:
                print("Wrong answer!")
                return

            if user_ans == prng.answer:
                print(f"Flag: {FLAG}")
            else:
                print("Wrong answer!")
            return

        elif choice == "2":
            print(f"Next value: {prng.next()}")

        elif choice == "3":
            print("Goodbye!")
            return

        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()