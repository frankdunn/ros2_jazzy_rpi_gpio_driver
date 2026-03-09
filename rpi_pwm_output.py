import rclpy
from rclpy.node import Node

from sensor_msgs.msg import JointState
from RPi import GPIO
import time


DEFAULT_PIN_A_PWM = 10
DEFAULT_PIN_A_REV = 9
DEFAULT_PIN_B_PWM = 8
DEFAULT_PIN_B_REV = 7
DEFAULT_PWM_FREQUENCY = 20  # Hz



class Rpi_pwm_output(Node):
    def __init__(self):
        super().__init__("rpi_pwm_output")

        # Declare and set parameters
        self.declare_parameter("motor_a_pwm_pin", DEFAULT_PIN_A_PWM)
        self.declare_parameter("motor_a_reverse_pin", DEFAULT_PIN_A_REV)
        self.declare_parameter("motor_b_pwm_pin", DEFAULT_PIN_B_PWM)
        self.declare_parameter("motor_b_reverse_pin", DEFAULT_PIN_B_REV)
        self.declare_parameter("pwm_frequency", DEFAULT_PWM_FREQUENCY)
        self.motor_a_pin_pwm = self.get_parameter("motor_a_pwm_pin").value
        self.motor_a_pin_rev = self.get_parameter("motor_a_reverse_pin").value
        self.motor_b_pin_pwm = self.get_parameter("motor_b_pwm_pin").value
        self.motor_b_pin_rev = self.get_parameter("motor_b_reverse_pin").value
        pwm_frequency = self.get_parameter("pwm_frequency").value
        

        # Set up motors
        self.get_logger().info("Setting up motor pins...")
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(self.motor_a_pin_pwm, GPIO.OUT)
        GPIO.setup(self.motor_a_pin_rev, GPIO.OUT)
        GPIO.setup(self.motor_b_pin_pwm, GPIO.OUT)
        GPIO.setup(self.motor_b_pin_rev, GPIO.OUT)
        self._motor_a_pwm = GPIO.PWM(self.motor_a_pin_pwm, pwm_frequency)
        self._motor_b_pwm = GPIO.PWM(self.motor_b_pin_pwm, pwm_frequency)
        self._motor_a_pwm.start(0)
        self._motor_b_pwm.start(0)
        

        self.get_logger().info("Subscribing to topics..???.")
        self.vel_sub_ = self.create_subscription(
            JointState,
            "joint_states",
            self._vel_callback,
            10
        )
        self.get_logger().info("Rpi_pwm_output init complete!???")

    def _vel_callback(self, msg: JointState):
        #self.get_logger().info(str(msg.velocity))
        vel_a = msg.velocity[0]
        vel_b = msg.velocity[1]
        
        
        # Motor A
        if vel_a > 0:
            GPIO.output(self.motor_a_pin_rev, GPIO.LOW)  # reset
            duty_a = abs(vel_a) 
        elif vel_a < 0:
            GPIO.output(self.motor_a_pin_rev, GPIO.HIGH)  # set
            duty_a = abs(vel_a) 
        else:
            duty_a = 0
        self._motor_a_pwm.ChangeDutyCycle(duty_a)
        
        # Motor B
        if vel_b > 0:
            GPIO.output(self.motor_b_pin_rev, GPIO.LOW)  # forward
            duty_b = abs(vel_b) 
        elif vel_b < 0:
            GPIO.output(self.motor_b_pin_rev, GPIO.HIGH)  # reverse
            duty_b = abs(vel_b) 
        else:
            duty_b = 0
        self._motor_b_pwm.ChangeDutyCycle(duty_b)
        
        self.get_logger().info(f"Setting motor A to {vel_b}% and motor B to {vel_b}%")
    


def main(args=None):
    rclpy.init(args=args)

    movement = Rpi_pwm_output()

    rclpy.spin(movement)

    movement.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
