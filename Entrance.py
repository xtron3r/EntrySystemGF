import cv2
from pyzbar.pyzbar import decode
from urllib.parse import urlparse, parse_qs
import mysql.connector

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

# Conexión a la base de datos
try:
    cnx = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="",
        database="guerrerosfit"
    )
    cursor = cnx.cursor(dictionary=True)
except mysql.connector.Error as err:
    print(f"Error al conectar con la base de datos: {err}")
    exit()

mensaje = ""  
color_mensaje = (0, 255, 0)
imagen_usuario = None

# Configurar la ventana en pantalla completa
cv2.namedWindow(window_name, cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

while True:
    ret, frame = cam.read()
    if not ret:
        print("Error al abrir la cámara")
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

            # Consultar el usuario en la base de datos
            query = """SELECT u.nombre, u.foto, e.nombre_estado AS estado_membresia
                FROM 
                    usuario u
                JOIN 
                    membresia m ON u.id = m.id_usuario_fk
                JOIN 
                    estado e ON m.id_estado_fk = e.id
                WHERE 
                    u.rut = %s
                """
            cursor.execute(query, (rut,))
            usuario = cursor.fetchone()

            if usuario:
                if usuario["estado_membresia"] == "Pagado":
                    mensaje = f"Bienvenido {usuario['nombre'].upper()} a GuerrerosFit!"
                    color_mensaje = (0, 255, 0)  # Verde
                else:
                    mensaje = f"{usuario['nombre']} ACCESO DENEGADO. \nHable con el personal."
                    color_mensaje = (0, 0, 255)  # Rojo

                # Cargar la imagen del usuario
                if usuario["foto"]:
                    imagen_usuario = cv2.imread(usuario["foto"])
                    if imagen_usuario is not None:
                        imagen_usuario = cv2.resize(imagen_usuario, (300, 300))
            else:
                mensaje = "Usuario no registrado. \nHable con el personal."
                color_mensaje = (0, 0, 255)  # Rojo
                imagen_usuario = None
        else:
            print("RUT no válido o no se pudo extraer.")
            mensaje = "QR inválido o RUT no registrado."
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

    # Mostrar la cámara
    cv2.imshow(window_name, frame)

    # Presiona 'q' para salir de la cámara
    if cv2.waitKey(1) == ord('q'):
        break

# Liberar recursos
cursor.close()
cnx.close()
cam.release()
cv2.destroyAllWindows()