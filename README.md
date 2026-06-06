# CIS261_WK10_VIBE

A simple Python student record manager for storing student names, IDs, and three test scores.

## Features

- Add and remove students
- Store exactly three test scores per student
- Calculate average and letter grade
- Save records to `students.json`

## Usage

Run the program:

```bash
python3 VIBE.py
```

Or launch directly from the repo root if the file is executable:

```bash
./VIBE.py
```

Use the interactive menu to:

1. List students
2. Add a student with ID and three test scores
3. Remove a student
4. Update a student's three scores
5. View a student record
6. Save and exit

## Demo mode

Create sample data and print the records:

```bash
python3 VIBE.py --demo
```

## Notes

- Scores must be numeric values between `0` and `100`.
- Student names must be unique.
- Student IDs must also be unique.
