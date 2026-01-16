from socket import *
import sys
import random

def serverUDP (IpAddress, serverport) :
    serverSocket = socket(AF_INET,SOCK_DGRAM)
    serverSocket.bind((IpAddress, serverport)) 
    print(f"UDP Server running on {IpAddress} ")

    while True :
        # Taille du message rendu a 2048 
        message, clientAdress = serverSocket.recvfrom(2048)
        if random.random() < 0.5 :
            print('Packet lost : Not responding')
            continue # On n'envoie rien 
        print(f"Received message from {clientAdress} : {message.decode('utf-8')}")
        serverResponse = "Pong".encode('utf-8')
        serverSocket.sendto(serverResponse, clientAdress)

if __name__ == "__main__":
    # Vérifie qu’on a bien 2 arguments (IP et port)
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <IpAddress> <Port>")
        sys.exit(1)

    IpAddress = sys.argv[1]
    serverport = int(sys.argv[2])   # convertir en entier
    serverUDP(IpAddress, serverport)