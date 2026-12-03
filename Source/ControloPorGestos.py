import cv2
import numpy as np

AREA_MINIMA = 3000 #Ignora ruído
DIRECAO_MINIMA = 40 #Pixeis minimos para uma deslocação ter a sua direção

def abrir_camara(indice=0):
    #Abre a Câmara
    cam = cv2.VideoCapture(indice)
    
    if not cam.isOpened():
        raise SystemExit("Não foi possível abrir a Câmara.")
    return cam

def espelho(frame):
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

def calcular_direcao(centro, centro2):
    #compara o centro atual com o anterior e devolve a direção
    if centro is None or centro2 is None:
        return None
 
    dx = centro[0] - centro2[0]
    dy = centro[1] - centro2[1]
 
    if abs(dx) < DIRECAO_MINIMA and abs(dy) < DIRECAO_MINIMA:
        return None
 
    if abs(dx) > abs(dy):
        return "DIREITA" if dx > 0 else "ESQUERDA"
    return "BAIXO" if dy > 0 else "CIMA"

def carregar_detetor_faces():
    #Usa o ficheiro de faces que já vem com o OpenCV
    caminho = r"C:\Users\joao_\.src\Projeto-Individual-85273\Models\haarcascade_frontalface_default.xml"
    detetor = cv2.CascadeClassifier(caminho)
 
    if detetor.empty():
        raise SystemExit("Não foi possível carregar o detetor de faces.")
    return detetor
 
def detetar_faces(detetor, frame):
    #Devolve a lista de faces encontradas (cada uma é x, y, w, h).
    cinza = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return detetor.detectMultiScale(
        cinza, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80)
    )
 
def desenhar_faces(frame, faces):
    #Desenha um retângulo à volta de cada face.
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
    
def ultima_direcao(frame, direcao):
    #Escreve a ultima direçã detetada no ecrã
    if direcao is None:
        return
    cv2.putText(frame, direcao, (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    
def mostrar_estado(frame, ativo):
    #Mostra no fundo do ecrã se os comandos estão ativos ou bloqueados.
    if ativo:
        texto, cor = "ATIVO", (0, 200, 0)
    else:
        texto, cor = "PAUSADO - sem face", (0, 0, 255)
    cv2.putText(frame, texto, (10, frame.shape[0] - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, cor, 2)
    
def abrir_video():
    #Abre o ficheiro de vídeo
    caminho2 = r"Videos\video1.mp4"
    video = cv2.VideoCapture(caminho2)
 
    if not video.isOpened():
        raise SystemExit("Não foi possível abrir o vídeo.")
    return video
 
def criar_estado():
    #Tudo o que o leitor precisa de "lembrar"
    return {
        "a_reproduzir": True,
        "pausa_auto": False, #True se foi a falta de face que pausou
        "frame": None,       #último frame mostrado
        "painel_visivel": True
    }
 
def atualizar_video(video, estado):
    #Só lê um frame novo se estiver a reproduzir. Pausar = deixar de ler.
    if estado["a_reproduzir"] or estado["frame"] is None:
        ok, frame = video.read()
        if not ok:
            video.set(cv2.CAP_PROP_POS_FRAMES, 0) #chegou ao fim: volta ao início
            ok, frame = video.read()
        if ok:
            estado["frame"] = frame
    return estado["frame"]
 
def alternar_pausa(estado):
    estado["a_reproduzir"] = not estado["a_reproduzir"]
    estado["pausa_auto"] = False #quando és tu a decidir, a pausa automática deixa de mandar
 
def atualizar_pausa_automatica(estado, ativo):
    #Sem face pausa; quando a face volta, retoma (só se foi a face que pausou).
    if not ativo and estado["a_reproduzir"]:
        estado["a_reproduzir"] = False
        estado["pausa_auto"] = True
    elif ativo and estado["pausa_auto"]:
        estado["a_reproduzir"] = True
        estado["pausa_auto"] = False
        
def alternar_painel(estado):
    #Mostra o painel se estiver escondido e esconde se estiver visível.
    estado["painel_visivel"] = not estado["painel_visivel"]
 
def desenhar_painel(frame, estado):
    #Desenha o painel com o botão de play/pausa por cima do vídeo.
    if not estado["painel_visivel"]:
        return frame
 
    #Fundo semitransparente
    sobreposicao = frame.copy()
    cv2.rectangle(sobreposicao, (220, 240), (420, 318), (40, 40, 40), -1)
    frame = cv2.addWeighted(sobreposicao, 0.7, frame, 0.3, 0)
 
    #Botão redondo no centro do painel
    cx, cy = 320, 279
    branco = (255, 255, 255)
    cv2.circle(frame, (cx, cy), 28, branco, 2)
 
    if estado["a_reproduzir"]:
        #Ícone de pausa (duas barras): é o que o botão faz se carregares
        cv2.rectangle(frame, (cx - 10, cy - 12), (cx - 3, cy + 12), branco, -1)
        cv2.rectangle(frame, (cx + 3, cy - 12), (cx + 10, cy + 12), branco, -1)
    else:
        #Ícone de play (triângulo)
        triangulo = np.array([[cx - 8, cy - 13], [cx - 8, cy + 13], [cx + 13, cy]])
        cv2.fillPoly(frame, [triangulo], branco)
 
    return frame
 
def desenhar_leitor(frame, estado):
    #Põe uma barra de estado no fundo do vídeo.
    frame = cv2.resize(frame, (640, 360))
    frame = desenhar_painel(frame, estado)
    texto = "A REPRODUZIR" if estado["a_reproduzir"] else "PAUSADO"
    
 
    cv2.rectangle(frame, (0, 328), (640, 360), (0, 0, 0), -1)
    cv2.putText(frame, texto, (10, 351),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    return frame
    
def executar(direcao):
    #Teste de se a execução funcionaria
    if direcao == "DIREITA":
        print("Comando: avançar 15 segundos")
    elif direcao == "ESQUERDA":
        print("Comando: recuar 15 segundos")
    elif direcao == "CIMA":
        print("Comando: aumentar volume")
    elif direcao == "BAIXO":
        print("Comando: baixar volume")
    
def main():
    cam = abrir_camara()
    detetor_faces = carregar_detetor_faces()
    video = abrir_video()
    estado = criar_estado()
    frame2 = None
    centro2 = None
    direcao2 = None
    
    while True:
        ok, frame = cam.read()
        if not ok:
            break
        
        frame, desfocado = espelho(frame)
        
        faces = detetar_faces(detetor_faces, frame)
        desenhar_faces(frame, faces)
        ativo = len(faces) > 0
        atualizar_pausa_automatica(estado, ativo)
        
        if frame2 is not None:
            retangulo = detetar_movimento(frame2, desfocado)
            if retangulo is not None:
                centro = desenhar_movimento(frame, retangulo)
                
                direcao = calcular_direcao(centro, centro2)
                if direcao is not None and ativo:
                    executar(direcao)
                    direcao2 = direcao
                    
                centro2 = centro
            else:
                centro2 = None
        frame2 = desfocado

        ultima_direcao(frame, direcao2)
        mostrar_estado(frame, ativo)
        
        frame_video = atualizar_video(video, estado)
        cv2.imshow("Leitor", desenhar_leitor(frame_video, estado))
        cv2.imshow("ControloPorGestos", frame)
        
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
 
    cam.release()
    video.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()