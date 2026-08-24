#!/usr/bin/env python3
import argparse
import signal
import sys
import threading
from typing import List

import pyads


STOP_EVENT = threading.Event()
PCS_ROWS = 20
PCS_COLS = 100
BATTERY_BANK_ROWS = 20
BATTERY_BANK_COLS = 100
BATTERY_RACK_ROWS = 20
BATTERY_RACK_COLS = 2000


def _handle_sigint(_signum, _frame):
    STOP_EVENT.set()


def reshape(flat: List[int], rows: int, cols: int) -> List[List[int]]:
    return [flat[i * cols : (i + 1) * cols] for i in range(rows)]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read TwinCAT GVL arrays every second via PyADS."
    )
    parser.add_argument("--ams-net-id", required=True, help="PLC AMS Net ID")
    parser.add_argument(
        "--ams-port",
        type=int,
        default=851,
        help="PLC ADS port (default: 851 / TwinCAT3 PLC1)",
    )
    parser.add_argument(
        "--ip-address",
        default=None,
        help="PLC IP address (optional; required in many environments)",
    )
    args = parser.parse_args()

    signal.signal(signal.SIGINT, _handle_sigint)
    signal.signal(signal.SIGTERM, _handle_sigint)

    plc = pyads.Connection(args.ams_net_id, args.ams_port, args.ip_address)
    opened = False
    try:
        plc.open()
        opened = True

        while not STOP_EVENT.is_set():
            pcs_flat = plc.read_by_name(
                "GVL.PCS_ModbusRead", pyads.PLCTYPE_ARR_INT(PCS_ROWS * PCS_COLS)
            )
            if STOP_EVENT.is_set():
                break
            battery_bank_flat = plc.read_by_name(
                "GVL.BatteryBank_ModbusRead",
                pyads.PLCTYPE_ARR_INT(BATTERY_BANK_ROWS * BATTERY_BANK_COLS),
            )
            if STOP_EVENT.is_set():
                break
            battery_rack_flat = plc.read_by_name(
                "GVL.BatteryRack_ModbusRead",
                pyads.PLCTYPE_ARR_INT(BATTERY_RACK_ROWS * BATTERY_RACK_COLS),
            )
            if STOP_EVENT.is_set():
                break

            pcs_modbus_read = reshape(pcs_flat, PCS_ROWS, PCS_COLS)
            battery_bank_modbus_read = reshape(
                battery_bank_flat, BATTERY_BANK_ROWS, BATTERY_BANK_COLS
            )
            battery_rack_modbus_read = reshape(
                battery_rack_flat, BATTERY_RACK_ROWS, BATTERY_RACK_COLS
            )

            print(
                {
                    "PCS_ModbusRead[1][1]": pcs_modbus_read[0][0],
                    "BatteryBank_ModbusRead[1][1]": battery_bank_modbus_read[0][0],
                    "BatteryRack_ModbusRead[1][1]": battery_rack_modbus_read[0][0],
                }
            )
            STOP_EVENT.wait(1.0)
    except Exception as exc:
        print(f"ADS read error: {exc}", file=sys.stderr)
        return 1
    finally:
        if opened:
            try:
                plc.close()
            except Exception as exc:
                print(f"ADS close warning: {exc}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
