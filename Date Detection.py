import re

DATE_PATTERN = re.compile(r"(?<!\d)(\d{1,2})([/-])(\d{1,2})\2(\d{4})(?!\d)")

MIN_YEAR = 1000
MAX_YEAR = 2999
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap_year(year):
    """Return True if year is a leap year (Gregorian rules)."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(month, year):
    """Return the number of days in the given month of the given year."""
    #for the month of february, if it is a leap year, return 29 days
    if month == 2 and is_leap_year(year):
        return 29
    return DAYS_IN_MONTH[month - 1]


def validate_date(day, month, year):
    """Check a date. Return (True, '') or (False, reason for rejection)."""
    # Check 1: year must be 1000-2999
    if not MIN_YEAR <= year <= MAX_YEAR:
        return False, f"year {year} outside {MIN_YEAR}-{MAX_YEAR}"
    # Check 2: month must be 1-12 (before check 4, or the list lookup crashes)
    if not 1 <= month <= 12:
        return False, f"month {month:02d} outside 01-12"
    # Check 3: day must be 1-31 (clear message for days like 45)
    if not 1 <= day <= 31:
        return False, f"day {day:02d} outside 01-31"
    # Check 4: real number of days in this month (handles Feb 29)
    limit = days_in_month(month, year)
    if day > limit:
        return False, f"month {month:02d} of {year} has only {limit} days"
    return True, ""   # all checks passed -> valid


def find_dates(lines):
    """Scan lines of text; return (valid, invalid) lists.

    valid   -> list of (line_number, date_text)
    invalid -> list of (line_number, date_text, reason)
    """
    valid, invalid = [], []
    for number, line in enumerate(lines, start=1):
        for match in DATE_PATTERN.finditer(line):
            day = int(match.group(1))
            month = int(match.group(3))
            year = int(match.group(4))
            ok, reason = validate_date(day, month, year)
            if ok:
                valid.append((number, match.group(0)))
            else:
                invalid.append((number, match.group(0), reason))
    return valid, invalid


def read_lines(filename):
    """Return the lines of a text file; raise a clear error on problems."""
    with open(filename, "r", encoding="utf-8") as file:
        return file.read().splitlines()


def print_report(valid, invalid):
    """Print valid and invalid dates separately, with line numbers."""
    print(f"\nValid dates ({len(valid)}):")
    if valid:
        for number, text in valid:
            print(f"  Line {number}: {text}")
    else:
        print("  None")
    print(f"Invalid dates ({len(invalid)}):")
    if invalid:
        for number, text, reason in invalid:
            print(f"  Line {number}: {text}  -> {reason}")
    else:
        print("  None")
    print(f"Total dates found: {len(valid) + len(invalid)}")


def scan_file():
    """Ask for a file name, scan it and print the report."""
    filename = input("Enter the text file name: ").strip()
    if not filename:
        print("Error: file name cannot be empty.")
        return
    try:
        lines = read_lines(filename)
    except FileNotFoundError:
        print(f"Error: file '{filename}' was not found.")
        return
    except PermissionError:
        print(f"Error: no permission to read '{filename}'.")
        return
    except IsADirectoryError:
        print(f"Error: '{filename}' is a folder, not a file.")
        return
    except UnicodeDecodeError:
        print(f"Error: '{filename}' is not a readable text file.")
        return
    except OSError:
        print(f"Error: cannot open '{filename}'.")
        return
    if not any(line.strip() for line in lines):
        print(f"The file '{filename}' is empty.")
        return
    valid, invalid = find_dates(lines)
    if not valid and not invalid:
        print("No dates in DD/MM/YYYY or DD-MM-YYYY format were found.")
        return
    print_report(valid, invalid)


def check_typed_text():
    """Scan one line of text typed by the user."""
    text = input("Enter a line of text: ")
    if not text.strip():
        print("Error: nothing was entered.")
        return
    valid, invalid = find_dates([text])
    if not valid and not invalid:
        print("No dates in DD/MM/YYYY or DD-MM-YYYY format were found.")
        return
    print_report(valid, invalid)


def main():
    """Show the menu and repeat until the user chooses to exit."""
    while True:
        print("\n=== Date Detection ===")
        print("1. Scan a text file")
        print("2. Check a line of typed text")
        print("3. Exit")
        choice = input("Enter your choice (1-3): ").strip()
        if choice == "1":
            scan_file()
        elif choice == "2":
            check_typed_text()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")


if __name__ == "__main__":
    main()