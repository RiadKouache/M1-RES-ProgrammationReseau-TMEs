from socket import *
import time
import sys

def serverTCP(IpAddress,serverport) : 
    serverSocket = socket(AF_INET,SOCK_STREAM) 
    serverSocket.bind((IpAddress,serverport))
    serverSocket.listen(1) # file d'attente = 1 connexion
    print(f"TCP Time Server running on {IpAddress}:{serverport} ")

    i = 1 
    while True : 
        connectionSocket, Address = serverSocket.accept()
        dataClient = connectionSocket.recv(2048).decode('utf-8')
        if not dataClient : 
            break # Le client ferme la connexion 
        if dataClient.strip() == "TIME_REQ" : 
            # récuperer l'heure locale du serveur
            serverTime_s = time.time()
            serverTime = str(serverTime_s).encode('utf-8')
            # sendall() pour garantir l'envoi de tous les données sans avoir a gérer les envois partiels
            connectionSocket.sendall(serverTime) 
            print(f"Server's Clock T{i} send.")
            i+=1
        else : 
            unknownRequest = ('UNKNOWN_REQ').encode('utf-8')
            connectionSocket.sendall(unknownRequest)
               
        connectionSocket.close() 

if __name__ == "__main__":
    # Vérifie qu’on a bien 2 arguments (IP et port)
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <IpAddress> <Port>")
        sys.exit(1)

    IpAddress = sys.argv[1]
    serverport = int(sys.argv[2])   # convertir en entier
    serverTCP(IpAddress, serverport)