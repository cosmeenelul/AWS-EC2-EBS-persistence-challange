# ☁️ EC2 & EBS Persistence Challenge - Configurarea Stocării

**Acest proiect s-a axat pe o aplicație web minimalistă, bazată pe Python/Flask, rulând într-o arhitectură fundamentală AWS (EC2 + EBS).**

## 🎯 Obiectivul Proiectului

Acest challenge a demonstrat configurarea manuală a unei instanțe AWS EC2 pentru a asigura **persistența datelor** bazei de date MariaDB.

S-a realizat separarea stocării bazei de date pe un volum EBS dedicat, demonstrând cunoștințe de administrare a sistemelor Linux și AWS.

## ⚙️ Arhitectura Soluției

![Diagrama Arhitecturii](docs/Imagine1.jpg)

O instanță EC2 (Amazon Linux 2) este folosită. Directorul de date al bazei de date MariaDB (`/var/lib/mysql`) este mutat pe un volum EBS separat, atașat și montat manual, evitând astfel stocarea locală efemeră.

1.  **AWS EC2 Instance:** Mașina virtuală principală.
2.  **AWS EBS Volume (gp2/gp3):** Volumul de stocare dedicat și persistent.
3.  **MariaDB:** Baza de date găzduită.

## 💻 Aplicația Web (Obiectul Testului)

Aplicația web minimalistă (Python/Flask) a servit drept **instrument de testare și validare** pentru infrastructura AWS subiacentă.

### Detalii de Implementare (app.py)

Logica aplicației a fost definită în fișierul **`app.py`**. Acest script simplu Python/Flask a gestionat:

- **Conexiunea la Baza de Date:** Stabilirea conexiunii cu MariaDB (rulând local pe EC2).
- **Operațiunile CRUD:** Inserarea de date de test (mesaje) și citirea lor ulterioară.

### Contextul Arhitecturii AWS

| Strat                    | Componenta                 | Rol în Proiect                                                                       |
| :----------------------- | :------------------------- | :----------------------------------------------------------------------------------- |
| **Aplicație**            | Aplicația **Python/Flask** | Logica de business simplă; conectarea la DB.                                         |
| **Bază de Date**         | **MariaDB** (pe EC2)       | Stocarea datelor de test (mesaje).                                                   |
| **Validare Persistență** | **EBS**                    | Asigurarea că datele introduse de aplicație sunt regăsite după repornirea instanței. |

Aplicația a confirmat că întregul lanț funcțional (EC2, rețea, aplicație, DB și EBS) a fost configurat și funcționează corect.

## 🚀 Pași Cheie de Configurare

Configurarea a fost realizată prin comenzi interactive (SSH) pe instanța EC2, incluzând:

1.  **Instalarea:** Instalarea serverului MariaDB și a dependențelor.
2.  **Atașarea Volumului:** Volumul EBS a fost creat din consola AWS și atașat instanței EC2.
3.  **Pregătirea Stocării:** Formatarea volumului EBS (cu `mkfs`), crearea punctului de montare.
4.  **Migrarea Datelor:** Directorul de date MariaDB a fost mutat pe noul volum EBS și s-a configurat **montarea manuală** pentru a accesa datele.

## ✅ Dovada Persistenței

Pentru a demonstra persistența, s-a executat următorul test esențial:

1.  **FAZA I:** După configurarea și migrarea datelor pe EBS, aplicația a înregistrat un mesaj în baza de date.
2.  **FAZA II:** Instanța EC2 a fost **oprită** complet și apoi **pornită** din nou.
3.  **Rezultat:** Datele înregistrate în Faza I au fost regăsite integral de aplicație după repornire, confirmând că volumul EBS a fost atașat și montat corect, asigurând persistența stării bazei de date.

## 🚀 Pași de Implementare

### Etapa 1: Pregătirea și Lansarea Instanței EC2

1.  **Lansare Instanță:** S-a creat o instanță EC2 numită `"Challenge AWS"` de tip `t3.micro`.
2.  **Key Pair:** S-a selectat opțiunea "Proceed without a key pair (not recommended)".
3.  **Setări Rețea:**
    - Subnet: No preference.
    - Availability Zone (AZ): `us-east-1a`.
    - Auto-assign public IP: `Enable`.
