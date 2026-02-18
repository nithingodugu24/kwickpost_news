from datetime import datetime
import pytz
from time import sleep

tz = pytz.timezone("Asia/Kolkata")
current_time = datetime.now(tz)
t1 = 1729864803
t2 = 1729866603
# print(int(current_time.timestamp()))
# print(datetime.fromtimestamp(int(current_time.timestamp())))
diff = t2 - t1
print((diff / 60))
print((diff / 60) / 60)


def storeInstagramPostTime():
    try:
        global lastUploads
        now = datetime.now(tz)
        if lastUploads["p2"] != None:
            lastUploads["p1"] = lastUploads["p2"]
        if lastUploads["p3"] != None:
            lastUploads["p2"] = lastUploads["p3"]
        lastUploads["p3"] = int(now.timestamp())
        print(lastUploads)
    except:
        pass


lastUploads = {"p1": None, "p2": None, "p3": None}


def check3TimeDifference():
    try:
        global lastUploads
        if not (all(lastUploads["p1"] and lastUploads["p2"] and lastUploads["p3"])):
            return True
        t1, t2, t3 = lastUploads["p1"], lastUploads["p2"], lastUploads["p3"]

        t1time = datetime.fromtimestamp(t1)
        t2time = datetime.fromtimestamp(t2)
        t3time = datetime.fromtimestamp(t3)

        if t3time.hour == t2time.hour and t2time.hour == t1time.hour:
            if int((t3 - t2) / 60) < 60 and int((t2 - t1) / 60) < 60:
                return False

        return True
    except:
        return True


def canPostMore():
    try:
        now = int(datetime.now(tz).timestamp())
        if lastUploads["p1"] == None:
            return True
        last = lastUploads["p1"]

        diff = now - last
        if (diff / 60) >= 60:
            return True
        return False
    except:
        return True


# print(check3TimeDifference())

storeInstagramPostTime()
sleep(3)
print(canPostMore())

storeInstagramPostTime()
sleep(4)
print(canPostMore())

storeInstagramPostTime()
print(canPostMore())

storeInstagramPostTime()
sleep(3)

lastUploads["p1"] = current_time.timestamp() - 60 * 60
print(canPostMore())
