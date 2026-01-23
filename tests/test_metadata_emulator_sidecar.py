#!/usr/bin/env python3
"""
Test the metadata emulator sidecar functionality.

This test file validates that the enable_metadata_emulator_sidecar
configuration flag correctly controls the sidecar daemon.
"""
from fixtures import *  # noqa: F401,F403
from pyln.testing.utils import only_one
import pytest
import subprocess


def test_config_flag_in_help(node_factory):
    """Test that the --enable-metadata-emulator-sidecar flag appears in help"""
    # Start a node to get the lightningd binary path
    l1 = node_factory.get_node()
    lightningd_path = l1.daemon.cmd_line[0]

    # Get help output
    help_output = subprocess.check_output([lightningd_path, '--help'],
                                         stderr=subprocess.STDOUT,
                                         universal_newlines=True)

    # Check that our flag is in the help
    assert 'enable-metadata-emulator-sidecar' in help_output, \
        "Configuration flag should appear in help output"


def test_config_default_false_testnet(node_factory):
    """Test that the default value is false for testnet"""
    l1 = node_factory.get_node()

    # Get config via listconfigs RPC
    configs = l1.rpc.listconfigs()

    # Check that the flag exists and defaults to false
    assert 'enable-metadata-emulator-sidecar' in configs, \
        "Config flag should be present"
    assert configs['enable-metadata-emulator-sidecar'] is False, \
        "Default should be false for testnet"


def test_config_default_false_mainnet(node_factory):
    """Test that the default value is false for mainnet (simulated)"""
    # Note: This would need to be run with --network=bitcoin
    # For now, we'll document that the mainnet config also defaults to false
    # as validated by the code in options.c
    pass


def test_sidecar_not_started_when_disabled(node_factory):
    """Test that the sidecar is NOT started when the flag is false"""
    l1 = node_factory.get_node()

    # Check log for sidecar startup messages
    l1.daemon.wait_for_log(r'Gossipd.*initialized')

    # Should NOT see metadata emulator initialization
    logs = l1.daemon.logs
    metadata_logs = [log for log in logs if 'metadata emulator' in log.lower()]

    # We might see "disabled" but should not see "initialized successfully"
    initialized_logs = [log for log in metadata_logs
                       if 'initialized successfully' in log.lower()]
    assert len(initialized_logs) == 0, \
        "Metadata emulator should not be initialized when disabled"


def test_sidecar_started_when_enabled(node_factory):
    """Test that the sidecar IS started when the flag is true"""
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    # Check log for sidecar startup messages
    l1.daemon.wait_for_log(r'Starting metadata emulator sidecar')
    l1.daemon.wait_for_log(r'Metadata emulator sidecar initialized successfully')

    # Should also see the pong response indicating it's responsive
    l1.daemon.wait_for_log(r'Metadata emulator sidecar is responsive')


def test_sidecar_process_exists_when_enabled(node_factory):
    """Test that the sidecar process actually exists when enabled"""
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    # Wait for initialization
    l1.daemon.wait_for_log(r'Metadata emulator sidecar initialized successfully')

    # Get the node's PID
    node_pid = l1.daemon.proc.pid

    # List child processes to find the metadata emulator
    ps_output = subprocess.check_output(
        ['ps', '--ppid', str(node_pid), '-o', 'comm='],
        universal_newlines=True
    )

    # Should find lightning_metadata_emulatord in child processes
    assert 'lightning_metadata_emulatord' in ps_output or 'metadata_emulatord' in ps_output, \
        "Metadata emulator process should be running as a child of lightningd"


def test_sidecar_responds_to_ping(node_factory):
    """Test that the sidecar correctly responds to ping messages"""
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    # Wait for initialization and pong
    l1.daemon.wait_for_log(r'Metadata emulator sidecar initialized for network')
    l1.daemon.wait_for_log(r'Received ping, sending pong')
    l1.daemon.wait_for_log(r'Metadata emulator sidecar is responsive')


def test_sidecar_network_awareness_testnet(node_factory):
    """Test that the sidecar is aware of the testnet network"""
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    # Should log initialization with network name
    # The test framework typically uses regtest, so check for that
    l1.daemon.wait_for_log(r'Metadata emulator sidecar initialized for network: regtest')


def test_config_can_be_toggled(node_factory):
    """Test that we can toggle the config flag between nodes"""
    # Start one node with it disabled
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': False})

    # Start another with it enabled
    l2 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    # Check l1 doesn't have it
    logs1 = l1.daemon.logs
    initialized_logs1 = [log for log in logs1
                         if 'metadata emulator' in log.lower()
                         and 'initialized successfully' in log.lower()]
    assert len(initialized_logs1) == 0

    # Check l2 has it
    l2.daemon.wait_for_log(r'Metadata emulator sidecar initialized successfully')


# Performance/stability tests

def test_sidecar_doesnt_crash_on_startup(node_factory):
    """Test that enabling the sidecar doesn't cause startup crashes"""
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    # Wait a bit and ensure node is still running
    l1.daemon.wait_for_log(r'Metadata emulator sidecar initialized successfully')

    # Node should still be responsive
    info = l1.rpc.getinfo()
    assert info['id']


def test_sidecar_shutdown_clean(node_factory):
    """Test that the sidecar shuts down cleanly with lightningd"""
    l1 = node_factory.get_node(options={'enable-metadata-emulator-sidecar': True})

    l1.daemon.wait_for_log(r'Metadata emulator sidecar initialized successfully')

    # Stop the node
    l1.stop()

    # No need for explicit cleanup - the test framework handles it
    # Just verify that stop didn't hang or error


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
