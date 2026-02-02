#include "geometry_msgs/msg/point_stamped.hpp"
#include "geometry_msgs/msg/pose_with_covariance_stamped.hpp"
#include "rclcpp/rclcpp.hpp"

/* This example creates a subclass of Node and uses std::bind() to register a
 * member function as a callback from the timer. */

class InitialPosePublisher : public rclcpp::Node {
public:
  InitialPosePublisher() : Node("initial_pose_pub_node") {

    publisher_ =
        this->create_publisher<geometry_msgs::msg::PoseWithCovarianceStamped>(
            "/initialpose", 1);

    subscription_ = this->create_subscription<geometry_msgs::msg::PointStamped>(
        "/clicked_point", 1,
        std::bind(&InitialPosePublisher::callback, this,
                  std::placeholders::_1));
  }

private:
  void callback(const geometry_msgs::msg::PointStamped::SharedPtr msg) {
    // to print the info
    RCLCPP_INFO(this->get_logger(), "Received Data: X=%f Y=%f", msg->point.x,
                msg->point.y);

    publish_initial_pose(msg->point.x, msg->point.y);
  }

  void publish_initial_pose(double x, double y) {

    // create the new variable
    geometry_msgs::msg::PoseWithCovarianceStamped pose_msg;

    // set the header, frame + time
    pose_msg.header.frame_id = "map";
    pose_msg.header.stamp = this->get_clock()->now();

    pose_msg.pose.pose.position.x = x;
    pose_msg.pose.pose.position.y = y;

    RCLCPP_INFO(this->get_logger(), "Publishing Initial Pose: X=%f Y=%f", x, y);

    publisher_->publish(pose_msg);
  }

  rclcpp::Publisher<geometry_msgs::msg::PoseWithCovarianceStamped>::SharedPtr
      publisher_;

  rclcpp::Subscription<geometry_msgs::msg::PointStamped>::SharedPtr
      subscription_;
};

int main(int argc, char *argv[]) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<InitialPosePublisher>());
  rclcpp::shutdown();
  return 0;
}