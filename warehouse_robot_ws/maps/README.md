# Warehouse V2 map

当前地图由 `warehouse_robot_visualization.warehouse_layout` 确定性生成。发布版
PGM/YAML 资产安装在 `warehouse_robot_bringup/maps/warehouse_v2/`；Nav2 模式由
`map_server` 发布 `/map`，场景地图由可视化节点发布 `/warehouse/map`。

| 属性 | 当前值 |
| --- | --- |
| 尺寸 | 12.0 m × 8.0 m |
| 分辨率 | 0.05 m/cell |
| 栅格 | 240 × 160 |
| 原点 | `(-6.0, -4.0)` |
| 地图 ID | `WAREHOUSE_V2` |
| 地图版本 | `2.0.0` |
| 坐标关系 | AMCL 动态发布 `map → odom` |
| PGM SHA-256 | `c28306e48c6437fc70ce643731f308e2b07f7ad7a7684f695a19fc9678f5bfae` |

布局包含六组双排货架、东西向主通道、中央交叉通道、收货/发货月台，以及
充电区 C01、收货区 R01、拣选位 P01、发货区 S01、缓存区 B01 五个任务站点。
Nav2 使用该地图进行全局规划，仿真节点将占据栅格投影到 `/scan`，任务节点
用它拒绝地图外、被占据、未知或净空不足的目标。

`aisle_blocked` 会向地图加入巷道封锁物，`station_occupied` 会占用发货站 S01。
运行时通过 `/simulation/set_scenario` 切换后，可视化节点会重新发布场景地图，
合成雷达和任务目标校验使用同一变化。`map_server` 的发布版静态地图保持稳定，
动态角色通过 `/scan` 进入局部/全局障碍层，避免场景切换破坏 AMCL 地图身份。

地图目录包含 `warehouse_v2.pgm`、`warehouse_v2.yaml`、`metadata.yaml` 和
`checksums.sha256`。重新生成资产：

```bash
python3 src/warehouse_robot_bringup/scripts/generate_map_assets.py
cd src/warehouse_robot_bringup/maps/warehouse_v2
sha256sum -c checksums.sha256
```

坐标、栅格语义或站点布局变化必须提升地图版本、更新校验和，并重新执行定位、
目标净空、五场景和黄金数据回放验证。
