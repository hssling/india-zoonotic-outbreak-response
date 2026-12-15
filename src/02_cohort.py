from zoor.cohort import run

if __name__ == "__main__":
    f = run()
    print(f.loc[f.decision.eq("include"),"canonical"].value_counts().to_string())
