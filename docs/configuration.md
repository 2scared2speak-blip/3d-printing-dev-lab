# Settings

`python -m k2monitor setup 192.168.1.50` creates `~/.k2monitor/config.json`.
[config.example.json](config.example.json) shows all values.

| Value | Meaning | Environment variable |
|---|---|---|
| `host` | Address of the printer | `K2_HOST` |
| `http_port` | Fluidd and Moonraker, normally 4408 | `K2_HTTP_PORT` |
| `ws_port` | Creality's channel with CFS data | `K2_WS_PORT` |
| `interval` | Seconds between readings, at least 2 | |
| `timeout` | Seconds to wait for an answer | |
| `api_key` | Only if your Moonraker asks for one | |

`K2_HOME` moves the folder with the settings and the database. Keep it outside the project folder.

Other settings:

| File or variable | Used by |
|---|---|
| `termux_apps/tasks.json` | Approved tasks of app 10 |
| `PRINT_LOG` | Database file of app 5 |
| `LLM_URL`, `LLM_MODEL`, `LLM_KEY` | `rebuild/mini_assistant.py` |
| `LAB3D_BACKEND` | `manifold` or `openscad`, normally chosen automatically |
