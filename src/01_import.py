from zoor.imports import run

if __name__ == "__main__":
    rows = run()
    print(len(rows), "appearances,", rows.id.nunique(), "IDs before quarantine")
