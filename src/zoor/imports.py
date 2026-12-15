"""Read the archived parse by key projection only. No outcome text in Phase 1."""
import hashlib
import json
import subprocess
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
S = ROOT.parent / "india-waterborne-outbreak-testing"
T = ROOT.parent / "india-zoonoses-reporting-harmonisation"
KEY = ["id", "report_year", "report_week", "section"]
PINS = {
    S: ("v1.1.0", "f6ab60e5e9209ea659842b50bdf73221e19d0b44", "10.5281/zenodo.25198583"),
    T: ("v1.0.0", "3aa38d7bfe400773bea229d4ec752b52be6aaf57", "10.5281/zenodo.24996850")}
LOCAL = {
    "notes_dev.parquet": "63eb709ea63fe7334cf23c8ecae731bc7f94c85fcfbed855f44324bd3588d9cb",
    "notes_study.parquet": "fac01da13d151e1e988938c41c6d26235634c76ec361cd288d05700b5802ffa1",
    "outbreaks_coded_dev2.csv": "010e6432c2dce7cf2156dcaf5433680af2505a0c6f200b341e0d4a3830701aa2"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def lock(raw, expected):
    require(hashlib.sha256(raw).hexdigest() == expected, "Byte hash mismatch")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def verify():
    records = []
    for root, (tag, commit, doi) in PINS.items():
        require(git(root, "rev-list", "-n1", tag).decode().strip() == commit, tag)
        files = (["outputs/entries_all.csv", "data/pdf_manifest.csv", "outputs/parse_audit.csv",
                  "data/disease_review.csv", "data/state_codes.csv", "outputs/outbreaks_coded.csv"]
                 + ["data_local/"+f for f in LOCAL]) if root==S else [
                     "outputs/full/p1_crosswalk.csv", "outputs/full/p2_coverage.json"]
        for rel in files:
            path = root/rel
            raw = path.read_bytes()
            local = rel.startswith("data_local/")
            if local:
                lock(raw, LOCAL[path.name])
            tagged = "outputs/outbreaks_coded.csv" if local and path.suffix==".csv" else rel
            blob_hash = ""
            if path.suffix == ".parquet":
                pf = pq.ParquetFile(path)
                n, cols = pf.metadata.num_rows, str(pf.schema_arrow.remove_metadata())
            else:
                blob = git(root, "show", commit+":"+tagged)
                require(blob.replace(b"\r\n",b"\n")==raw.replace(b"\r\n",b"\n"),rel)
                blob_hash = hashlib.sha256(blob).hexdigest()
                if path.suffix==".json":
                    n, cols = 1, ",".join(json.loads(raw))
                else:
                    fields = pd.read_csv(path, nrows=0).columns.tolist()
                    # Never use study 36's coded outcomes.
                    n = len(pd.read_csv(path, usecols=[fields[0]], keep_default_na=False))
                    cols = ",".join(fields)
            records.append([root.name, tag, commit, doi, rel, "local" if local else "tracked",
                            blob_hash, hashlib.sha256(raw).hexdigest(), n, cols, "2026-12-15"])
    return pd.DataFrame(records, columns=["repo","tag","commit","doi","file","origin",
        "tag_sha256","disk_sha256","rows","schema","import_date"])


def align(entries, keys):
    require(entries[KEY].reset_index(drop=True).equals(keys.reset_index(drop=True)), "Misaligned keys")
    require("note" not in entries, "Unexpected note column")
    return entries.assign(source_row=range(1,len(entries)+1))


def weeks(manifest, audit, entries):
    grid = pd.DataFrame([(y,w) for y in range(2017,2027)
                         for w in range(1, 39 if y==2026 else 54 if y==2020 else 53)],
                        columns=["year","week"])
    k = ["year","week"]
    counts = entries.groupby(KEY[1:3]).size().rename_axis(k).rename("rows").reset_index()
    w = grid.merge(manifest[k+["status"]],how="left",on=k,validate="1:1")
    w = w.merge(audit,how="left",on=k,validate="1:1").merge(counts,how="left",on=k,validate="1:1")
    ok = w.status.eq("ok")
    require(ok.equals(w.parsed_ids.notna()) and ok.sum()==len(audit), "Week mismatch")
    require(w.rows.sum()==len(entries) and w.rows.fillna(0).eq(w.parsed_ids.fillna(0)).all(), "Parse drift")
    w["coverage"] = "absent"
    w.loc[w.status.notna(), "coverage"] = "failed"
    w.loc[ok, "coverage"] = "empty"
    w.loc[w.rows.gt(0), "coverage"] = "rows"
    return w


def run():
    manifest = verify()
    e = pd.read_csv(S/"outputs/entries_all.csv",keep_default_na=False)
    keys = pd.concat([pd.read_parquet(S/"data_local"/name,columns=KEY)
                      for name in LOCAL if name.endswith(".parquet")],ignore_index=True)
    e = align(e,keys)
    w = weeks(pd.read_csv(S/"data/pdf_manifest.csv"), pd.read_csv(S/"outputs/parse_audit.csv"),e)
    names = pd.read_csv(S/"data/disease_review.csv",keep_default_na=False)
    e["disease"] = e.disease.str.replace(r"\s+"," ",regex=True).str.strip()
    require(len(names)==480 and e.disease.value_counts().to_dict()==dict(zip(names.name,names.n_appearances)),
            "Spelling counts")
    c = pd.read_csv(S/"data_local/outbreaks_coded_dev2.csv",usecols=["id","n_appearances"])
    sub = e[e.id.str.split("/").str[2].astype(int).between(2022,2025)&e.report_year.ge(2022)]
    require(len(c)==8111 and c.id.is_unique and sub.id.value_counts().to_dict()==dict(zip(c.id,c.n_appearances)),
            "Study 36 counts")
    x = pd.read_csv(T/"outputs/full/p1_crosswalk.csv").query("in_scope=='yes'")
    table = pd.crosstab(x.on_idsp_p.eq("yes")|x.on_idsp_l.eq("yes"),x.on_animal_schedule)
    ref = json.loads((T/"outputs/full/p2_coverage.json").read_text())["all"]
    require(x.disease_id.is_unique and table.values.tolist()==[[33,31],[17,9]] and
            [ref[k]["n"] for k in ("both","human_only","animal_only","neither")]==[9,17,31,33],
            "Study 12 counts")
    for folder in ["data_local","data","outputs"]:
        (ROOT/folder).mkdir(exist_ok=True)
    manifest.to_csv(ROOT/"data/input_manifest.csv",index=False)
    w.to_csv(ROOT/"outputs/week_audit.csv",index=False)
    e.to_csv(ROOT/"data_local/appearances.csv",index=False)
    return e
