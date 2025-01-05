import cv2
from pyzbar.pyzbar import decode

# Captura de video
cam = cv2.VideoCapture(0)

# Nombre de pantalla
window_name = 'Entrada GuerrerosFit | Dev Xtroner'

usuarios = [
    {"rut" : "214547740", "nombre" : "Aaron", "estado": "activo", "imagen": "img-avatar.jpg"},
    {"rut" : "202002048", "nombre" : "Javiera", "estado": "activo", "imagen" : "img-avatar.jpg"},
    
]

mensaje = ""  
color_mensaje = (0, 255, 0)
imagen_usuario = None

# Configurar la ventana en pantalla completa
cv2.namedWindow(window_name, cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

while True:
    ret, frame = cam.read()
    if not ret:
        print ("Error al abrir la camara")
        break

    # Obtener el tamaño de la pantalla
    screen_width = cv2.getWindowImageRect(window_name)[2]
    screen_height = cv2.getWindowImageRect(window_name)[3]

    # Redimensionar el frame al tamaño de la pantalla
    frame = cv2.resize(frame, (screen_width, screen_height))

    # Escaneo de códigos QR
    for barcode in decode(frame):
        qr_data = barcode.data.decode('utf-8')  # Decodificar el contenido del QR
        print(f"QR detectado: {qr_data}")

        # Buscar usuario
        usuario = next((u for u in usuarios if u["rut"] == qr_data), None)
        if usuario:
            if usuario["estado"] == "activo":
                print(f"Acceso permitido para {usuario['nombre']}.")
                mensaje = f"Bienvenido {usuario['nombre'].upper()} a GuerrerosFit!"
                color_mensaje = (0, 255, 0)  # Verde 

            else:
                print(f"Acceso denegado para {usuario['nombre']}. Estado: {usuario['estado']}.")
                mensaje = "ACCESO DENEGADO. \nHable con el personal."
                color_mensaje = (0, 0, 255)  # Rojo

            # Cargar la imagen del usuario
            if usuario["imagen"]:
                imagen_usuario = cv2.imread(usuario["imagen"])
                if imagen_usuario is not None:
                    # Redimensionar la imagen a un tamaño adecuado
                    imagen_usuario = cv2.resize(imagen_usuario, (300, 300))

        else:
            print("Usuario no registrado.")
            mensaje = "Usuario no registrado. \nHable con el personal."
            color_mensaje = (0, 0, 255)  # Rojo 
            imagen_usuario = None

    if imagen_usuario is not None:
        img_height, img_width = imagen_usuario.shape[:2]
        x_offset = (screen_width - img_width) // 2
        y_offset = (screen_height - img_height) // 2 - 50
        frame[y_offset:y_offset + img_height, x_offset:x_offset + img_width] = imagen_usuario

    if mensaje:
        # Dividir el mensaje en líneas por el carácter "\n"
        lineas = mensaje.split("\n")
        text_y = y_offset + img_height + 80

        for i, linea in enumerate(lineas):
            # Calcular la posición horizontal para centrar cada línea
            text_size = cv2.getTextSize(linea, cv2.FONT_HERSHEY_COMPLEX, 1, 2)[0]
            text_x = (screen_width - text_size[0]) // 2
            # Dibujar cada línea de texto con un espacio vertical entre líneas
            cv2.putText(frame, linea, (text_x, text_y + i * 40), cv2.FONT_HERSHEY_COMPLEX, 1, color_mensaje, 2, cv2.LINE_AA)


    #Muestra la camara
    cv2.imshow(window_name, frame)

    #presiona q para salir de la camara
    if cv2.waitKey(1) == ord('q') or cv2.waitKey(1) == ord('Q'):
        break

cam.release()
cv2.destroyAllWindows()