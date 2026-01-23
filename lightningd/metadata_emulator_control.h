#ifndef LIGHTNING_LIGHTNINGD_METADATA_EMULATOR_CONTROL_H
#define LIGHTNING_LIGHTNINGD_METADATA_EMULATOR_CONTROL_H
#include "config.h"
#include <ccan/short_types/short_types.h>

struct lightningd;

/* Initialize the metadata emulator sidecar (if enabled) */
void metadata_emulator_init(struct lightningd *ld);

#endif /* LIGHTNING_LIGHTNINGD_METADATA_EMULATOR_CONTROL_H */
