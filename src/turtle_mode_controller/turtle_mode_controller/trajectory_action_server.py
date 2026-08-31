import math

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

from turtle_mode_interfaces.action import Trajectory
from std_msgs.msg import String


def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


class TrajectoryActionServer(Node):

    def __init__(self):
        super().__init__('trajectory_action_server')

        self.pose_ = None
        self.cmd_pub_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.mode_pub_ = self.create_publisher(String, '/turtle_mode/current_mode', 10)
        self.pose_sub_ = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)

        self._action_server = ActionServer(
            self,
            Trajectory,
            'trajectory',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=ReentrantCallbackGroup())

        self.get_logger().info('Action server "trajectory" listo.')

    def pose_callback(self, msg):
        self.pose_ = msg

    def goal_callback(self, goal_request):
        if len(goal_request.x) < 1 or len(goal_request.x) != len(goal_request.y):
            self.get_logger().warn('Listas x/y invalidas: deben tener el mismo tamano y al menos 1 punto.')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Solicitud de cancelacion de trayectoria recibida.')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        mode_msg = String()
        mode_msg.data = 'trajectory'
        self.mode_pub_.publish(mode_msg)

        self.get_logger().info('Ejecutando modo TRAYECTORIA...')

        xs = goal_handle.request.x
        ys = goal_handle.request.y

        k_linear = 1.5
        k_angular = 6.0
        distance_tolerance = 0.15

        feedback_msg = Trajectory.Feedback()

        for idx in range(len(xs)):
            goal_x = xs[idx]
            goal_y = ys[idx]

            while rclpy.ok():
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    self.get_logger().info(f'Trayectoria cancelada antes del punto {idx}.')
                    self.cmd_pub_.publish(Twist())
                    result = Trajectory.Result()
                    mode_msg2 = String()
                    mode_msg2.data = 'manual'
                    self.mode_pub_.publish(mode_msg2)
                    result.success = False
                    result.message = f'Trayectoria cancelada antes de llegar al punto {idx}.'
                    return result

                if self.pose_ is None:
                    continue

                dx = goal_x - self.pose_.x
                dy = goal_y - self.pose_.y
                distance = math.sqrt(dx ** 2 + dy ** 2)

                if distance < distance_tolerance:
                    self.cmd_pub_.publish(Twist())
                    self.get_logger().info(f'Punto {idx} alcanzado.')
                    break

                angle_to_goal = math.atan2(dy, dx)
                angle_error = normalize_angle(angle_to_goal - self.pose_.theta)

                twist = Twist()
                twist.linear.x = min(k_linear * distance, 2.0)
                twist.angular.z = k_angular * angle_error
                self.cmd_pub_.publish(twist)

                feedback_msg.current_point = idx
                feedback_msg.distance_remaining = distance
                goal_handle.publish_feedback(feedback_msg)

        self.cmd_pub_.publish(Twist())
        goal_handle.succeed()

        mode_msg3 = String()
        mode_msg3.data = 'manual'
        self.mode_pub_.publish(mode_msg3)

        self.get_logger().info('Trayectoria completa. Volviendo a modo manual.')
        result = Trajectory.Result()
        result.success = True
        result.message = 'Trayectoria completa. Modo manual activo.'
        return result


def main(args=None):
    rclpy.init(args=args)
    node = TrajectoryActionServer()
    executor = MultiThreadedExecutor()
    rclpy.spin(node, executor=executor)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
