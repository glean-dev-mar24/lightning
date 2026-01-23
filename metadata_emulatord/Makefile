#! /usr/bin/make

METADATA_EMULATORD_HEADERS_WSRC := \
	metadata_emulatord/metadata_emulatord_wiregen.h \
	metadata_emulatord/metadata_emulatord.h

METADATA_EMULATORD_HEADERS := $(METADATA_EMULATORD_HEADERS_WSRC)

METADATA_EMULATORD_SRC := $(METADATA_EMULATORD_HEADERS_WSRC:.h=.c)
METADATA_EMULATORD_OBJS := $(METADATA_EMULATORD_SRC:.c=.o)
$(METADATA_EMULATORD_OBJS): $(METADATA_EMULATORD_HEADERS)

# Make sure these depend on everything.
ALL_C_SOURCES += $(METADATA_EMULATORD_SRC)
ALL_C_HEADERS += $(METADATA_EMULATORD_HEADERS)
ALL_PROGRAMS += lightningd/lightning_metadata_emulatord

# Here's what lightningd depends on
LIGHTNINGD_CONTROL_HEADERS += metadata_emulatord/metadata_emulatord_wiregen.h
LIGHTNINGD_CONTROL_OBJS += metadata_emulatord/metadata_emulatord_wiregen.o

# Common source we use.
METADATA_EMULATORD_COMMON_OBJS :=		\
	bitcoin/chainparams.o			\
	common/amount.o				\
	common/autodata.o			\
	common/base32.o				\
	common/bech32.o				\
	common/bech32_util.o			\
	common/bigsize.o			\
	common/daemon.o				\
	common/daemon_conn.o			\
	common/memleak.o			\
	common/msg_queue.o			\
	common/node_id.o			\
	common/pseudorand.o			\
	common/setup.o				\
	common/status.o				\
	common/status_wire.o			\
	common/status_wiregen.o			\
	common/subdaemon.o			\
	common/timeout.o			\
	common/utils.o				\
	common/version.o

lightningd/lightning_metadata_emulatord: $(METADATA_EMULATORD_OBJS) $(METADATA_EMULATORD_COMMON_OBJS) $(BITCOIN_OBJS) $(WIRE_OBJS)

include metadata_emulatord/test/Makefile
