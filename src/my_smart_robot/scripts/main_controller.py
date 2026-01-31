#!/usr/bin/env python3
import rospy
from std_msgs.msg import String, Bool
from gtts import gTTS
import subprocess

class SmartRobot:
    def __init__(self):
        rospy.init_node('main_controller')
        rospy.Subscriber('/human_detected', Bool, self.human_cb)
        rospy.Subscriber('/detected_object', String, self.object_cb)
        rospy.Subscriber('/user_query', String, self.query_cb)
        self.object_class = None
        self.last_spoken_object=None
        self.human_detected = False
        self.awaiting=False

    def speak(self, text):
        rospy.loginfo(f"Robot says: {text}")
        tts = gTTS(text=text, lang='en')
        tts.save("response.mp3")
        subprocess.run(["mpg123", "response.mp3"])

    def human_cb(self, msg):
        if msg.data and not self.human_detected:
            self.human_detected = True
            self.speak("Hello! Please place the item in front of me.")
            rospy.loginfo("Launching object detector...")
            try:
                self.object_process = subprocess.Popen(
                    ['rosrun', 'my_smart_robot', 'object_detector.py']
                )
                self.speech_process = subprocess.Popen(
                    ['rosrun', 'my_smart_robot', 'speech_handler.py']
                )
                rospy.loginfo("object detector launched")
                rospy.loginfo("speech handler launched")
            except Exception as e:
                rospy.logerr(f"Failed to launch object_detector: {e}")
                rospy.logerr(f"Failed to launch speech_handler: {e}")

    def get_bin_color(self, category):
        BIN_COLORS = {
            "plastic": "orange",
            "metal": "orange",
            "paper": "blue",
            "glass": "brown",
            "organic": "green",
        }
        return BIN_COLORS.get(category.lower(), "unknown")
    
    def object_cb(self, msg):
        detected = msg.data.strip().lower()
        # if detected in ["unknown", "none", "background", "person", "face"]:
        if detected in ["unknown", "none"]:
            rospy.loginfo("Ignoring human or irrelevant detection.")
            self.speak("No object is detected.")
            return

        rospy.loginfo(f"[object_cb] Received object: {detected}")
        
        if self.human_detected and detected != self.last_spoken_object:
            bin_color = self.get_bin_color(detected)
            self.speak(f"This is a {detected}. Please place it in the {bin_color} bin.")
            self.last_spoken_object = detected
            self.object_class = detected
            self.awaiting=True
            rospy.sleep(3)
            detected = None
            self.awaiting=False
           
    def query_cb(self, msg):
        rospy.loginfo(f"[Query CB] Heard: {msg.data}")
        query = msg.data.lower()

        if not self.object_class:
            self.speak("I have not detected any object yet.")
            return

        category_detected = self.object_class  
        category_speak = ""

        if category_speak in query: 
            bin_color = self.get_bin_color(category_detected)
            self.speak(f"Yes, it's {category_speak}." if category_speak == category_detected else f"No, it's {category_detected}.")
            self.speak(f"Please place it in the {bin_color} bin.")


        elif "what" in query and ("category" in query or "type" in query or "kind" in query):
            bin_color = self.get_bin_color(category_detected)
            self.speak(f"This item is classified as {category_detected}. Please place it in the {bin_color} bin.")

        else: 
            bin_color = self.get_bin_color(category_detected)
            self.speak(f"This is a {category_detected}. Please place it in the {bin_color} bin.")
       
        self.speak("Thank you for sorting the item.")
        self.object_class = None  # reset after answering
        self.last_spoken_object = None
        self.awaiting=False

if __name__ == '__main__':
    SmartRobot()
    rospy.spin()