4.  **Configurare Securitate (Security Group):** S-a creat un nou Security Group numit `"SG Challenge AWS"` cu următoarele reguli de intrare (Inbound):
    - `Type: ssh; Source Type: Anywhere`.
    - `Type: HTTP; Source Type: Anywhere`.
5.  **Validare:** S-a așteptat până când `Status check` a arătat `"2/2 check passed"`.

### Etapa 2: Crearea și Ataşarea Volumului de Date EBS

1.  **Creare Volum:** S-a creat un nou volum EBS:
    - Tip: `General Purpose SSD (gp3)`.
    - Dimensiune: `1 GiB`.
    - **Zona de Disponibilitate (AZ):** A fost aleasă aceeași zonă ca instanța (`us-east-1a`).
2.  **Validare:** S-a așteptat până când `Status Check` al volumului a arătat `"Okay"`.
3.  **Ataşare Volum:** Volumul EBS a fost atașat la instanța EC2 lansată.

### Etapa 3: Formatarea, Montarea și Configurarea MariaDB

După conectarea la instanță, s-au rulat următoarele comenzi:

1.  **Verificare Dispozitive:** Comanda `lsblk` a confirmat prezența noului dispozitiv EBS (ex: `nvme1n1`).
    ![Validare output](docs/Imagine2.png)
2.  **Instalare Dependențe:**
    ```bash
    sudo dnf update -y
    sudo dnf install -y mariadb105-server python3 python3-pip flask mysql-connector-python
    ```
3.  **Configurare MariaDB:**
    ```bash
    sudo systemctl enable mariadb
    sudo systemctl start mariadb
    sudo systemctl status mariadb
    ```
    ![Validare output](docs/Imagine3.png)
    ```bash
    sudo mysql -e "CREATE DATABASE IF NOT EXISTS appdb;"
    sudo mysql -e "CREATE USER IF NOT EXISTS 'appuser'@'localhost' IDENTIFIED BY 'challenge_pass';"
    sudo mysql -e "GRANT ALL PRIVILEGES ON appdb.* TO 'appuser'@'localhost';"
    sudo mysql -e "FLUSH PRIVILEGES;"
    ```
4.  **Formatare și Montare:** S-a oprit MariaDB, s-a formatat volumul EBS, s-a creat punctul de montare și s-au copiat datele inițiale:

    ```bash
    sudo systemctl stop mariadb
    sudo mkfs -t ext4 /dev/nvme1n1
    sudo mkdir -p /mnt/mysql_data
    sudo mount /dev/nvme1n1 /mnt/mysql_data
    sudo cp -rp /var/lib/mysql/* /mnt/mysql_data/
    sudo chown -R mysql:mysql /mnt/mysql_data
    lsblk
    ```

    ![Validare output](docs/Imagine7.png)

5.  **Modificare Datadir:** S-a editat fișierul `/etc/my.cnf.d/mariadb-server.cnf` și s-a înlocuit calea `datadir`.
    ![Modificare fisier configurare MariaDB](docs/Imagine6.png)
    ```ini
    [mysqld]
    datadir=/mnt/mysql_data
    ```
6.  **Pornire Finală:**
    ```bash
    sudo systemctl start mariadb
    ```

### Etapa 4: Implementarea Aplicației Web (Python Flask)

1.  **Creare `app.py`:** S-a creat fișierul `app.py` și s-a copiat conținutul.
2.  **Rulare:** Aplicația a fost lansată:
    ```bash
    sudo python3 app.py
    ```

### Etapa 5: Validarea Rezultatelor și Persistenței

1.  **Acces Aplicație:** S-a accesat IP-ul public al instanței într-un browser.
2.  **Testare DB:** S-a scris un mesaj, s-a făcut un POST request către baza de date, iar apoi un GET request pentru a afișa mesajele.
3.  **Dovada Persistenței:** Toate mesajele sunt stocate pe EBS, asigurând că DB rulează pe un volum de stocare dedicat.

**Rezultat Final:** Web App Live cu baza de date rulând pe un volum EBS dedicat.
![Rezultat final](docs/Imagine11.png)
