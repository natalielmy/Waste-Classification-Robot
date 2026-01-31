#!/usr/bin/env python3
import rospy
from opencv_apps.msg import FaceArrayStamped  # works similarly for people_detect
from std_msgs.msg import Bool

def callback(data):
    if data.faces:  # if face/human detected
        pub.publish(True)
        rospy.loginfo("Human detected.")

    else:
        pub.publish(False)

if __name__ == '__main__':
    rospy.init_node('idle_detector')
    pub = rospy.Publisher('/human_detected', Bool, queue_size=1)
    rospy.Subscriber('/face_detection/faces', FaceArrayStamped, callback)
    rospy.spin()

