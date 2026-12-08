import cv2


def open_camera():
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam")

    return camera


def main():
    camera = open_camera()

    while True:
        success, frame = camera.read()

        if not success:
            print("Could not read from webcam")
            break

        frame = cv2.flip(frame, 1)
        cv2.imshow("AdaptDrive - Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
