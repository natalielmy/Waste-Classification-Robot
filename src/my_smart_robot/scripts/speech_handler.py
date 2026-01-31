#!/usr/bin/env python3
import rospy
import speech_recognition as sr
from std_msgs.msg import String

def recognize_speech():
    rospy.init_node('speech_handler')
    pub = rospy.Publisher('/user_query', String, queue_size=1)
    r = sr.Recognizer()
    mic = sr.Microphone()

    # Warm up the microphone once
    with mic as source:
        r.adjust_for_ambient_noise(source)

    rate = rospy.Rate(1)  # adjust this to control how often you listen

    while not rospy.is_shutdown():
        with mic as source:
            rospy.loginfo("Listening...")
            try:
                audio = r.listen(source, timeout=5, phrase_time_limit=5)
            except sr.WaitTimeoutError:
                rospy.loginfo("No speech detected within timeout.")
                rate.sleep()
                continue

        try:
            text = r.recognize_google(audio)
            rospy.loginfo(f"User said: {text}")
            pub.publish(text)
        except sr.UnknownValueError:
            rospy.loginfo("Could not understand audio")
        except sr.RequestError as e:
            rospy.loginfo(f"Recognition request failed: {e}")

        rate.sleep()

if __name__ == '__main__':
    try:
        recognize_speech()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("🔁 Node terminated by user.")


