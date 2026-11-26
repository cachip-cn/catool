# catool

CACHIP MCU programming tool. catool flashes firmware to CACHIP MCUs through a USB HID debug probe, and also supports the legacy CH340 UART programmer.

## Install

```powershell
winget install CACHIP.catool
```

Or download a Windows build from the [Releases](https://github.com/cachip-cn/catool/releases) page.

## Quick start

```powershell
catool list -p          # list connected probes
catool list -t          # list supported MCU models
catool load -m <model> -f <firmware.bin>
catool verify -m <model> -f <firmware.bin>
catool --help
```

All commands support `--json` for machine-readable output (except the two interactive terminals).

## Features

- `list` - probes / target models / serial ports
- `load` / `verify` / `erase` - firmware programming
- `serial log` / `serial term` - target UART
- `power` - target power control
- `fw` - probe on-board firmware library
- `legacy` - legacy CH340 UART programmer
- `mcp serve` - MCP server for AI clients
- `touch` - touch key debugging

## Hardware

Requires a CACHIP USB HID debug probe (CACHIPTool). Multiple probes can be selected with `-d <serial>`.

## License

Proprietary. See [LICENSE](LICENSE).
