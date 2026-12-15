from zoor.guidance import run

if __name__ == "__main__":
    o = run()
    print(o.to_string(index=False))
    print(o.sum(numeric_only=True))
