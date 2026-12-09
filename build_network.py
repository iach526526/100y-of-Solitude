"""把 edge-result/ 整理成角色 x 共現詞 0/1 矩陣與角色關聯矩陣。

用法: python3 build_network.py [N]   # N = 每個角色取前幾個共現詞, 預設 30
輸出: network/characters_words.csv (id,label,詞1,詞2... 值為 0/1, 欄位為各角色 top-N 詞的聯集)
      network/similarity_matrix.csv (以 0/1 向量算 cosine 相似度, 等於共同詞數/ sqrt(兩角色詞數相乘))
"""
import csv
import itertools
import math
import re
import sys
from pathlib import Path

N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
ROOT = Path(__file__).parent

# 檔名 -> dict/word-name.txt 的中文角色名 (順序同 word-name.txt)
NAMES = {
    "Ursula": "烏蘇拉．伊寬南",
    "Jose-Arcadio-Buendia": "荷西．阿爾卡迪歐．波恩地亞",
    "Aureliano-Buendía": "奧雷里亞諾．波恩地亞",
    "Pilar-Ternera": "碧蘭．德內拉",
    "Jose-Arcadio": "荷西．阿爾卡迪歐",
    "Rebeca": "蕾貝卡",
    "Santa-Sofia": "聖塔蘇菲亞",
    "Arcadio": "阿爾卡迪歐",
    "Aureliano-Segundo": "奧雷里亞諾二世",
    "Fernanda-del-Carpio": "費蘭妲．卡爾皮歐",
    "Petra-Cotes": "佩特拉．柯提斯",
    "Jose-Arcadio-Segundo": "荷西．阿爾卡迪歐二世",
    "Amaranta-Ursula": "阿瑪蘭塔．烏蘇拉",
    "Meme": "梅妹",
    "mao": "毛里西奧．巴比隆尼亞",
    "Gaston": "葛斯頓",
}

Z_MIN = 1.4  # z_score 沒有大於此值的詞不放入矩陣


def normalize(word):
    """CORPRO 註記規則: "烏蘇拉[烏蘇拉, 烏蘇拉．伊寬南]" 取逗號後的全名; 無逗號則去掉註記。"""
    m = re.match(r"^(.*?)\[(.*)\]$", word)
    if not m:
        return word
    base, note = m.groups()
    if "," in note or "，" in note:
        return re.split(r"[,，]", note)[-1].strip()
    return base

profiles = {}  # label -> set(top-N 詞), 檔案已依 z_score 遞減排序
for stem, label in NAMES.items():
    with open(ROOT / "edge-result" / f"{stem}.csv", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if float(r["z_score"]) > Z_MIN][:N]
    # 統一 CORPRO 註記格式, 才能跨檔案對上同一個詞
    profiles[label] = {normalize(r["Word"]) for r in rows}

out = ROOT / "network"
out.mkdir(exist_ok=True)
vocab = sorted({w for words in profiles.values() for w in words})

with open(out / "characters_words.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "label"] + vocab)
    for i, (label, words) in enumerate(profiles.items(), 1):
        w.writerow([i, label] + [int(word in words) for word in vocab])

matrix = {}
for a, b in itertools.combinations_with_replacement(profiles, 2):
    common = len(profiles[a] & profiles[b])
    denom = math.sqrt(len(profiles[a]) * len(profiles[b]))
    matrix[a, b] = matrix[b, a] = round(common / denom, 4) if denom else 0

labels = list(profiles)
with open(out / "nodes.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "label"])
    w.writerows(enumerate(labels, 1))

with open(out / "similarity_matrix.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id"] + labels)
    for a in labels:
        w.writerow([a] + [matrix[a, b] for b in labels])

print(f"N={N}, 詞彙欄位數={len(vocab)}")
print(f"已輸出 {out}/characters_words.csv, {out}/similarity_matrix.csv")
