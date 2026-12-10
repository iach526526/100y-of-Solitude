"""把 edge-result/ 整理成角色 x 共現詞 0/1 矩陣與角色關聯矩陣。

用法: python3 build_network.py [N]   # N = 每個角色取前幾個代表詞, 預設 10
選詞規則: 共現次數 >= 2 (濾掉一次性偶然共現), 依 log-likelihood 遞減取前 N。
輸出: network/characters_words.csv (id,label,詞1,詞2... 值為 0/1, 欄位為各角色 top-N 詞的聯集)
      network/similarity_matrix.csv (以 0/1 向量算 cosine 相似度, 等於共同詞數/ sqrt(兩角色詞數相乘))
"""
import csv
import itertools
import math
import re
import sys
from pathlib import Path

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
ROOT = Path(__file__).parent

# 檔名 -> dict/word-name.txt 的中文角色名 (順序同 word-name.txt)
NAMES = {
    "Ursula": "烏蘇拉．伊寬南",
    "Jose-Arcadio-Buendia": "荷西．阿爾卡迪歐．波恩地亞",
    "Remedios-Moscote": "蕾梅蒂絲．莫斯克德",
    "Aureliano-Buendía": "奧雷里亞諾．波恩地亞",
    "Pilar-Ternera": "碧蘭．德內拉",
    "Jose-Arcadio": "荷西．阿爾卡迪歐",
    "Rebeca": "蕾貝卡",
    "Aureliano-Jose": "奧雷里亞諾．荷西",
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
    "Remedios-Beauty": "美人蕾梅蒂絲",  # 新角色往後加, 保持既有 id 不變
}

FREQ_MIN = 2  # 共現次數低於此值的詞不放入矩陣

# 沒有 edge-result 共現詞檔的角色: 只進節點表, 詞矩陣與相似度皆為 0 (節點 = NAMES + 此清單的聯集)
EXTRA_NAMES = ["阿瑪蘭塔"]  # 蕾梅蒂絲已確認與蕾梅蒂絲．莫斯克德同一人, 合併移除


def normalize(word):
    """CORPRO 註記規則: "烏蘇拉[烏蘇拉, 烏蘇拉．伊寬南]" 取逗號後的全名; 無逗號則去掉註記。"""
    m = re.match(r"^(.*?)\[(.*)\]$", word)
    if not m:
        return word
    base, note = m.groups()
    if "," in note or "，" in note:
        return re.split(r"[,，]", note)[-1].strip()
    return base

profiles = {}  # label -> set(top-N 詞)
for stem, label in NAMES.items():
    with open(ROOT / "edge-result" / f"{stem}.csv", encoding="utf-8-sig") as f:
        rows = []
        for r in csv.DictReader(f):
            # CORPRO 的 MI^3 - MI = 3*log2(共現次數), 反推實際共現頻率
            freq = round(2 ** ((float(r["MI^3"]) - float(r["MI"])) / 3))
            if freq >= FREQ_MIN:
                rows.append(r)
    rows.sort(key=lambda r: -float(r["log-likelihood"]))
    # 統一 CORPRO 註記格式, 才能跨檔案對上同一個詞
    profiles[label] = {normalize(r["Word"]) for r in rows[:N]}

out = ROOT / "network"
out.mkdir(exist_ok=True)
vocab = sorted({w for words in profiles.values() for w in words})
labels = list(profiles) + [n for n in EXTRA_NAMES if n not in profiles]

with open(out / "characters_words.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "label"] + vocab)
    for i, label in enumerate(labels, 1):
        words = profiles.get(label, ())
        w.writerow([i, label] + [int(word in words) for word in vocab])

matrix = {}
for a, b in itertools.combinations_with_replacement(labels, 2):
    common = len(profiles.get(a, set()) & profiles.get(b, set()))
    denom = math.sqrt(len(profiles.get(a, ())) * len(profiles.get(b, ())))
    matrix[a, b] = matrix[b, a] = round(common / denom, 4) if denom else 0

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
