import sys
import random
from fractions import Fraction
import math
from typing import List, Tuple, Optional
import sympy as sp
from sympy.solvers import solve
from sympy import symbols, Eq, simplify, factor, expand, diff, integrate

class MathHelper:
    def __init__(self):
        self.operations = {
            "1": self.arithmetic,
            "2": self.fractions,
            "3": self.decimals,
            "4": self.algebra,
            "5": self.geometry,
            "6": self.statistics,
            "7": self.calculus,
            "8": self.quiz_mode,
            "9": self.exit_program
        }

    def run(self):
        while True:
            print("\n=== Advanced Math Helper ===")
            print("1. Arithmetic Operations")
            print("2. Fractions")
            print("3. Decimals")
            print("4. Algebra")
            print("5. Geometry")
            print("6. Statistics")
            print("7. Calculus (using SymPy)")
            print("8. Quiz Mode")
            print("9. Exit")
            choice = input("Select an option (1-9): ").strip()
            if choice in self.operations:
                self.operations[choice]()
            else:
                print("Invalid choice. Please try again.")

    def arithmetic(self):
        print("\n=== Arithmetic Operations ===")
        print("1. Addition")
        print("2. Subtraction")
        print("3. Multiplication")
        print("4. Division")
        print("5. Exponentiation")
        print("6. Roots")
        sub_choice = input("Select operation (1-6): ").strip()
        if sub_choice == "1":
            self.addition()
        elif sub_choice == "2":
            self.subtraction()
        elif sub_choice == "3":
            self.multiplication()
        elif sub_choice == "4":
            self.division()
        elif sub_choice == "5":
            self.exponentiation()
        elif sub_choice == "6":
            self.roots()
        else:
            print("Invalid choice.")

    def addition(self):
        print("\n=== Addition ===")
        nums = self.get_numbers("Enter numbers to add (comma-separated): ")
        result = sum(nums)
        print(f"Sum: {result}")
        self.explain_addition(nums)

    def explain_addition(self, nums: List[float]):
        print("Step-by-step:")
        total = 0
        for num in nums:
            print(f"{total} + {num} = {total + num}")
            total += num

    def subtraction(self):
        print("\n=== Subtraction ===")
        nums = self.get_numbers("Enter numbers to subtract (comma-separated, first minus others): ")
        result = nums[0] - sum(nums[1:])
        print(f"Result: {result}")
        self.explain_subtraction(nums)

    def explain_subtraction(self, nums: List[float]):
        print("Step-by-step:")
        total = nums[0]
        for num in nums[1:]:
            print(f"{total} - {num} = {total - num}")
            total -= num

    def multiplication(self):
        print("\n=== Multiplication ===")
        nums = self.get_numbers("Enter numbers to multiply (comma-separated): ")
        result = 1
        for num in nums:
            result *= num
        print(f"Product: {result}")
        self.explain_multiplication(nums)

    def explain_multiplication(self, nums: List[float]):
        print("Step-by-step:")
        product = 1
        for num in nums:
            print(f"{product} * {num} = {product * num}")
            product *= num
        if len(nums) == 2 and all(isinstance(n, int) for n in nums):
            self.show_long_multiplication(int(nums[0]), int(nums[1]))

    def show_long_multiplication(self, a: int, b: int):
        print("\nLong Multiplication:")
        digits_b = [int(d) for d in str(b)][::-1]
        partials = []
        for i, digit in enumerate(digits_b):
            partial = a * digit * (10 ** i)
            partials.append(partial)
            print(f"{a} * {digit} * 10^{i} = {partial}")
        print("Sum of partials:", " + ".join(map(str, partials)), "=", sum(partials))

    def division(self):
        print("\n=== Division ===")
        dividend = float(input("Enter dividend: "))
        divisor = float(input("Enter divisor: "))
        if divisor == 0:
            print("Division by zero error!")
            return
        quotient = dividend / divisor
        remainder = dividend % divisor
        print(f"Quotient: {quotient}")
        if remainder:
            print(f"Remainder: {remainder}")
        self.explain_division(dividend, divisor)

    def explain_division(self, dividend: float, divisor: float):
        print("\nLong Division Steps:")
        # Simplified explanation for integers
        if dividend.is_integer() and divisor.is_integer():
            a, b = int(dividend), int(divisor)
            quotient = 0
            while a >= b:
                print(f"{a} >= {b}, subtract {b}, quotient += 1")
                a -= b
                quotient += 1
            print(f"Final quotient: {quotient}, remainder: {a}")

    def exponentiation(self):
        print("\n=== Exponentiation ===")
        base = float(input("Enter base: "))
        exp = float(input("Enter exponent: "))
        result = base ** exp
        print(f"Result: {result}")
        if exp.is_integer() and exp > 0:
            self.explain_exponentiation(base, int(exp))

    def explain_exponentiation(self, base: float, exp: int):
        print("Step-by-step multiplication:")
        result = 1
        for _ in range(exp):
            print(f"{result} * {base} = {result * base}")
            result *= base

    def roots(self):
        print("\n=== Roots ===")
        num = float(input("Enter number: "))
        root = float(input("Enter root degree (e.g., 2 for square root): "))
        result = num ** (1 / root)
        print(f"Result: {result}")
        # No detailed steps for roots, as it's more advanced

    def fractions(self):
        print("\n=== Fractions ===")
        print("1. Add Fractions")
        print("2. Subtract Fractions")
        print("3. Multiply Fractions")
        print("4. Divide Fractions")
        print("5. Simplify Fraction")
        sub_choice = input("Select operation (1-5): ").strip()
        if sub_choice in ["1", "2", "3", "4"]:
            frac1 = self.get_fraction("Enter first fraction (num/den): ")
            frac2 = self.get_fraction("Enter second fraction (num/den): ")
            if sub_choice == "1":
                result = frac1 + frac2
            elif sub_choice == "2":
                result = frac1 - frac2
            elif sub_choice == "3":
                result = frac1 * frac2
            elif sub_choice == "4":
                result = frac1 / frac2
            print(f"Result: {result}")
            self.explain_fraction_operation(frac1, frac2, sub_choice)
        elif sub_choice == "5":
            frac = self.get_fraction("Enter fraction (num/den): ")
            simplified = frac.limit_denominator()
            print(f"Simplified: {simplified}")
        else:
            print("Invalid choice.")

    def get_fraction(self, prompt: str) -> Fraction:
        parts = input(prompt).strip().split('/')
        num = int(parts[0])
        den = int(parts[1]) if len(parts) > 1 else 1
        return Fraction(num, den)

    def explain_fraction_operation(self, f1: Fraction, f2: Fraction, op: str):
        print("\nSteps:")
        if op in ["1", "2"]:
            common_den = math.lcm(f1.denominator, f2.denominator)
            nf1 = Fraction(f1.numerator * (common_den // f1.denominator), common_den)
            nf2 = Fraction(f2.numerator * (common_den // f2.denominator), common_den)
            print(f"Common denominator: {common_den}")
            print(f"{f1} -> {nf1}")
            print(f"{f2} -> {nf2}")
            if op == "1":
                result = nf1 + nf2
                print(f"Add: {nf1.numerator} + {nf2.numerator} = {result.numerator} over {common_den}")
            else:
                result = nf1 - nf2
                print(f"Subtract: {nf1.numerator} - {nf2.numerator} = {result.numerator} over {common_den}")
        elif op == "3":
            print(f"Multiply numerators: {f1.numerator} * {f2.numerator}")
            print(f"Multiply denominators: {f1.denominator} * {f2.denominator}")
        elif op == "4":
            print(f"Invert second: {f2} -> {f2.denominator}/{f2.numerator}")
            print("Then multiply as above")

    def decimals(self):
        print("\n=== Decimals ===")
        print("1. Add Decimals")
        print("2. Subtract Decimals")
        print("3. Multiply Decimals")
        print("4. Divide Decimals")
        sub_choice = input("Select operation (1-4): ").strip()
        num1 = float(input("Enter first decimal: "))
        num2 = float(input("Enter second decimal: "))
        if sub_choice == "1":
            result = num1 + num2
        elif sub_choice == "2":
            result = num1 - num2
        elif sub_choice == "3":
            result = num1 * num2
        elif sub_choice == "4":
            if num2 == 0:
                print("Division by zero!")
                return
            result = num1 / num2
        else:
            print("Invalid choice.")
            return
        print(f"Result: {result}")
        self.explain_decimal_operation(num1, num2, sub_choice)

    def explain_decimal_operation(self, num1: float, num2: float, op: str):
        print("\nExplanation:")
        if op == "3":
            print("Multiply as integers, then count decimal places.")
            dec1 = len(str(num1).split('.')[1]) if '.' in str(num1) else 0
            dec2 = len(str(num2).split('.')[1]) if '.' in str(num2) else 0
            int1 = int(num1 * 10 ** dec1)
            int2 = int(num2 * 10 ** dec2)
            product = int1 * int2
            total_dec = dec1 + dec2
            print(f"{num1} -> {int1}, {num2} -> {int2}")
            print(f"Product: {product}, divide by 10^{total_dec} = {product / 10 ** total_dec}")
        elif op == "4":
            print("Multiply divisor by 10^n to make integer, multiply dividend similarly.")
            # Simplified

    def algebra(self):
        print("\n=== Algebra (using SymPy) ===")
        print("1. Solve Linear Equation")
        print("2. Factor Expression")
        print("3. Expand Expression")
        print("4. Simplify Expression")
        sub_choice = input("Select operation (1-4): ").strip()
        x = symbols('x')
        if sub_choice == "1":
            eq_str = input("Enter equation (e.g., 2*x + 3 = 7): ")
            left, right = eq_str.split('=')
            eq = Eq(sp.parse_expr(left), sp.parse_expr(right))
            solution = solve(eq, x)
            print(f"Solution: x = {solution}")
        elif sub_choice == "2":
            expr = sp.parse_expr(input("Enter expression to factor: "))
            factored = factor(expr)
            print(f"Factored: {factored}")
        elif sub_choice == "3":
            expr = sp.parse_expr(input("Enter expression to expand: "))
            expanded = expand(expr)
            print(f"Expanded: {expanded}")
        elif sub_choice == "4":
            expr = sp.parse_expr(input("Enter expression to simplify: "))
            simplified = simplify(expr)
            print(f"Simplified: {simplified}")
        else:
            print("Invalid choice.")

    def geometry(self):
        print("\n=== Geometry ===")
        print("1. Area of Triangle")
        print("2. Area of Rectangle")
        print("3. Perimeter of Rectangle")
        print("4. Volume of Cube")
        sub_choice = input("Select (1-4): ").strip()
        if sub_choice == "1":
            base = float(input("Base: "))
            height = float(input("Height: "))
            area = 0.5 * base * height
            print(f"Area: {area}")
        elif sub_choice == "2":
            length = float(input("Length: "))
            width = float(input("Width: "))
            area = length * width
            print(f"Area: {area}")
        elif sub_choice == "3":
            length = float(input("Length: "))
            width = float(input("Width: "))
            perimeter = 2 * (length + width)
            print(f"Perimeter: {perimeter}")
        elif sub_choice == "4":
            side = float(input("Side: "))
            volume = side ** 3
            print(f"Volume: {volume}")
        else:
            print("Invalid choice.")

    def statistics(self):
        print("\n=== Statistics ===")
        nums = self.get_numbers("Enter numbers (comma-separated): ")
        mean = sum(nums) / len(nums)
        nums_sorted = sorted(nums)
        median = nums_sorted[len(nums)//2] if len(nums) % 2 else (nums_sorted[len(nums)//2 - 1] + nums_sorted[len(nums)//2]) / 2
        mode = max(set(nums), key=nums.count) if len(set(nums)) < len(nums) else "No mode"
        print(f"Mean: {mean}")
        print(f"Median: {median}")
        print(f"Mode: {mode}")
        print(f"Variance: {sum((x - mean)**2 for x in nums) / len(nums)}")

    def calculus(self):
        print("\n=== Calculus (using SymPy) ===")
        print("1. Differentiate")
        print("2. Integrate")
        sub_choice = input("Select (1-2): ").strip()
        x = symbols('x')
        expr = sp.parse_expr(input("Enter expression: "))
        if sub_choice == "1":
            deriv = diff(expr, x)
            print(f"Derivative: {deriv}")
        elif sub_choice == "2":
            integ = integrate(expr, x)
            print(f"Integral: {integ} + C")
        else:
            print("Invalid choice.")

    def quiz_mode(self):
        print("\n=== Quiz Mode ===")
        score = 0
        for _ in range(5):
            op = random.choice(['+', '-', '*', '/'])
            a = random.randint(1, 20)
            b = random.randint(1, 20)
            if op == '/':
                a = b * random.randint(1, 10)  # Ensure integer division
            question = f"What is {a} {op} {b}? "
            answer = input(question)
            try:
                user_ans = float(answer)
                correct = eval(f"{a}{op}{b}")
                if abs(user_ans - correct) < 0.01:
                    print("Correct!")
                    score += 1
                else:
                    print(f"Wrong! Correct is {correct}")
            except ValueError:
                print("Invalid input!")
        print(f"Score: {score}/5")

    def exit_program(self):
        print("Goodbye!")
        sys.exit(0)

    def get_numbers(self, prompt: str) -> List[float]:
        return [float(x.strip()) for x in input(prompt).split(',')]

if __name__ == "__main__":
    helper = MathHelper()
    helper.run()