# Data manifest, 02

One row per data file 02 reads that isn't already listed in another proposal's manifest. The files stay out of the repo. Each row is committed before any result 02 reports is computed from that file.

| File | Source | Role | Landed | Size (bytes) | SHA256 |
|---|---|---|---|---|---|
| binance-futures_incremental_book_L2_2026-10-01_MEUSDT.csv.gz | Tardis free first of month CSV, datasets.tardis.dev | Build day, book rebuild timing | 2026-12-26 | 10,707,958 | 7431289ab83165914a0cf6f3ff59b5703e8589de99563776dabe4a937dc2901d |
| binance-futures_trades_2026-10-01_MEUSDT.csv.gz | Tardis free first of month CSV, datasets.tardis.dev | Build day, book rebuild timing | 2026-12-26 | 491,652 | 0a101d9bcfa810245d06b30396043aca6c6c5fffc5426eb68b7f3d0e4726866a |
| binance-futures_book_ticker_2026-10-01_BTCUSDT.csv.gz | Tardis free first of month CSV, fetched 2026-11-20 for 01, hashed for 02 on 2026-12-26 | Build day, sigma, delta and mid changes | 2026-11-20 | 225,267,224 | f8fa14f06f1efe2925fe7dc0c9d1ce6f9372cae25012372588ab94848e82fb36 |
| binance-futures_trades_2026-10-01_BTCUSDT.csv.gz | Tardis free first of month CSV, fetched 2026-11-20 for 01, hashed for 02 on 2026-12-26 | Build day, mu | 2026-11-20 | 24,112,509 | 340154b7b0c23e93bc600a318004ef805716c6a94a676421369e3f7df4d16cb3 |
| binance-futures_book_ticker_2026-11-01_BTCUSDT.csv.gz | Tardis free first of month CSV, fetched 2026-11-20 for 01, hashed for 02 on 2026-12-26 | Build day, sigma, delta and mid changes | 2026-11-20 | 95,398,795 | 18fc8eeefd61bbed067304825f4cc38d98d75d2e006b4c007cfee5f93d888745 |
| binance-futures_trades_2026-11-01_BTCUSDT.csv.gz | Tardis free first of month CSV, fetched 2026-11-20 for 01, hashed for 02 on 2026-12-26 | Build day, mu | 2026-11-20 | 9,541,742 | 635a750afca5659cf7848487a1a8105e9dd8a38ce57254689b77ee7ec596efc4 |
| fapi_v1_exchangeInfo_2026-12-28T182024Z.json | Binance USD-M public exchangeInfo, www.binance.com/fapi/v1/exchangeInfo, fetched 2026-12-28 18:20:24 UTC | Contract metadata, non crypto exclusion and tick sizes | 2026-12-28 | 1,222,872 | 5d78bf1df7b010229fd362bac3344e15901438059fcdf20733160ee5fd7238ca |
| per_symbol.csv (2026-10-01) | Step 0 table in this repo, results/step0/2026-10-01/per_symbol.csv | Symbol eligibility and mean r for the crypto draw | 2026-12-28 | 383,962 | 152dc21842e3a42c4d037e399f09cda86b6f36c818dbc8802843d117a755bd52 |
| per_symbol.csv (2026-11-01) | Step 0 table in this repo, results/step0/2026-11-01/per_symbol.csv | Symbol eligibility and mean r for the crypto draw | 2026-12-28 | 395,392 | 3674e9940a1a85dbe00f98bd131e56b2353f6f96e49fd527b88d90edd2c2cb61 |
| binance-futures_incremental_book_L2_2026-10-01_BTCUSDT.csv.gz | Tardis free first of month CSV, datasets.tardis.dev | Build day, book rebuild timing | 2026-12-28 | 796,135,847 | c512dcd1c20675d85f3ebbe91d6c0ceeb573b907a8f6620aa729dfecdc759c42 |

The CryptoStruct BTCUSDT file for 2026-10-14, used only to size a heavy day, is listed in [the 01.b manifest](../../01b-signal-cost-confirm/data/MANIFEST.md). That day is not a 02 build or test day.
