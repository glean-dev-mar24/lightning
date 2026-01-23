#ifndef LIGHTNING_METADATA_EMULATORD_METADATA_EMULATORD_H
#define LIGHTNING_METADATA_EMULATORD_METADATA_EMULATORD_H
#include "config.h"
#include <common/node_id.h>

struct daemon {
	/* Lightning daemon connection */
	struct daemon_conn *master;

	/* Chainparams we're operating on */
	const struct chainparams *chainparams;

	/* Logger */
	struct logger *log;
};

#endif /* LIGHTNING_METADATA_EMULATORD_METADATA_EMULATORD_H */
