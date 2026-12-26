# Data manifest, 02

One row per data file 02 reads that isn't already listed in another proposal's manifest. The files stay out of the repo. Each row is written when the file lands, before anything is computed from it.

| File | Source | Role | Landed | Size (bytes) | SHA256 |
|---|---|---|---|---|---|
| binance-futures_incremental_book_L2_2026-10-01_MEUSDT.csv.gz | Tardis free first of month CSV, datasets.tardis.dev | Build day, book rebuild timing | 2026-12-26 | 10,707,958 | 7431289ab83165914a0cf6f3ff59b5703e8589de99563776dabe4a937dc2901d |
| binance-futures_trades_2026-10-01_MEUSDT.csv.gz | Tardis free first of month CSV, datasets.tardis.dev | Build day, book rebuild timing | 2026-12-26 | 491,652 | 0a101d9bcfa810245d06b30396043aca6c6c5fffc5426eb68b7f3d0e4726866a |

The CryptoStruct BTCUSDT file for 2026-10-14, used only to size a heavy day, is listed in [the 01.b manifest](../../01b-signal-cost-confirm/data/MANIFEST.md). That day is not a 02 build or test day.
