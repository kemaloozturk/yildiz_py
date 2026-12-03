# yildiz_py - Kaplumbağayla Yıldız Çizme

ROS 2 (`rclpy`, `geometry_msgs`, `turtlesim`, `std_srvs`) kullanılarak `turtlesim` simülasyonunda 5 köşeli yıldız çizen ödev paketi.

## Ne Yapar?

1. **`go_to_goal`**: Kaplumbağayı kapalı çevrim konum kontrolü (`/turtle1/pose`) ile `(3.0, 3.0)` başlangıç noktasına götürür ve yönünü `0°` yapar.
2. **Bonus (`/clear` Servisi)**: Yıldız çizimine başlamadan hemen önce `/clear` servisini (`std_srvs/srv/Empty`) çağırarak başlangıç hareketinin izini temizler.
3. **5 Köşeli Yıldız Çizimi**: Döngü içinde 5 kez `kenar` birim ileri gider ve `144°` sola döner.
4. **Parametre Desteği (`kenar`)**: Yıldızın kenar uzunluğu `kenar` parametresi ile ayarlanabilir (varsayılan: `4.0`).

## Parametreler

| Parametre | Varsayılan | Açıklama |
|---|---|---|
| `kenar` | `4.0` | Yıldızın bir kenarının uzunluğu (birim) |

## Derleme Komutları

```bash
cd ~/ros2_ws
source /opt/ros/lyrical/setup.bash
colcon build --packages-select yildiz_py
source install/setup.bash
```

*(Not: Kullandığınız ROS 2 dağıtımına göre `lyrical` yerine `humble` veya `jazzy` yazabilirsiniz.)*

## Çalıştırma Komutları

### Terminal 1 - Turtlesim Başlatma

```bash
source /opt/ros/lyrical/setup.bash
ros2 run turtlesim turtlesim_node
```

### Terminal 2 - Yıldız Çizen Düğümü Çalıştırma

Varsayılan kenar uzunluğu (`4.0`) ile çalıştırma:

```bash
source /opt/ros/lyrical/setup.bash
source install/setup.bash
ros2 run yildiz_py yildiz_node
```

Farklı bir `kenar` parametresi ile çalıştırma:

```bash
ros2 run yildiz_py yildiz_node --ros-args -p kenar:=3.0
```

## Turtlesim Ekran Görüntüsü

![Turtlesim 5 Köşeli Yıldız](images/turtlesim.png)
