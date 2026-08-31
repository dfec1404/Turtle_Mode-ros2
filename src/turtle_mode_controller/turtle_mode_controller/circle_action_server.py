import math
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

from turtle_mode_interfaces.action import Circle
from std_msgs.msg import String


class CircleActionServer(Node):

    def __init__(self):
        super().__init__('circle_action_server')

        self.pose_ = None
        self.cmd_pub_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.mode_pub_ = self.create_publisher(String, '/turtle_mode/current_mode', 10)
        self.pose_sub_ = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)

        self._action_server = ActionServer(
            self,
            Circle,
            'circle',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=ReentrantCallbackGroup())

        self.get_logger().info('Action server "circle" listo.')

    def pose_callback(self, msg):
        self.pose_ = msg

    def goal_callback(self, goal_request):
        if goal_request.direction not in ('cw', 'ccw'):
            self.get_logger().warn('Direccion invalida, debe ser "cw" o "ccw".')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Solicitud de cancelacion del circulo recibida.')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        mode_msg = String()
        mode_msg.data = 'circle'
        self.mode_pub_.publish(mode_msg)

        self.get_logger().info('Ejecutando modo CIRCULO...')

        direction = goal_handle.request.direction
        angular_sign = 1.0 if direction == 'ccw' else -1.0

        linear_speed = 1.5
        angular_speed = 1.0 * angular_sign

        feedback_msg = Circle.Feedback()

        while rclpy.ok():
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                mode_msg2 = String()
                mode_msg2.data = 'manual'
                self.mode_pub_.publish(mode_msg2)

                self.get_logger().info('Modo CIRCULO cancelado.')
                stop = Twist()
                self.cmd_pub_.publish(stop)
                result = Circle.Result()
                result.success = True
                result.message = 'Modo circulo cancelado por el usuario.'
                return result

            twist = Twist()
            twist.linear.x = linear_speed
            twist.angular.z = angular_speed
            self.cmd_pub_.publish(twist)

            if self.pose_ is not None:
                feedback_msg.x = self.pose_.x
                feedback_msg.y = self.pose_.y
                feedback_msg.theta = self.pose_.theta
                goal_handle.publish_feedback(feedback_msg)

            time.sleep(0.1)

        result = Circle.Result()
        result.success = False
        result.message = 'Nodo detenido.'
        return result


def main(args=None):
    rclpy.init(args=args)
    node = CircleActionServer()
    executor = MultiThreadedExecutor()
    rclpy.spin(node, executor=executor)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
