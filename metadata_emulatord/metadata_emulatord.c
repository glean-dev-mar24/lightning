/*~ Welcome to the metadata emulator sidecar daemon!
 *
 * This daemon provides a minimal metadata emulation service.
 * It responds to ping requests and can be toggled via the
 * --enable-metadata-emulator-sidecar configuration flag.
 */
#include "config.h"
#include <ccan/tal/tal.h>
#include <common/daemon.h>
#include <common/daemon_conn.h>
#include <common/memleak.h>
#include <common/status.h>
#include <common/subdaemon.h>
#include <common/version.h>
#include <metadata_emulatord/metadata_emulatord.h>
#include <metadata_emulatord/metadata_emulatord_wiregen.h>
#include <errno.h>
#include <poll.h>
#include <stdio.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

/*~ This is the main handler for messages from lightningd */
static unsigned daemon_msg(struct daemon_conn *master,
			   const u8 *msg,
			   const int *fds UNUSED)
{
	enum metadata_emulatord_wire t = fromwire_peektype(msg);
	struct daemon *daemon = tal_parent(master);

	switch (t) {
	case WIRE_METADATA_EMULATORD_INIT:
		if (!fromwire_metadata_emulatord_init(msg, msg,
						      &daemon->chainparams)) {
			master_badmsg(WIRE_METADATA_EMULATORD_INIT, msg);
		}

		/* Log that we've initialized successfully */
		status_info("Metadata emulator sidecar initialized for network: %s",
			    daemon->chainparams->network_name);

		/* Send init reply */
		daemon_conn_send(master,
				 take(towire_metadata_emulatord_init_reply(NULL)));
		break;

	case WIRE_METADATA_EMULATORD_PING:
		/* Respond to ping with pong */
		status_debug("Received ping, sending pong");
		daemon_conn_send(master,
				 take(towire_metadata_emulatord_pong(NULL)));
		break;

	case WIRE_METADATA_EMULATORD_INIT_REPLY:
	case WIRE_METADATA_EMULATORD_PONG:
		break;
	}

	return 0;
}

int main(int argc, char *argv[])
{
	struct daemon *daemon;

	setup_locale();

	/* Set up the main daemon structure */
	daemon = tal(NULL, struct daemon);
	daemon->log = status_logger_setup(daemon);

	subdaemon_setup(argc, argv);

	/* Set up connection to lightningd */
	daemon->master = daemon_conn_new(daemon, STDIN_FILENO,
					 daemon_msg, NULL, NULL);
	tal_steal(daemon->master, daemon);

	/* Tell lightningd we're ready for init */
	status_setup_sync(STDIN_FILENO);

	/* Main event loop */
	for (;;) {
		struct daemon_conn *conn = daemon->master;
		struct pollfd pfd;

		pfd.fd = conn->fd_in;
		pfd.events = POLLIN;

		if (poll(&pfd, 1, -1) < 0) {
			if (errno == EINTR)
				continue;
			status_failed(STATUS_FAIL_INTERNAL_ERROR,
				      "poll failed: %s", strerror(errno));
		}

		if (pfd.revents & POLLIN)
			daemon_conn_sync_flush(conn);
	}

	/* Clean shutdown (though we should never reach here) */
	tal_free(daemon);
	daemon_shutdown();
	return 0;
}
