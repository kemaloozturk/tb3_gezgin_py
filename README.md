# tb3_gezgin_py - TurtleBot3 Haritada Beş Noktaya Gezinme

ROS 2 (`rclpy`, `geometry_msgs`, `nav2_simple_commander`, `launch`, `launch_ros`) kullanılarak Gazebo `turtlebot3_world` ortamında çıkarılmış harita üzerinde robotun 5 ayrı noktaya sırayla otonom olarak gitmesini sağlayan ödev paketi.

## Paket Yapısı

```text
tb3_gezgin_py/
├── config/
│   └── noktalar.yaml       # Başlangıç pozu ve 5 hedef nokta (YAML parametre dosyası)
├── images/
│   └── rviz2.png           # Aktif Navigation2 gezinmesi sırasında RViz2 ekran görüntüsü
├── launch/
│   └── gezgin.launch.py    # Parametre dosyasını yükleyip gezgin düğümünü başlatan launch dosyası
├── maps/
│   ├── map.pgm             # SLAM ile çıkarılan harita görüntüsü (111x103, 0.05 m/piksel)
│   └── map.yaml            # Harita meta verisi (image: map.pgm)
├── resource/
│   └── tb3_gezgin_py
├── tb3_gezgin_py/
│   ├── __init__.py
│   └── gezgin.py           # BasicNavigator ile 5 nokta gezinme ve sonuç raporlama düğümü
├── .gitignore
├── package.xml
├── README.md
├── setup.cfg
└── setup.py
```

## Özellikler

1. **SLAM Haritası (`maps/map.pgm` & `maps/map.yaml`)**: `turtlebot3_world` dünyasında `slam_toolbox` ile çıkarılıp `nav2_map_server` (`map_saver_cli`) kullanılarak kaydedilmiştir (`image: map.pgm`).
2. **Parametre Dosyasından Okuma (`config/noktalar.yaml`)**: Başlangıç pozu ve 5 hedef nokta `(x, y, yaw)` değerleri doğrudan YAML parametre dosyasından okunur.
3. **Sıralı 5 Nokta Gezinme (`gezgin.py`)**: `nav2_simple_commander` (`BasicNavigator`, `TaskResult`) ile `goToPose()` kullanılarak robot sırayla 5 farklı noktaya gider.
4. **Bonus (Varış Sonucu Yazdırma)**: Her bir noktaya varışta (`SUCCEEDED`, `CANCELED`, `FAILED`) durum ve özet tablosu terminale yazdırılır.
5. **Launch Desteği (`gezgin.launch.py`)**: İsteğe bağlı `params_file` argümanı ile farklı bir YAML dosyası verilebilir.

## 1. SLAM ile Harita Çıkarma ve Kaydetme Komutları

> Bu ödev ROS 2 Humble (`TURTLEBOT3_MODEL=burger`) ortamında gerçekleştirilmiştir.

```bash
# Terminal 1 - Gazebo turtlebot3_world
export TURTLEBOT3_MODEL=burger
source /opt/ros/humble/setup.bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py

# Terminal 2 - SLAM (slam_toolbox veya cartographer)
export TURTLEBOT3_MODEL=burger
source /opt/ros/humble/setup.bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true

# Terminal 3 - Robotu gezdirmek için teleop
export TURTLEBOT3_MODEL=burger
source /opt/ros/humble/setup.bash
ros2 run turtlebot3_teleop teleop_keyboard

# Terminal 4 - Haritayı ~/map olarak kaydetme
source /opt/ros/humble/setup.bash
ros2 run nav2_map_server map_saver_cli -f ~/map
```

Harita kaydedildikten sonra tüm terminaller kapatılır ve `~/map.pgm`, `~/map.yaml` dosyaları paketin `maps/` klasörüne kopyalanır:

```bash
cp ~/map.pgm ~/map.yaml ~/turtlebot3_ws/src/tb3_gezgin_py/maps/
```

## 2. Derleme Komutları

```bash
cd ~/turtlebot3_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select tb3_gezgin_py
source install/setup.bash
```

## 3. Navigation2 ve 5 Nokta Gezinme Çalıştırma Komutları

### Terminal 1 - Gazebo `turtlebot3_world`

```bash
export TURTLEBOT3_MODEL=burger
source /opt/ros/humble/setup.bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

### Terminal 2 - Navigation2 + RViz2 (Kaydedilmiş Harita ile)

```bash
export TURTLEBOT3_MODEL=burger
source /opt/ros/humble/setup.bash
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
  use_sim_time:=true \
  map:=$HOME/turtlebot3_ws/src/tb3_gezgin_py/maps/map.yaml
