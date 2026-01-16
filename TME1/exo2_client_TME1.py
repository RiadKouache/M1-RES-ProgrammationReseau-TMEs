from socket import * 
import time

serverAdress = input("What's th server IP address ? ")
serverPort = int(input("What's th server port number ? "))

attempts = 5 # 5 requetes du client 

def now_time_seconds () :
    return time.time() # Nous permet d'avoir l'heure locale en secondes

for i in range(attempts) :

    clientSocket = socket(AF_INET,SOCK_STREAM)
    clientSocket.settimeout(2) 
    clientSocket.connect((serverAdress,serverPort))

    T1 = now_time_seconds() # horodotage avant l'envoi 
    
    request = ("TIME_REQ").encode('utf-8')
    ''' Ici la chaine "TIME_REQ" est arbitraire et
    elle signifie au serveur l'intention du client
    cad que quand le serveur recoit la requete il
    envoie en retour son horloge. 
    '''
    clientSocket.sendall(request)
    dataServer = clientSocket.recv(2048) # récupérer horodatage du serveur
    T4 = now_time_seconds() # horodatage apres réception
    response = dataServer.decode('utf-8')
    
    if response == 'UNKNOWN_REQ' :
        print('Server droped request')
    else : 
        # Traitement de la différence d'horloge

        serverTime = float(response)
        RTT = T4 - T1 # calcul du temps aller-retour 
        offset = serverTime - (T1 + RTT/2) # calcul différence (décalage) d'horodatage client-serveur
        print(f"Try {i+1} : RTT {RTT:.6f} s, Offset {offset:.6f} s")
        time.sleep(0.5)

clientSocket.close() 
