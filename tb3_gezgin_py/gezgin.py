#!/usr/bin/env python3
"""TurtleBot3 ile harita uzerinde bes noktaya sirayla gezinme dugumu (Nav2)."""

import math
import os

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from rclpy.duration import Duration
from rclpy.parameter import Parameter
import yaml


def varsayilan_noktalari_yukle() -> dict:
    """Paketin config/noktalar.yaml dosyasindan varsayilan noktalari okur."""
    params_path = os.path.join(
        get_package_share_directory('tb3_gezgin_py'),
        'config',
        'noktalar.yaml',
    )
    if not os.path.exists(params_path):
        return {
            'baslangic': [-2.0, -0.5, 0.0],
            'nokta_1': [-0.55, -0.55, 0.0],
            'nokta_2': [0.55, -0.55, 0.78],
            'nokta_3': [1.70, 0.50, 1.57],
            'nokta_4': [0.55, 0.55, 3.14],
            'nokta_5': [-0.55, 0.55, -1.57],
        }

    with open(params_path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f) or {}

    if '/**' in data and 'ros__parameters' in data['/**']:
        return data['/**']['ros__parameters']
    if 'gezgin' in data and 'ros__parameters' in data['gezgin']:
        return data['gezgin']['ros__parameters']
    return data.get('ros__parameters', {})


def pose_olustur(navigator: BasicNavigator, x: float, y: float, yaw: float) -> PoseStamped:
    """(x, y, yaw) degerlerinden map cercevesinde PoseStamped mesaji uretir."""
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.position.z = 0.0
    pose.pose.orientation.x = 0.0
    pose.pose.orientation.y = 0.0
    pose.pose.orientation.z = math.sin(float(yaw) / 2.0)
    pose.pose.orientation.w = math.cos(float(yaw) / 2.0)
    return pose


def main(args=None):
    rclpy.init(args=args)
    navigator = BasicNavigator('gezgin')

    # Gazebo /clock yayini varsa sim_time parametresini otomatik etkinlestir
    topics = [name for name, _ in navigator.get_topic_names_and_types()]
    if '/clock' in topics and not navigator.get_parameter('use_sim_time').value:
        navigator.set_parameters([Parameter('use_sim_time', Parameter.Type.BOOL, True)])
    for _ in range(10):
        rclpy.spin_once(navigator, timeout_sec=0.1)

    varsayilanlar = varsayilan_noktalari_yukle()
    param_isimleri = ['baslangic', 'nokta_1', 'nokta_2', 'nokta_3', 'nokta_4', 'nokta_5']
    for isim in param_isimleri:
        varsayilan_deger = [float(v) for v in varsayilanlar.get(isim, [0.0, 0.0, 0.0])]
        navigator.declare_parameter(isim, varsayilan_deger)

    baslangic = [float(v) for v in navigator.get_parameter('baslangic').value]
    noktalar = [
        [float(v) for v in navigator.get_parameter(f'nokta_{i}').value]
        for i in range(1, 6)
    ]

    navigator.get_logger().info(
        f'Baslangic pozu ayarlaniyor -> '
        f'x={baslangic[0]:.2f}, y={baslangic[1]:.2f}, yaw={baslangic[2]:.2f} rad'
    )
    initial_pose = pose_olustur(navigator, baslangic[0], baslangic[1], baslangic[2])
    navigator.setInitialPose(initial_pose)

    navigator.get_logger().info('Nav2 aktif olana kadar bekleniyor...')
    navigator.waitUntilNav2Active()
    navigator.get_logger().info('Nav2 aktif! 5 noktaya gezinme basliyor.')

    basarili_sayisi = 0
    sonuclar = []

    for i, (x, y, yaw) in enumerate(noktalar, start=1):
        goal_pose = pose_olustur(navigator, x, y, yaw)
        navigator.get_logger().info(
            f'[Nokta {i}/5] Hedefe gidiliyor -> x={x:.2f}, y={y:.2f}, yaw={yaw:.2f} rad'
        )
        navigator.goToPose(goal_pose)

        sayac = 0
        while not navigator.isTaskComplete():
            sayac += 1
            feedback = navigator.getFeedback()
            if feedback and sayac % 30 == 0:
                kalan = feedback.distance_remaining
                gecen = Duration.from_msg(feedback.navigation_time).nanoseconds / 1e9
                navigator.get_logger().info(
                    f'[Nokta {i}/5] Kalan mesafe: {kalan:.2f} m (gecen sure: {gecen:.1f} s)'
                )

        # Bonus: Her noktaya varis sonucunu ekrana yazdir
        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            basarili_sayisi += 1
            durum = 'BASARILI (SUCCEEDED)'
            navigator.get_logger().info(
                f'[Nokta {i}/5] SONUC: {durum} -> ({x:.2f}, {y:.2f}) noktasina ulasildi!'
            )
        elif result == TaskResult.CANCELED:
            durum = 'IPTAL EDILDI (CANCELED)'
            navigator.get_logger().warn(f'[Nokta {i}/5] SONUC: {durum}')
        elif result == TaskResult.FAILED:
            durum = 'BASARISIZ (FAILED)'
            navigator.get_logger().error(f'[Nokta {i}/5] SONUC: {durum}')
        else:
            durum = f'BILINMEYEN ({result})'
            navigator.get_logger().warn(f'[Nokta {i}/5] SONUC: {durum}')

        sonuclar.append((i, x, y, durum))

    navigator.get_logger().info('--- OZET ---')
    for i, x, y, durum in sonuclar:
        navigator.get_logger().info(f'Nokta {i} ({x:.2f}, {y:.2f}): {durum}')
    navigator.get_logger().info(f'Toplam sonuc: {basarili_sayisi}/5 nokta tamamlandi.')

    navigator.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == '__main__':
    main()
