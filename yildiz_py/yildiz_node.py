#!/usr/bin/env python3
"""Turtlesim ile 5 koseli yildiz cizen ROS 2 dugumu."""

import math
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from std_srvs.srv import Empty

try:
    from turtlesim_msgs.msg import Pose
except ImportError:
    from turtlesim.msg import Pose


class YildizNode(Node):
    """Kaplumbagayi (3.0, 3.0) noktasina goturup 5 koseli yildiz cizen dugum."""

    def __init__(self):
        super().__init__('yildiz_node')

        # Kenar uzunlugu parametresi (varsayilan: 4.0)
        self.declare_parameter('kenar', 4.0)

        self.pose = None
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.sub = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10
        )
        self.clear_client = self.create_client(Empty, '/clear')

        self.get_logger().info('yildiz_node baslatildi.')

    def pose_callback(self, msg: Pose):
        """Guncel kaplumbaga konumunu kaydeder."""
        self.pose = msg

    @staticmethod
    def normalize_angle(angle: float) -> float:
        """Aciyi [-pi, pi] araligina normalize eder."""
        return math.atan2(math.sin(angle), math.cos(angle))

    def wait_for_pose(self):
        """Ilk pose mesaji gelene kadar bekler."""
        if self.pose is None:
            self.get_logger().info('/turtle1/pose verisi bekleniyor...')
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    def stop(self):
        """Kaplumbagayi durdurur ve pose guncellemesini bekler."""
        self.pub.publish(Twist())
        for _ in range(5):
            rclpy.spin_once(self, timeout_sec=0.02)

    def go_to_goal(self, goal_x: float, goal_y: float, tolerance: float = 0.015):
        """Kaplumbagayi hedef (goal_x, goal_y) noktasina goturur."""
        self.wait_for_pose()
        self.get_logger().info(
            f'go_to_goal: ({goal_x:.2f}, {goal_y:.2f}) noktasina gidiliyor...'
        )

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.01)
            dx = goal_x - self.pose.x
            dy = goal_y - self.pose.y
            distance = math.hypot(dx, dy)

            if distance <= tolerance:
                break

            target_theta = math.atan2(dy, dx)
            angle_diff = self.normalize_angle(target_theta - self.pose.theta)

            cmd = Twist()
            if abs(angle_diff) > 0.15:
                speed = max(0.05, min(2.0, 3.0 * abs(angle_diff)))
                cmd.angular.z = speed if angle_diff > 0.0 else -speed
            else:
                cmd.linear.x = max(0.05, min(2.0, 1.5 * distance))
                cmd.angular.z = max(-2.0, min(2.0, 4.0 * angle_diff))

            self.pub.publish(cmd)

        self.stop()
        self.get_logger().info(
            f'Hedefe ulasildi -> x: {self.pose.x:.2f}, y: {self.pose.y:.2f}'
        )

    def set_orientation(self, target_deg: float, tolerance: float = 0.002):
        """Kaplumbaganin yonunu verilen dereceye (target_deg) ayarlar."""
        self.wait_for_pose()
        target_rad = math.radians(target_deg)
        self.get_logger().info(f'Yon {target_deg:.1f} derece yapiliyor...')

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.01)
            angle_diff = self.normalize_angle(target_rad - self.pose.theta)

            if abs(angle_diff) <= tolerance:
                break

            cmd = Twist()
            speed = max(0.02, min(2.0, 3.0 * abs(angle_diff)))
            cmd.angular.z = speed if angle_diff > 0.0 else -speed
            self.pub.publish(cmd)

        self.stop()
        self.get_logger().info(
            f'Yon ayarlandi -> theta: {math.degrees(self.pose.theta):.2f} derece'
        )

    def call_clear(self):
        """Bonus: Cizime baslamadan once /clear servisini cagirir."""
        self.get_logger().info('/clear servisi bekleniyor...')
        if not self.clear_client.wait_for_service(timeout_sec=3.0):
            self.get_logger().warn('/clear servisi bulunamadi, devam ediliyor.')
            return

        req = Empty.Request()
        future = self.clear_client.call_async(req)
        rclpy.spin_until_future_complete(self, future, timeout_sec=3.0)
        time.sleep(0.1)
        for _ in range(3):
            rclpy.spin_once(self, timeout_sec=0.02)
        self.get_logger().info('Ekran temizlendi (/clear servisi cagrildi).')

    def move_straight(self, distance: float, tolerance: float = 0.005):
        """Kaplumbagayi belirtilen mesafe kadar duz ileri goturur."""
        self.wait_for_pose()
        start_x = self.pose.x
        start_y = self.pose.y

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.01)
            traveled = math.hypot(self.pose.x - start_x, self.pose.y - start_y)
            remaining = distance - traveled

            if remaining <= tolerance:
                break

            cmd = Twist()
            cmd.linear.x = max(0.03, min(2.0, 2.0 * remaining))
            self.pub.publish(cmd)

        self.stop()

    def rotate_left(self, angle_deg: float, tolerance: float = 0.002):
        """Kaplumbagayi verilen derece kadar sola (pozitif yonde) dondurur."""
        self.wait_for_pose()
        target_rad = math.radians(angle_deg)
        turned = 0.0
        prev_theta = self.pose.theta

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.01)
            delta = self.normalize_angle(self.pose.theta - prev_theta)
            prev_theta = self.pose.theta
            turned += delta
            remaining = target_rad - turned

            if abs(remaining) <= tolerance:
                break

            cmd = Twist()
            speed = max(0.02, min(1.8, 3.0 * abs(remaining)))
            cmd.angular.z = speed if remaining > 0.0 else -speed
            self.pub.publish(cmd)

        self.stop()

    def draw_star(self):
        """Baslangic noktasina gider, ekrani temizler ve 5 koseli yildiz cizer."""
        kenar = float(self.get_parameter('kenar').value)
        if kenar <= 0.0:
            self.get_logger().error(
                f'Gecersiz kenar uzunlugu ({kenar}). Pozitif bir deger girin.'
            )
            return

        # 1. Baslangic: go_to_goal ile (3.0, 3.0) noktasina git ve yonu 0 derece yap
        self.go_to_goal(3.0, 3.0)
        self.set_orientation(0.0)

        # 2. Bonus: Cizime baslamadan once /clear servisini cagir
        self.call_clear()

        # 3. Yildiz: 5 kez kenar birim ileri git ve 144 derece sola don
        self.get_logger().info(
            f'5 koseli yildiz cizimi basliyor (kenar = {kenar:.2f})...'
        )
        for i in range(5):
            self.get_logger().info(
                f'Adim {i + 1}/5: {kenar:.2f} birim ileri, 144 derece sola don'
            )
            self.move_straight(kenar)
            self.rotate_left(144.0)

        self.get_logger().info(
            f'Yildiz cizimi tamamlandi! Son konum -> '
            f'x: {self.pose.x:.2f}, y: {self.pose.y:.2f}, '
            f'theta: {math.degrees(self.pose.theta):.2f} derece'
        )


def main(args=None):
    rclpy.init(args=args)
    node = YildizNode()
    try:
        node.draw_star()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
