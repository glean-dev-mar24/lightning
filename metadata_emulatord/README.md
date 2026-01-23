# Metadata Emulator Sidecar

## Overview

The metadata emulator sidecar is an optional subdaemon for Core Lightning that can be enabled via the `--enable-metadata-emulator-sidecar` configuration flag. This feature was implemented to provide a framework for metadata emulation services.

## Architecture

### Components

1. **metadata_emulatord** - The sidecar daemon binary (`lightning_metadata_emulatord`)
   - Location: `metadata_emulatord/metadata_emulatord.c`
   - Runs as a child process of `lightningd` when enabled
   - Communicates with `lightningd` via wire protocol

2. **Wire Protocol** - Defined in `metadata_emulatord_wire.csv`
   - `METADATA_EMULATORD_INIT` - Initialization message from lightningd
   - `METADATA_EMULATORD_INIT_REPLY` - Daemon confirms initialization
   - `METADATA_EMULATORD_PING` - Health check ping from lightningd
   - `METADATA_EMULATORD_PONG` - Health check response from daemon

3. **Control Module** - `lightningd/metadata_emulator_control.c`
   - Handles sidecar lifecycle (start, health check)
   - Processes messages from the sidecar
   - Only starts sidecar if `config.enable_metadata_emulator_sidecar` is true

## Configuration

### Command Line Option

```bash
--enable-metadata-emulator-sidecar=<true|false>
```

Default: `false` (for both testnet and mainnet)

### In Configuration File

```
enable-metadata-emulator-sidecar=true
```

## Implementation Details

### Startup Sequence

1. `lightningd` reads configuration and initializes `ld->config.enable_metadata_emulator_sidecar`
2. After gossipd initialization, `metadata_emulator_init()` is called
3. If flag is enabled:
   - `new_global_subd()` spawns the `lightning_metadata_emulatord` process
   - `METADATA_EMULATORD_INIT` message is sent with chainparams
   - Sidecar responds with `METADATA_EMULATORD_INIT_REPLY`
   - Lightningd sends `METADATA_EMULATORD_PING`
   - Sidecar responds with `METADATA_EMULATORD_PONG`
4. If flag is disabled, no sidecar is started and `ld->metadata_emulatord` remains NULL

### Data Structures

In `struct lightningd` (lightningd.h):
```c
struct subd *metadata_emulatord;  // NULL if disabled
```

In `struct config` (lightningd.h):
```c
bool enable_metadata_emulator_sidecar;  // default: false
```

### Integration Points

1. **lightningd.c** - Main initialization at line ~1394
2. **lightningd.h** - Data structure at line ~218
3. **options.c** - Config registration and defaults (lines 1010, 1089, 1579-1581)

## Build System

### Files Added

- `metadata_emulatord/Makefile` - Build rules for the sidecar
- `metadata_emulatord/metadata_emulatord.c` - Main daemon implementation
- `metadata_emulatord/metadata_emulatord.h` - Header file
- `metadata_emulatord/metadata_emulatord_wire.csv` - Wire protocol definition

### Makefile Integration

The metadata emulator is integrated into the main build via:
- `Makefile` line 367: `include metadata_emulatord/Makefile`
- Produces binary: `lightningd/lightning_metadata_emulatord`
- Wire gen: `metadata_emulatord/metadata_emulatord_wiregen.[ch]`

### Subdaemon Recognition

Added to the `subdaemons[]` array in `lightningd.c` line 399:
```c
"lightning_metadata_emulatord",
```

## Testing

### Test Suite

Location: `tests/test_metadata_emulator_sidecar.py`

#### Test Cases

1. **Configuration Tests**
   - `test_config_flag_in_help` - Flag appears in `--help` output
   - `test_config_default_false_testnet` - Default is false for testnet
   - `test_config_default_false_mainnet` - Default is false for mainnet
   - `test_config_can_be_toggled` - Can enable/disable between nodes

2. **Behavioral Tests**
   - `test_sidecar_not_started_when_disabled` - No sidecar when disabled
   - `test_sidecar_started_when_enabled` - Sidecar starts when enabled
   - `test_sidecar_process_exists_when_enabled` - Process actually spawns
   - `test_sidecar_responds_to_ping` - Ping/pong works correctly
   - `test_sidecar_network_awareness_testnet` - Sidecar knows network type

3. **Stability Tests**
   - `test_sidecar_doesnt_crash_on_startup` - No startup crashes
   - `test_sidecar_shutdown_clean` - Clean shutdown

### Running Tests

```bash
pytest tests/test_metadata_emulator_sidecar.py -v
```

## Logging

The sidecar produces the following log messages:

- **Enabled**: `"Starting metadata emulator sidecar"`
- **Disabled**: `"Metadata emulator sidecar disabled"`
- **Initialization**: `"Metadata emulator sidecar initialized for network: <network_name>"`
- **Ready**: `"Metadata emulator sidecar initialized successfully"`
- **Health Check**: `"Metadata emulator sidecar is responsive (pong received)"`

## Future Enhancements

This minimal implementation provides a foundation for adding actual metadata emulation functionality:

1. **Metadata Storage** - Store channel/node metadata
2. **Query Interface** - Respond to metadata queries from lightningd
3. **Sync Protocol** - Synchronize metadata with peers
4. **Persistence** - Save/load metadata from disk

## Code Conventions

The implementation follows existing Lightning codebase patterns:

- Wire protocol definitions in CSV format
- Subdaemon architecture with `new_global_subd()`
- Logging via `status_info()`, `status_debug()`, `log_info()`, etc.
- Tal hierarchical memory management
- Consistent naming: `metadata_emulatord` (daemon), `metadata_emulator_*` (API)

## References

- Configuration Flag PR: #2 (branch: `add-enable-metadata-emulator-sidecar-flag`)
- Implementation Task: Complete metadata emulator sidecar implementation
- Wire Protocol: `metadata_emulatord/metadata_emulatord_wire.csv`