```

### Terminal 3 - Beş Nokta Gezinme Düğümü (`tb3_gezgin_py`)

Parametre dosyası ile doğrudan çalıştırma:

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
ros2 run tb3_gezgin_py gezgin \
  --ros-args --params-file ~/turtlebot3_ws/src/tb3_gezgin_py/config/noktalar.yaml
```

Alternatif olarak launch dosyası ile çalıştırma:

```bash
ros2 launch tb3_gezgin_py gezgin.launch.py
```

*(Farklı bir parametre dosyası vermek için: `ros2 launch tb3_gezgin_py gezgin.launch.py params_file:=/yol/noktalar.yaml`)*

## 4. Parametre Dosyası (`config/noktalar.yaml`)

```yaml
/**:
  ros__parameters:
    baslangic: [-2.0, -0.5, 0.0]
    nokta_1: [-0.55, -0.55, 0.0]
    nokta_2: [0.55, -0.55, 0.78]
    nokta_3: [1.70, 0.50, 1.57]
    nokta_4: [0.55, 0.55, 3.14]
    nokta_5: [-0.55, 0.55, -1.57]
```

| Parametre | Değer `[x, y, yaw]` | Açıklama |
|---|---|---|
| `baslangic` | `[-2.0, -0.5, 0.0]` | AMCL başlangıç pozu |
| `nokta_1` | `[-0.55, -0.55, 0.0]` | 1. hedef nokta |
| `nokta_2` | `[0.55, -0.55, 0.78]` | 2. hedef nokta |
| `nokta_3` | `[1.70, 0.50, 1.57]` | 3. hedef nokta |
| `nokta_4` | `[0.55, 0.55, 3.14]` | 4. hedef nokta |
| `nokta_5` | `[-0.55, 0.55, -1.57]` | 5. hedef nokta |

### Örnek Terminal Çıktısı (Bonus)

```text
[INFO] [1798192001.752420427] [gezgin]: Nav2 is ready for use!
[INFO] [1798192001.752915548] [gezgin]: Nav2 aktif! 5 noktaya gezinme basliyor.
[INFO] [1798192001.753437970] [gezgin]: [Nokta 1/5] Hedefe gidiliyor -> x=-0.55, y=-0.55, yaw=0.00 rad
[INFO] [1798192007.817733944] [gezgin]: [Nokta 1/5] SONUC: BASARILI (SUCCEEDED) -> (-0.55, -0.55) noktasina ulasildi!
[INFO] [1798192007.818387685] [gezgin]: [Nokta 2/5] Hedefe gidiliyor -> x=0.55, y=-0.55, yaw=0.78 rad
[INFO] [1798192018.481651828] [gezgin]: [Nokta 2/5] SONUC: BASARILI (SUCCEEDED) -> (0.55, -0.55) noktasina ulasildi!
[INFO] [1798192018.482172233] [gezgin]: [Nokta 3/5] Hedefe gidiliyor -> x=1.70, y=0.50, yaw=1.57 rad
[INFO] [1798192027.445336417] [gezgin]: [Nokta 3/5] SONUC: BASARILI (SUCCEEDED) -> (1.70, 0.50) noktasina ulasildi!
[INFO] [1798192027.445959139] [gezgin]: [Nokta 4/5] Hedefe gidiliyor -> x=0.55, y=0.55, yaw=3.14 rad
[INFO] [1798192033.108586436] [gezgin]: [Nokta 4/5] SONUC: BASARILI (SUCCEEDED) -> (0.55, 0.55) noktasina ulasildi!
[INFO] [1798192033.109101303] [gezgin]: [Nokta 5/5] Hedefe gidiliyor -> x=-0.55, y=0.55, yaw=-1.57 rad
[INFO] [1798192044.674532159] [gezgin]: [Nokta 5/5] SONUC: BASARILI (SUCCEEDED) -> (-0.55, 0.55) noktasina ulasildi!
[INFO] [1798192044.676312228] [gezgin]: --- OZET ---
[INFO] [1798192044.677057445] [gezgin]: Nokta 1 (-0.55, -0.55): BASARILI (SUCCEEDED)
[INFO] [1798192044.677505163] [gezgin]: Nokta 2 (0.55, -0.55): BASARILI (SUCCEEDED)
[INFO] [1798192044.677987637] [gezgin]: Nokta 3 (1.70, 0.50): BASARILI (SUCCEEDED)
[INFO] [1798192044.678376659] [gezgin]: Nokta 4 (0.55, 0.55): BASARILI (SUCCEEDED)
[INFO] [1798192044.678766289] [gezgin]: Nokta 5 (-0.55, 0.55): BASARILI (SUCCEEDED)
[INFO] [1798192044.679189885] [gezgin]: Toplam sonuc: 5/5 nokta tamamlandi.
```

## 5. RViz2 Ekran Görüntüsü

![RViz2 5 Nokta Gezinme](images/rviz2.png)
