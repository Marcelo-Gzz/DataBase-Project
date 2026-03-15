# Simple Key-Value Store

A basic persistent key-value store that supports:

- `SET <key> <value>`
- `GET <key>`
- `EXIT`

## Features

- Append-only persistence to `data.db`
- Recovery on startup by replaying the log
- Custom in-memory index using a list
- No built-in dictionary/map used for storage
- Black-box friendly CLI using STDIN/STDOUT

## Run

```bash
python kv_store.py