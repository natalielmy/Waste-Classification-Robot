#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
from ultralytics import YOLO

bridge = CvBridge()
model = YOLO('/home/mustar/waste_sorting_robot/src/my_smart_robot/scripts/best.pt')  

pub = None

def image_callback(msg):
    global pub
    try:
        cv_image = bridge.imgmsg_to_cv2(msg, 'bgr8')
        results = model(cv_image)[0]
        classes = results.names
        if results.boxes:
            class_id = int(results.boxes.cls[0])
            detected_class = classes[class_id]
            pub.publish(detected_class)
            rospy.loginfo(f"[YOLO] Detected: {detected_class}")
    except Exception as e:
        rospy.logwarn(f"[YOLO] Error: {e}")

if __name__ == '__main__':
    rospy.init_node('object_detector')
    pub = rospy.Publisher('/detected_object', String, queue_size=1)
    rospy.Subscriber('/usb_cam/image_raw', Image, image_callback)
    rospy.loginfo("[YOLO] Object Detector Node Started")
    rospy.spin()
