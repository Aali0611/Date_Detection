import re   # regular expressions module

# Regex for DD/MM/YYYY or DD-MM-YYYY
# (?<!\d)   no digit just before
# (\d{1,2}) group 1 = day
# ([/-])    group 2 = separator
# (\d{1,2}) group 3 = month
# \2        same separator as group 2
# (\d{4})   group 4 = year
# (?!\d)    no digit just after
DATE_PATTERN = re.compile(r"(?<!\d)(\d{1,2})([/-])(\d{1,2})\2(\d{4})(?!\d)")

MIN_YEAR = 1000   # smallest year accepted
MAX_YEAR = 2999   # largest year accepted
# days in Jan..Dec (Feb = 28; leap years handled separately)
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap_year(year):
    """Return True if year is a leap year (Gregorian rules)."""
    # divisible by 4, but century years only if divisible by 400
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(month, year):
    """Return the number of days in the given month of the given year."""
    if month == 2 and is_leap_year(year):   # February in a leap year
        return 29
    return DAYS_IN_MONTH[month - 1]          # list starts at index 0, so month - 1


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
    valid, invalid = [], []                              # two empty result lists
    for number, line in enumerate(lines, start=1):       # line numbers start at 1
        for match in DATE_PATTERN.finditer(line):        # every date-like match on the line
            day = int(match.group(1))                    # group 1 -> day
            month = int(match.group(3))                  # group 3 -> month (group 2 is separator)
            year = int(match.group(4))                   # group 4 -> year
            ok, reason = validate_date(day, month, year) # unpack the (True/False, reason) pair
            if ok:
                valid.append((number, match.group(0)))   # group(0) = whole matched text
            else:
                invalid.append((number, match.group(0), reason))
    return valid, invalid                                # return both lists as a tuple


def read_lines(filename):
    """Return the lines of a text file; raise a clear error on problems."""
    with open(filename, "r", encoding="utf-8") as file:  # 'with' closes the file automatically
        return file.read().splitlines()                  # list of lines, without '\n'


def print_report(valid, invalid):
    """Print valid and invalid dates separately, with line numbers."""
    print(f"\nValid dates ({len(valid)}):")
    if valid:                                        # non-empty list is True
        for number, text in valid:                   # unpack each (line, date) tuple
            print(f"  Line {number}: {text}")
    else:
        print("  None")
    print(f"Invalid dates ({len(invalid)}):")
    if invalid:
        for number, text, reason in invalid:         # unpack (line, date, reason)
            print(f"  Line {number}: {text}  -> {reason}")
    else:
        print("  None")
    print(f"Total dates found: {len(valid) + len(invalid)}")


def scan_file():
    """Ask for a file name, scan it and print the report."""
    filename = input("Enter the text file name: ").strip()   # strip() removes extra spaces
    if not filename:                                         # empty input
        print("Error: file name cannot be empty.")
        return
    try:
        lines = read_lines(filename)
    # specific errors first; OSError (their parent) last
    except FileNotFoundError:
        print(f"Error: file '{filename}' was not found.")
        return
    except PermissionError:
        print(f"Error: no permission to read '{filename}'.")
        return
    except IsADirectoryError:
        print(f"Error: '{filename}' is a folder, not a file.")
        return
    except UnicodeDecodeError:                               # not a text file
        print(f"Error: '{filename}' is not a readable text file.")
        return
    except OSError:                                          # any other file error
        print(f"Error: cannot open '{filename}'.")
        return
    if not any(line.strip() for line in lines):              # empty or only blank lines
        print(f"The file '{filename}' is empty.")
        return
    valid, invalid = find_dates(lines)
    if not valid and not invalid:                            # nothing matched the pattern
        print("No dates in DD/MM/YYYY or DD-MM-YYYY format were found.")
        return
    print_report(valid, invalid)


def check_typed_text():
    """Scan one line of text typed by the user."""
    text = input("Enter a line of text: ")
    if not text.strip():                                     # blank input
        print("Error: nothing was entered.")
        return
    valid, invalid = find_dates([text])                      # wrap in a list to reuse find_dates
    if not valid and not invalid:
        print("No dates in DD/MM/YYYY or DD-MM-YYYY format were found.")
        return
    print_report(valid, invalid)


def main():
    """Show the menu and repeat until the user chooses to exit."""
    while True:                                              # loop until 'break'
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
            break                                            # exit the loop
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")


# run main() only when this file is run directly, not when imported
if __name__ == "__main__":
    main()
