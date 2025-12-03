import RPi.GPIO as GPIO
import time
import Adafruit_PCA9685
import cv2
import numpy as np

IN1 =24
IN2 =23
ENA =18

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(ENA, GPIO.OUT)

def motor_on():
	GPIO.output(IN1,GPIO.HIGH)
	GPIO.output(ENA,GPIO.HIGH)
	GPIO.output(IN2,GPIO.LOW)
def motor_off():
	GPIO.output(IN1, GPIO.LOW)
	GPIO.output(IN2,GPIO.LOW)
	GPIO.output(ENA,GPIO.LOW)
motor_off()
def set_servo_angle(channel,angle):
    angle=4096*((angle*11)‪+500)/20000‬
    pwm.set_pwm(channel,0,int(angle))
pwm = Adafruit_PCA9685.PCA9685(0x41)
pwm.set_pwm_freq(50)
	
def get_largest_green_center(mask):
    _, contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if len(contours) == 0:
        return None, 0

    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)

    M = cv2.moments(largest)
    if M["m00"] == 0:
        return None, area

    cx = int(M["m10"] / M["m00"])  # center x of the contour
    return cx, area

def shoot(x):
	set_servo_angle(1, ROTATION + x)
	time.sleep(.2) #time to reach rotation
	motor_on()
	time.sleep(.13) #shooting time
	motor_off()
	set_servo_angle(1, ROTATION)
	time.sleep(.15) #time to get back to default
	try:
	    targets.remove(x)
	    print("shot ", x)
	except:
	    print("shooting again ", x)
	for _ in range(3):
	    capR.read()    
	    

capR = cv2.VideoCapture(0)
# capL = cv2.VideoCapture(1) #needs fix
green_lower=np.array([40,50,70])
green_upper=np.array([90,255,255])
# capL.set(3, 640)
# capL.set(4, 480)
capR.set(3, 320)
capR.set(4, 240)
TOLERANCE = 20 # pixels allowed left/right before moving servo
ROTATION = 88
targets = [6,0,-6]
# Standard: 90, 150, 36
set_servo_angle(1,ROTATION)  # Rotation ( + is Left)
set_servo_angle(2,152)  # Top Tilt ( + is Up)
set_servo_angle(3,33)  # Bottom Tilt ( + is Up)


try:
    while True:  # Start camera and finding green
	ret,frame = capR.read()
	original = frame.copy()
	frame=cv2.GaussianBlur(frame,(5,5),0)
	hsv= cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
	mask=cv2.inRange(hsv,green_lower,green_upper) # might need to adjust for brightness
	mask=cv2.erode(mask,None,iterations=2)
	mask=cv2.dilate(mask,None,iterations=2)
	# mask=cv2.GaussianBlur(mask,(3,3),0)
	res=cv2.bitwise_and(frame,frame,mask=mask)
	cv2.imshow("original", frame)
	# cv2.imshow("mask", mask)
	cv2.imshow("res", res)
	# Find largest green object
	cx, area = get_largest_green_center(mask)

	frame_center = frame.shape[1] // 2     # middle of the image

	if cx is not None and area > 1000:
	    # --- Servo rotation control ---
	    error = cx - frame_center -20 # usingR camera
	    print(error)
	    if error < -TOLERANCE:
		shoot(6)  # turn left 
	    elif -TOLERANCE < error < TOLERANCE:
		shoot(0)   # shoot center
	    elif error > TOLERANCE:
		shoot(-6)   # turn right
	    if len(targets) == 1:
		time.sleep(.1)
		shoot(targets[0])
		targets = [6,0,-6]
		
	if cv2.waitKey(1) & 0xFF == ord('q'):
	    break
finally:
    motor_off()
    GPIO.cleanup()
    capR.release()
    cv2.destroyAllWindows()