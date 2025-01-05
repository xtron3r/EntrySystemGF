import cv2
from pyzbar.pyzbar import decode
from urllib.parse import urlparse, parse_qs

# Captura de video
cam = cv2.VideoCapture(0)

# Nombre de pantalla
window_name = 'Entrada GuerrerosFit | Dev Xtroner'

# Función para extraer el RUT del QR
def extraer_rut(qr_data):
    try:
        parsed_url = urlparse(qr_data)
        params = parse_qs(parsed_url.query)
        # Obtener el RUT desde el parámetro "RUN"
        rut = params.get("RUN", [None])[0]
        return rut
    except Exception as e:
        print(f"Error al extraer el RUT: {e}")
        return None

usuarios = [
    {"rut" : "20200204-8", "nombre" : "Javiera", "estado": "activo", "imagen" : "img-avatar.jpg"},
    {"rut" : "19309275-6", "nombre" : "Gerardo", "estado": "inactivo", "imagen" : "img-avatar.jpg"},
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

        # Extraer el RUT
        rut = extraer_rut(qr_data)
        if rut:
            print(f"RUT extraído: {rut}")

            # Buscar el usuario en la lista
            usuario = next((u for u in usuarios if u["rut"] == rut), None)
            if usuario:
                if usuario["estado"] == "activo":
                    mensaje = f"Bienvenido {usuario['nombre'].upper()} a GuerrerosFit!"
                    color_mensaje = (0, 255, 0)  # Verde
                else:
                    mensaje = f"{usuario['nombre']} ACCESO DENEGADO. \nHable con el personal."
                    color_mensaje = (0, 0, 255)  # Rojo

                # Cargar la imagen del usuario
                if usuario["imagen"]:
                    imagen_usuario = cv2.imread(usuario["imagen"])
                    if imagen_usuario is not None:
                        imagen_usuario = cv2.resize(imagen_usuario, (300, 300))
            else:
                mensaje = "Usuario no registrado. \nHable con el personal."
                color_mensaje = (0, 0, 255)  # Rojo
                imagen_usuario = None
        else:
            print("RUT no valido o no se pudo extraer.")
            mensaje = "QR invalido o RUT no Registrado."
            color_mensaje = (0, 0, 255)  # Rojo
            imagen_usuario = None


    y_offset = screen_height // 2
    img_height = 0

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


""" from urllib.parse import urlparse, parse_qs
from pyzbar.pyzbar import decode
import cv2

def extraer_rut(qr_data):
    try:
        # Analizar la URL decodificada
        parsed_url = urlparse(qr_data)
        # Extraer parámetros como un diccionario
        params = parse_qs(parsed_url.query)
        # Obtener el RUT desde el parámetro "RUN"
        rut = params.get("RUN", [None])[0]
        return rut
    except Exception as e:
        print(f"Error al extraer el RUT: {e}")
        return None

# Escaneo con la cámara
cam = cv2.VideoCapture(0)

while True:
    ret, frame = cam.read()
    if not ret:
        print("Error al capturar el video.")
        break

    # Decodificar QR en el frame
    qr_codes = decode(frame)
    for qr in qr_codes:
        qr_data = qr.data.decode('utf-8')
        print(f"Datos del QR: {qr_data}")

        # Extraer el RUT
        rut = extraer_rut(qr_data)
        if rut:
            print(f"RUT extraído: {rut}")
        else:
            print("No se pudo extraer el RUT.")

    cv2.imshow("QR Scanner", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv2.destroyAllWindows() """