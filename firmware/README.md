
## Build

### Fetch Dependencies

```bash
python3 ./fetch_repos.py
```

### Tool Chains

[ESP-IDF v5.5.4](https://docs.espressif.com/projects/esp-idf/en/v5.5.4/esp32s3/index.html)

### Build

```bash
export XIAOZHI_PUBLIC_OTA_BASE_URL="http://ota-host.example:8003"
idf.py build
```

`XIAOZHI_PUBLIC_OTA_BASE_URL` must be an HTTP(S) origin without a path. The
build appends `/xiaozhi/ota/` and writes it to a generated sdkconfig overlay.
For Docker builds, pass the deployment file with `--env-file .env` or forward
the variable with `-e XIAOZHI_PUBLIC_OTA_BASE_URL`.
Run `idf.py reconfigure` after changing the value in an existing build tree.

The device can still override the compiled endpoint from Advanced Options;
that value is persisted as the `wifi.ota_url` setting.

### Flash

```bash
idf.py flash
```
