from PIL import Image
import cv2

def check_resolution(path):

    try:
        img = Image.open(path)
        w, h = img.size

        if min(w, h) < 512:
            return False

        return True

    except:
        return False


def blur_check(path):

    try:
        img = cv2.imread(path)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        variance = cv2.Laplacian(gray, cv2.CV_64F).var()

        if variance < 100:
            return False

        return True

    except:
        return False