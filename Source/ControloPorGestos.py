import cv2

AREA_MINIMA = 3000 #Ignora ruído
def abrir_camara(indice=0):
    #Abre a Câmara
    cam = cv2.VideoCapture(indice)
    
    if not cam.isOpened():
        raise SystemExit("Não foi possível abrir a Câmara.")
    return cam

def Espelho(frame):
    #Resolve o espelhar da camara
    frame = cv2.flip(frame, 1)
    desfocado = cv2.GaussianBlur(frame, (21, 21), 0)
    return frame, desfocado

def detetar_movimento(frame2, desfocado):
    #Compara o frame atual com o anterior.
    #Devolve o retângulo da maior zona em movimento.

    dif = cv2.absdiff(frame2, desfocado)
    dif = dif.max(axis=2)
    _, mascara = cv2.threshold(dif, 25, 255, cv2.THRESH_BINARY)
    mascara = cv2.dilate(mascara, None, iterations=2)
 
    contornos, _ = cv2.findContours(
        mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    contornos = [c for c in contornos if cv2.contourArea(c) > AREA_MINIMA]
 
    if not contornos:
        return None
    maior = max(contornos, key=cv2.contourArea)
    return cv2.boundingRect(maior)

def desenhar_movimento(frame, retangulo):
    #Desenha a caixa e o ponto no centro.
    x, y, w, h = retangulo
    centro = (x + w // 2, y + h // 2)
 
    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    cv2.circle(frame, centro, 5, (0, 255, 255), -1)
 
    return centro
 
def main():
    cam = abrir_camara()
    frame2 = None
 
    while True:
        ok, frame = cam.read()
        if not ok:
            break
        
        frame, desfocado = Espelho(frame)
        
        if frame2 is not None:
            retangulo = detetar_movimento(frame2, desfocado)
            if retangulo is not None:
                centro = desenhar_movimento(frame, retangulo)
        frame2 = desfocado
 
        cv2.imshow("ControloPorGestos", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
 
    cam.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()