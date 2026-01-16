from socket import *
import time

serverAdress = input("What's th server IP address ? ")
serverPort = int(input("What's th server port number ? "))

# Variables nécessaires au rétablissement d'un état normale de fonctionnement du ping
Attempts = 10 # Plus on augmente le nombre de tentaives plus la probabilité de perte diminue

# J'ai changé le nombre de ping a 4 pour la derniere question de l'exo 1 
for pings in range(4):
    success = False # Permet de connaitre si le paquet a été recu par le serveur ou non 
    for attempt in range(1,Attempts+1) :
        clientSocket = socket(AF_INET,SOCK_DGRAM)
        try :
            clientSocket.settimeout(2)
            start=time.time()
            message = "Ping".encode('utf-8')
            clientSocket.sendto(message,(serverAdress,serverPort))
            # taille du message rendu a 2048 
            serverResponse, address = clientSocket.recvfrom(2048)
            end = time.time()
            print(f"Received {serverResponse.decode('utf-8')} from {address} in {end-start:.4f} seconds")
            success = True # Ping recu 
            break # Sortir dans ce cas de la boucle des tentatives de ping 

        # J'ai remplacé socket.timeout  par timeout pour éviter le mauvais traitement des erreurs de timeout     
        except timeout :
            print(f'Attempt {attempt} Or/And Request timed out, Retrying ...')
    if not success : 
        print('FAILED AFTER RETRIES.')

    # Simuler un espacement entre les pings avec time.sleep() -> Pour l'envoi de pings simultanés des clients     
    if pings < 3 :
        time.sleep(1)
    else :
        time.sleep(0.5)    