# ADSDataLogging

PyADSでTwinCATのGVLを1秒ごとに読み取るスクリプト:

- `./read_gvl_every_second.py`

## 使い方

```bash
python read_gvl_every_second.py \
  --ams-net-id 1.2.3.4.5.6 \
  --ams-port 851 \
  --ip-address 192.168.0.10
```

読み取り対象:

- `GVL.PCS_ModbusRead : ARRAY[1..20, 1..100] OF INT`
- `GVL.BatteryBank_ModbusRead : ARRAY[1..20, 1..100] OF INT`
- `GVL.BatteryRack_ModbusRead : ARRAY[1..20, 1..2000] OF INT`
