"""Fixes for OTA over Thread (zephyr_mcumgr, UDP) on the Seeed XIAO nRF52840 with its Adafruit bootloader.

1. ESPHome deletes the devicetree node `reserved_partition_0` before it lays out the two OTA slots.
   The board xiao_ble has no such node, so the build stops with "undefined node label". This adds an
   empty node with that label first; ESPHome deletes it again right away.
2. The UDP receiver of MCUmgr (thread smp_udp6) gets only 512 bytes of stack. They overflow as soon as
   the device has joined the Thread network, so it restarts in a loop (seen on a module: "Stack
   overflow", thread smp_udp6). It gets 2048 bytes here. The two other network threads that come
   with OTA get a reserve as well. Together about 3 kB of RAM.

Built with ESPHome 2026.11.2, 2026.12.1 and 2026.12.2, updates over Thread run on a module with
2026.12.2. Remove this component once ESPHome handles both itself.
"""

import esphome.config_validation as cv
from esphome.components.zephyr import zephyr_add_overlay, zephyr_add_prj_conf_min
from esphome.core import CORE, CoroPriority, coroutine_with_priority

CODEOWNERS = ["@g3raldk"]
DEPENDENCIES = ["zephyr"]

CONFIG_SCHEMA = cv.Schema({})

PLACEHOLDER = """
    &flash0 {
        partitions {
            reserved_partition_0: partition@f3f00 {
                reg = <0xf3f00 0x100>;
            };
        };
    };
"""

STACK_SIZES = {
    "MCUMGR_TRANSPORT_UDP_STACK_SIZE": 2048,  # default 512
    "NET_MGMT_EVENT_STACK_SIZE": 1536,  # default 768
    "NET_CONNECTION_MANAGER_MONITOR_STACK_SIZE": 1024,  # default 512
}


def _ota_over_udp():
    return any(
        conf.get("platform") == "zephyr_mcumgr" and conf["transport"].get("udp")
        for conf in CORE.config.get("ota", [])
    )


@coroutine_with_priority(CoroPriority.EARLY_INIT)
async def to_code(config):
    # Must come before the overlay of zephyr_mcumgr, in the app and in the MCUboot image
    zephyr_add_overlay(PLACEHOLDER)
    zephyr_add_overlay(PLACEHOLDER, "mcuboot")
    if _ota_over_udp():
        for name, size in STACK_SIZES.items():
            zephyr_add_prj_conf_min(name, size)
