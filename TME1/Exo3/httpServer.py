from socket import * 
import threading # Pour gérer les connexions clients simultanées
import sys
import os # Pour les opérations sur les fichiers
import mimetypes # Nous permettra de deviner le type MIME d'un fichier
import urllib.parse # extraire, decoder les parties d'une URL
import time # Pour générer la date au format HTTP

DOCUMENT_ROOT = os.path.abspath("./TME/TME1/EXO3")  # répertoire courant

def build_headers(status_code, status_text, content_length, content_type="text/html; charset=utf-8") :
    headers = f"HTTP/1.1 {status_code}, {status_text} \r\n" ## status_code/status_text représente le message http exp :200 OK
    headers += f"Date: {time.strftime('%a, %d %b %Y %H:%M:%S GMT', time.gmtime())}\r\n" # Date actuelle au format HTTP
    headers += "Server: SimplePythonHTTPServer/1.0\r\n"
    headers += f"Content-Length: {content_length}\r\n" # Pour avoir la taille du body en octets 
    headers += f"Content-Type: {content_type}\r\n" # Pour indiquer le type MIME (format envoyé) du body; ex :text/html
    headers += "Connection: close\r\n" # Indique que le serveur ferme la connexion après avoir envoyé la réponse
    headers += "\r\n" # Fin des headers, début du body
    return headers.encode('utf-8')

def handle_client(conn, addr) : 
    try :
        conn.settimeout(5)  # timeout de 5 secondes
        request = ("").encode('utf-8')

        while ("\r\n\r\n").encode('utf-8') not in request : # séquence \r\n\r\n = fin des headers HTTP
            dataclient = conn.recv(4096) # lire les données recues
            if not dataclient :
                break
            request += dataclient # concaténer les données lues
        if not request :
            print(f"[{addr}] no data received")
            return
        
        # Décodage de la requête HTTP
        request_text = request.decode('iso-8859-1') # l'encodage iso-8859-1 permet de décoder n'importe quel octet (souvent utilisé pour HTTP)
        first_line = request_text.splitlines()[0] # découper en lignes et prendre la première ex: GET /index.html HTTP/1.1
        parts = first_line.split() # découper la ligne en parties séparées par des espaces ex: ['GET', '/index.html', 'HTTP/1.1']

        if len(parts) < 3 :
            # requête mal formée
            print(f"[{addr}] malformed request line")     
            body = b"Bad Request"
            headers = build_headers(400, "Bad Request", len(body), "text/plain; charset=utf-8")
            conn.sendall(headers + body)
            return
        
        method, raw_path, _ = parts # recupérer la méthode, le chemin et la version HTTP
        if method.upper() != "GET":
            body = b"Method Not Allowed" # on gere uniquement la méthode GET
            headers = build_headers(405, "Method Not Allowed", len(body), "text/plain; charset=utf-8")
            conn.sendall(headers + body)
            return
        
        # Extraire le chemin (sans query) et décoder %xx en espace par exp
        path = urllib.parse.unquote(raw_path.split('?', 1)[0]) # on ignore la query string qui n'est pas un chemin de fichier
        if path == "/" : #  la racine du site est le index.html
            path = "/index.html"
        
        safe_path = path.lstrip("/") 
        # Construire le chemin absolu du fichier demandé
        requested_file = os.path.normpath(os.path.join(DOCUMENT_ROOT , safe_path))
        print(f"[{addr}] requested file: {requested_file}")
        
        # Vérifier que le fichier demandé est bien dans DOCUMENT_ROOT (sécurité)
        if not requested_file.startswith(DOCUMENT_ROOT) :
            # tentative d'accès en dehors de DOCUMENT_ROOT
            body = b"Forbidden"
            headers = build_headers(403, "Forbidden", len(body), "text/plain; charset=utf-8")
            conn.sendall(headers + body)
            return
        
        # Si le fichier existe : l'envoyer ; sinon envoyer error404.html si présent ou message 404
        if os.path.isfile(requested_file) :
            filesize = os.path.getsize(requested_file)
            ctype, _ = mimetypes.guess_type(requested_file) # deviner le type MIME du fichier
            headers = build_headers(200, "OK", filesize, content_type=ctype)
            conn.sendall(headers)
            with open(requested_file, 'rb') as f :
                while True :
                    data = f.read(4096)
                    if not data :
                        break
                    conn.sendall(data)

        # Fichier manquant : chercher error404.html dans document root
        else : 
            error_file = os.path.normpath(os.path.join(DOCUMENT_ROOT, "error404.html"))
            if os.path.isfile(error_file):
                with open(error_file, 'rb') as f:
                    body = f.read()
                headers = build_headers(404, "Not Found", len(body), "text/html; charset=utf-8")
                conn.sendall(headers + body)
            else: # pas de error404.html, envoyer un message simple
                body = b"<h1>404 Not Found</h1>"
                headers = build_headers(404, "Not Found", len(body), "text/html; charset=utf-8")
                conn.sendall(headers + body)
                
    except timeout :
        print(f"[{addr}] timeout... ")

    finally :
        conn.close()    

def serverHTTP(IpAddress,serverport) : 

    serverSocket = socket(AF_INET,SOCK_STREAM) 
    serverSocket.bind((IpAddress,serverport))
    serverSocket.listen(3) # file d'attente = 3 connexion
    print(f"HTTP Server running on {IpAddress}:{serverport}, docroot={DOCUMENT_ROOT} ")

    while True : 

        connectionSocket, Address = serverSocket.accept()
        print("Connection from", Address)
        thread = threading.Thread(target=handle_client, args=(connectionSocket, Address), daemon=True)
        # Pour tester sans thread : 
        # handle_client(connectionSocket,Address)
        thread.start() # démarrer le thread

      

if __name__ == "__main__":
    # Vérifie qu’on a bien 2 arguments (IP et port)
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <IpAddress> <Port>")
        sys.exit(1)

    IpAddress = sys.argv[1]
    serverport = int(sys.argv[2])   # convertir en entier
    serverHTTP(IpAddress, serverport)