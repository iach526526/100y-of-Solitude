# network/ 產生方式

由 `edge-result/` 的 CORPRO 共現詞統計，產生社會網路用的三個檔案。
只需要 Python 3（內建標準庫）。

## 重新生成

```bash
cd /Users/iach/Hateno/hunddred-loney
python3 build_network.py       # 預設每角色取 10 個代表詞
python3 build_network.py 15    # 改成 15 詞（邊會變多）
```

詞數與邊數取捨（18 角色、共 153 配對）：N=10 → 19 條邊（最乾淨）；N=15 → 34 條；N=20 → 48 條；N=30 以上太密。

有啟用虛擬環境的話先 `source /Users/iach/Desktop/2026-kdd-lab/.venv/bin/activate`，不用也可以。

## 輸出檔案

| 檔案 | 內容 |
|---|---|
| `characters_words.csv` | `id,label` + 詞欄位，值 0/1：該詞是否在這角色的 top-N 共現詞裡 |
| `similarity_matrix.csv` | 角色×角色關聯矩陣，0/1 向量的 cosine（=共同詞數 ÷ √兩角色詞數相乘）|
| `nodes.csv` | `id,label`，Gephi 節點表，id 與上面兩檔一致。**唯一節點檔**（舊的手動 node.csv 已於 12/10 併入後刪除）|

節點 = `NAMES`（有共現詞 csv 的角色）+ `EXTRA_NAMES`（沒有 csv 的角色，目前：阿瑪蘭塔）的聯集。EXTRA 角色在詞矩陣與相似度矩陣中全是 0，只佔節點位置。新角色一律往後加，id 才不會重編。（「蕾梅蒂絲」已確認與「蕾梅蒂絲．莫斯克德」同一人，不另立節點。）

詞欄位 = 所有角色 top-N 詞的聯集。只有 1 個 1 的欄位不影響相似度，只是保留角色標誌詞。

## 取詞規則（build_network.py）

1. 讀 `edge-result/*.csv`，只收**共現次數 ≥ 2** 的詞（由 `MI^3 - MI = 2·log2(次數)` 反推頻率，已對文本驗證），濾掉一次性偶然共現
2. 依 **log-likelihood** 遞減取前 N 個代表詞（LL 兼顧頻率與獨特性；不用 z/t 絕對門檻，避免高頻角色占便宜、低頻角色被砍光）
3. 註記正規化：`烏蘇拉[烏蘇拉, 烏蘇拉．伊寬南]` 取逗號後全名；`烏蘇拉[烏蘇拉]` 去註記留 `烏蘇拉`
4. 角色中文名對照寫在腳本的 `NAMES`（來源 `dict/word-name.txt`）

注意：低頻角色（如奧雷里亞諾．荷西）所有共現都只有 1–2 次，代表詞本來就少，邊少是真實訊號，不宜放寬標準硬湊。

## 新增角色

1. 把 CORPRO 輸出的 csv 放進 `edge-result/`
2. 在 `build_network.py` 的 `NAMES` 加一行 `"檔名不含副檔名": "中文角色名"`
3. 重跑 `python3 build_network.py`

## 刪除不要的詞（殘片、虛詞等）

腳本**不會**自動套用停用詞檔。目前的流程是手動清來源：

1. 把詞加進 `dict/remove-term-freq-less1.txt`（一行一詞，CORPRO 也用這個檔）
2. 刪掉 `edge-result/*.csv` 裡對應的列（比對詞欄，含 `[註記]` 形式）
3. 重跑 `python3 build_network.py`

2026-12-09 已清過一輪 24 個殘片／虛詞（共 91 列），原始檔備份在 `edge-result-backup-20261209.tar.gz`（edge-result 不在 git 追蹤內，動手前建議再備份）。

## 注意

- 詞數個位數的角色（如佩特拉．柯提斯、碧蘭．德內拉）相似度容易被單一共同詞放大，解讀要保守
- 角色間直接共現（如蕾貝卡的詞表裡有「烏蘇拉」）在 0/1 詞矩陣裡看不出方向性，需要的话要另算角色×角色邊表
