# 從 edge-result 的共現指標反推頻率，過濾後輸出文字雲用 CSV
# freq = 2^((MI^3 - MI)/2) = 觀察共現次數 O
import csv, glob, os

SRC = "edge-result"
OUT = "wordcloud-csv"
MIN_MI = 1      # MI >= 1：出現頻率至少是隨機期待的 2 倍才算相關
MIN_FREQ = 2    # 反推出的共現次數至少 2 次

os.makedirs(OUT, exist_ok=True)

for path in sorted(glob.glob(os.path.join(SRC, "*.csv"))):
    name = os.path.splitext(os.path.basename(path))[0]
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            freq = round(2 ** ((float(r["MI^3"]) - float(r["MI"])) / 2))
            if float(r["MI"]) >= MIN_MI and freq >= MIN_FREQ:
                rows.append((r["Word"], freq))
    rows.sort(key=lambda x: -x[1])
    with open(os.path.join(OUT, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["詞", "頻率"])
        w.writerows(rows)
    print(f"{name}: {len(rows)} 詞")
