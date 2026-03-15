import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import threading
import time

class RobotAgent(Node):
    def __init__(self, robot_name, waypoints):
        super().__init__(f'{robot_name}_agent')
        self.robot_name = robot_name
        self.waypoints = waypoints
        self._client = ActionClient(
            self, NavigateToPose,
            f'/{robot_name}/navigate_to_pose'
        )

    def send_goal(self, x, y, name):
        self.get_logger().info(f'[{self.robot_name}] Going to {name}')
        goal = NavigateToPose.Goal()
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.orientation.w = 1.0
        goal.pose = pose
        self._client.wait_for_server(timeout_sec=10.0)
        future = self._client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn(f'[{self.robot_name}] Goal rejected!')
            return
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info(f'[{self.robot_name}] Arrived at {name}!')
        time.sleep(2)

    def run(self):
        for x, y, name in self.waypoints:
            self.send_goal(x, y, name)
        self.get_logger().info(f'[{self.robot_name}] Mission complete!')

def main():
    rclpy.init()

    # Each robot gets different delivery routes
    robot1 = RobotAgent('robot1', [
        (-9.5,  5.5, 'Pharmacy'),
        (-4.5,  6.0, 'Ward A'),
        ( 0.0,  0.0, 'Home'),
    ])
    robot2 = RobotAgent('robot2', [
        ( 3.5,  6.0, 'Ward B'),
        ( 3.5, -6.0, 'Ward C'),
        ( 0.0,  0.0, 'Home'),
    ])
    robot3 = RobotAgent('robot3', [
        (-4.5, -5.5, 'Treatment Room'),
        (-9.5, -5.0, 'Storage'),
        ( 0.0,  0.0, 'Home'),
    ])

    # Run all 3 robots simultaneously in separate threads
    print("=" * 50)
    print("  MULTI-ROBOT HOSPITAL DELIVERY MISSION")
    print("  Robot 1: Pharmacy + Ward A")
    print("  Robot 2: Ward B + Ward C")
    print("  Robot 3: Treatment Room + Storage")
    print("=" * 50)

    t1 = threading.Thread(target=robot1.run)
    t2 = threading.Thread(target=robot2.run)
    t3 = threading.Thread(target=robot3.run)

    t1.start()
    t2.start()
    t3.start()

    t1.join()
    t2.join()
    t3.join()

    print("=" * 50)
    print("  ALL ROBOTS COMPLETED THEIR MISSIONS!")
    print("=" * 50)

    robot1.destroy_node()
    robot2.destroy_node()
    robot3.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
