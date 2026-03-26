def add_numbers(a: float, b: float) -> float:
    """
    Takes two numbers as input and returns their sum.
    """
    return a + b

# Example execution
if __name__ == "__main__":
    num1 = 10.5
    num2 = 5.2
    
    result = add_numbers(num1, num2)
    print(f"The sum of {num1} and {num2} is: {result}")