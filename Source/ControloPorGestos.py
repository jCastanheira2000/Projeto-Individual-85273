import cv2


def abrir_camara(indice=0):
    #Abre a Câmara
    cam = cv2.VideoCapture(indice)
    if not cam.isOpened():
        raise SystemExit("Não foi possível abrir a Câmara.")
    return cam
 
 
def main():
    cam = abrir_camara()
 
    while True:
        ok, frame = cam.read()
        if not ok:
            break
 
        cv2.imshow("ControloPorGestos", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
 
    cam.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()