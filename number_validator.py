import argparse

def classify_number(number):
    if number > 0:
        return "positive"
    elif number < 0:
        return "negative"
    else:
        return "zero"

def main():
    parser = argparse.ArgumentParser(
        description="Classify a number"
    )

    parser.add_argument(
        "number",
        type=float,
        help="Number to classify"
    )

    args = parser.parse_args()

    result = classify_number(args.number)
    print(result)

if __name__ == "__main__":
    main()