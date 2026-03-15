import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import time

class HospitalDeliveryRobot(Node):
    def __init__(self):
        super().__init__('hospital_delivery_robot')
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.waypoints = [
            (-9.5,  5.5,  'Pharmacy'),
            (-4.5,  6.0,  'Ward A'),
            ( 3.5,  6.0,  'Ward B'),
            ( 3.5, -6.0,  'Ward C'),
            (-4.5, -5.5,  'Treatment Room'),
            ( 0.0,  0.0,  'Corridor - Home'),
        ]

    def send_goal(self, x, y, name):
        self.get_logger().info(f'Navigating to: {name} ({x}, {y})')
        goal = NavigateToPose.Goal()
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.orientation.w = 1.0
        goal.pose = pose
        self._client.wait_for_server()
        future = self._client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn(f'Goal rejected: {name}')
            return False
        self.get_logger().info(f'Goal accepted, travelling to {name}...')
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info(f'Arrived at {name}! Waiting 3 seconds...')
        time.sleep(3)
        return True

    def run_mission(self):
        self.get_logger().info('Hospital Delivery Mission Starting!')
        for x, y, name in self.waypoints:
            self.send_goal(x, y, name)
        self.get_logger().info('Mission Complete! All deliveries done.')

def main():
    rclpy.init()
    robot = HospitalDeliveryRobot()
    robot.run_mission()
    robot.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
