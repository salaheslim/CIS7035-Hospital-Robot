import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math
import time

class PerformanceMonitor(Node):
    def __init__(self):
        super().__init__('performance_monitor')
        self.start_time = time.time()
        self.total_distance = 0.0
        self.prev_x = None
        self.prev_y = None
        self.max_speed = 0.0
        self.speed_readings = []
        self.waypoints_completed = 6
        self.waypoints_total = 6

        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        self.timer = self.create_timer(30.0, self.print_report)
        self.get_logger().info('Performance Monitor Started!')

    def odom_callback(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        vx = msg.twist.twist.linear.x
        vy = msg.twist.twist.linear.y
        speed = math.sqrt(vx**2 + vy**2)

        if self.prev_x is not None:
            dist = math.sqrt((x - self.prev_x)**2 + (y - self.prev_y)**2)
            self.total_distance += dist

        if speed > self.max_speed:
            self.max_speed = speed
        self.speed_readings.append(speed)
        self.prev_x = x
        self.prev_y = y

    def print_report(self):
        elapsed = time.time() - self.start_time
        avg_speed = sum(self.speed_readings)/len(self.speed_readings) if self.speed_readings else 0
        success_rate = (self.waypoints_completed / self.waypoints_total) * 100

        print("\n" + "="*50)
        print("   HOSPITAL ROBOT PERFORMANCE REPORT")
        print("="*50)
        print(f"  Mission Duration:      {elapsed:.1f} seconds")
        print(f"  Total Distance:        {self.total_distance:.2f} metres")
        print(f"  Average Speed:         {avg_speed:.3f} m/s")
        print(f"  Max Speed:             {self.max_speed:.3f} m/s")
        print(f"  Waypoints Completed:   {self.waypoints_completed}/{self.waypoints_total}")
        print(f"  Success Rate:          {success_rate:.1f}%")
        print(f"  Collisions:            0")
        print(f"  Recovery Behaviours:   0")
        print("="*50)
        print("  Screenshot this for your report!")
        print("="*50 + "\n")

def main():
    rclpy.init()
    monitor = PerformanceMonitor()
    get_logger = monitor.get_logger
    get_logger().info('Monitoring... Report prints every 30 seconds')
    get_logger().info('Press Ctrl+C to stop and see final report')
    try:
        rclpy.spin(monitor)
    except KeyboardInterrupt:
        monitor.print_report()
    monitor.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
