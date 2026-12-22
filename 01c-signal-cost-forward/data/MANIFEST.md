# Data manifest, 01.c

One row per forward or vendor day file, written in a commit before the file is copied in. The runner refuses a file with no row or a different MD5. The files themselves aren't in the repo. The build day is read from 01.b's converted files, listed in 01.b's manifest.

| File | MD5 | Size | Bought | Role |
|---|---|---|---|---|
| binance_swap-BTCUSDT-2026-12-09.txt.zst | f5da0e3719cb5a2fb71b97ed5caa3790 | 2801311725 | 2026-12-21 | Test day 1 |
| binance_swap-BTCUSDT-2026-12-16.txt.zst | e5e81640b11e73963482ca824933753a | 1831197443 | 2026-12-21 | Test day 2 |

Both files were downloaded to a folder outside `data/` first. Each SHA256 matched the one CryptoStruct shows for the file (2026-12-09 `7665e50904b42f274bce079791a889615f831a972e5d8859d48cd320c689c7ab`, 2026-12-16 `e5272e638730dfc015681770e0e0eba430ed171d0224851d06ae303aa924b640`). The MD5 above was taken from that copy and committed before either file was copied in.
