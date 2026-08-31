import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtle_mode_interfaces.srv import SetManualMode
from std_msgs.msg import String


class ManualModeServer(Node):

    def __init__(self):
        super().__init__('manual_mode_server')
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.mode_pub_ = self.create_publisher(String, '/turtle_mode/current_mode', 10)
        self.srv = self.create_service(
            SetManualMode, 'set_manual_mode', self.set_manual_mode_callback)
        self.get_logger().info('Servicio set_manual_mode listo.')

    def set_manual_mode_callback(self, request, response):
        # Detenemos cualquier movimiento previo que la tortuga tuviera
        mode_msg = String()
        mode_msg.data = 'manual'
        self.mode_pub_.publish(mode_msg)

        stop_twist = Twist()
        self.publisher_.publish(stop_twist)

        self.get_logger().info('Modo MANUAL activado.')
        response.success = True
        response.message = 'Modo manual activo. Use teleop_key o rqt para mover la tortuga.'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = ManualModeServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
