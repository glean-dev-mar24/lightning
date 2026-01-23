#include "config.h"
#include <lightningd/lightningd.h>
#include <lightningd/metadata_emulator_control.h>
#include <lightningd/subd.h>
#include <metadata_emulatord/metadata_emulatord_wiregen.h>

/*~ Handle messages from the metadata emulator daemon */
static unsigned metadata_emulator_msg(struct subd *metadata_emulatord,
				      const u8 *msg,
				      const int *fds UNUSED)
{
	enum metadata_emulatord_wire t = fromwire_peektype(msg);

	switch (t) {
	case WIRE_METADATA_EMULATORD_INIT_REPLY:
		/* Daemon successfully initialized */
		log_info(metadata_emulatord->ld->log,
			 "Metadata emulator sidecar initialized successfully");

		/* Send a ping to verify it's responsive */
		subd_send_msg(metadata_emulatord,
			      take(towire_metadata_emulatord_ping(NULL)));
		break;

	case WIRE_METADATA_EMULATORD_PONG:
		/* Received pong response */
		log_debug(metadata_emulatord->ld->log,
			  "Metadata emulator sidecar is responsive (pong received)");
		break;

	case WIRE_METADATA_EMULATORD_INIT:
	case WIRE_METADATA_EMULATORD_PING:
		break;
	}

	return 0;
}

/*~ Initialize the metadata emulator sidecar if the config flag is enabled */
void metadata_emulator_init(struct lightningd *ld)
{
	u8 *msg;

	/* Only start if the configuration flag is enabled */
	if (!ld->config.enable_metadata_emulator_sidecar) {
		log_debug(ld->log, "Metadata emulator sidecar disabled");
		ld->metadata_emulatord = NULL;
		return;
	}

	log_info(ld->log, "Starting metadata emulator sidecar");

	/* Create the subdaemon */
	ld->metadata_emulatord = new_global_subd(ld,
						 "lightning_metadata_emulatord",
						 NULL,
						 metadata_emulator_msg,
						 NULL);

	if (!ld->metadata_emulatord) {
		log_broken(ld->log, "Failed to start metadata emulator sidecar");
		return;
	}

	/* Send initialization message */
	msg = towire_metadata_emulatord_init(NULL, chainparams);
	subd_send_msg(ld->metadata_emulatord, take(msg));
}
